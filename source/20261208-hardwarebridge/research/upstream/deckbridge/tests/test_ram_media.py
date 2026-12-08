import hashlib
import json
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
import zipfile
from deckbridge.host import media,ram_media
from select_model import _format

class SparseUploadTests(unittest.TestCase):
    def test_three_nonzero_pages_use_only_twelve_kib_on_the_wire(self):
        image = bytearray(ram_media.SIZE)
        image[510:512] = b"\x55\xaa"
        image[450] = 0xef
        struct.pack_into("<II", image, 454, 2048, 6144)
        image[8192] = 0x51
        image[1048576 + 510:1048576 + 512] = b"\x55\xaa"

        payload, headers = ram_media.upload_body(bytes(image), True)
        self.assertEqual(headers, {"X-Image-Format": "sparse-pages-v1"})
        self.assertEqual(len(payload), 12294)
        self.assertEqual([struct.unpack_from("<H", payload, offset)[0]
                          for offset in range(0, len(payload), 4098)], [0, 2, 256])
        restored = bytearray(ram_media.SIZE)
        for offset, index in enumerate((0, 2, 256)):
            start = offset * 4098 + 2
            restored[index * 4096:(index + 1) * 4096] = payload[start:start + 4096]
        self.assertEqual(restored, image)


@unittest.skipUnless(all(shutil.which(x) for x in ("mkfs.fat","mmd","mcopy")),"FAT tools required")
class RamMediaTests(unittest.TestCase):
    def test_card_capsule(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();cfg=root/"cfg";llm=cfg/"LLM";(llm/"FIXTURE1").mkdir(parents=True)
            (llm/"CATALOG.BIN").write_bytes(_format.encode_catalog([{"id":"FIXTURE1","label":"fixture"}],0,10))
            (llm/"FIXTURE1/CMDLINE.TXT").write_text('prompt="Hello"')
            (llm/"LOCAL.ID").write_bytes(b"0123456789abcdef")
            (llm/"WIFI.BIN").write_bytes(b"SECRET")
            files={name:("fixture:"+name).encode() for name in (*media.RUNTIME,"LICENSE","licenses/llm-asm-LICENSE.txt","THIRD_PARTY.md")}
            receipt={"package_kind":"deckai_runtime_overlay","source_commit":"a"*40,"profile":"avx2",
                "static_binary_validation":"passed","model_weights_included":False,
                "files":{k:{"bytes":len(v),"sha256":media.digest(v)} for k,v in files.items()}}
            package=root/"runtime.zip"
            with zipfile.ZipFile(package,"w") as z:
                for name,data in files.items():z.writestr(name,data)
                z.writestr("RELEASE.json",json.dumps(receipt))
            out=root/"out";m=ram_media.build(package,cfg,out)
            self.assertEqual(m["model_store"],"deck_microsd_fat")
            self.assertEqual((out/"boot.img").stat().st_size,ram_media.SIZE)
            self.assertIn("LLM/STORE.ID",m["files"])
            self.assertNotIn("LLM/LOCAL.ID",m["files"])
            self.assertNotIn("LLM/WIFI.BIN",m["files"])
            build_id=hashlib.sha256(b"".join(hashlib.sha256(files[name]).digest() for name in media.RUNTIME)).hexdigest()[:40]
            self.assertEqual(m["build_id"],build_id)
            self.assertEqual(m["source_commit"],"a"*40)
            command=(out/"cmdline.txt")
            media.run("mcopy","-i",str(out/"boot.img")+"@@1048576","::/LLM/FIXTURE1/CMDLINE.TXT",str(command))
            self.assertIn("build_id="+build_id,command.read_text())
            _, raw = ram_media.approved(out,m["image_sha256"])
            payload, headers = ram_media.upload_body(raw, True)
            self.assertEqual(headers, {"X-Image-Format": "sparse-pages-v1"})
            self.assertLess(len(payload), len(raw))
            expanded = bytearray(len(raw))
            for offset in range(0, len(payload), 4098):
                index, = struct.unpack_from("<H", payload, offset)
                expanded[index * 4096:(index + 1) * 4096] = payload[offset + 2:offset + 4098]
            self.assertEqual(expanded, raw)
            self.assertEqual(ram_media.upload_body(raw, False), (raw, {}))
            with self.assertRaises(ValueError):ram_media.approved(out,"0"*64)
            # New optional format must preserve legacy and fit the same 4 MiB
            # transport. Inspect actual FAT file bytes, not just host metadata.
            selected=root/"selector";sm=ram_media.build(package,cfg,selected,sd_selector=True)
            self.assertEqual(sm["image_bytes"],ram_media.SIZE)
            self.assertEqual(sm["sd_selector_manifest"],"DSDNEXT2")
            self.assertNotIn("EFI/BOOT/BOOTX64.EFI",sm["files"])
            self.assertIn("EFI/DECKAI/NEXT.EFI",sm["files"])
            import subprocess
            with self.assertRaises(subprocess.CalledProcessError):
                media.run("mcopy","-i",str(selected/"boot.img")+"@@1048576",
                          "::/EFI/BOOT/BOOTX64.EFI",str(root/"unexpected-fallback.efi"))
            self.assertFalse(sm["sd_selector_native_verified"])
            self.assertNotIn("LLM/NEXT.BIN",m["files"])
            self.assertIn("LLM/NEXT.BIN",sm["files"])
            with self.assertRaisesRegex(ValueError,"not authorized for direct USB deployment"):
                ram_media.approved(selected,sm["image_sha256"])
            check=ram_media.verify_sd_candidate(selected,sm["image_sha256"],cfg)
            self.assertEqual(check["status"],"HOST_VERIFIED")
            self.assertEqual(check["build_id"],sm["build_id"])
            self.assertEqual(check["verified_runtime_files"],5)
            self.assertFalse(check["physical_deck_tested"])
            with self.assertRaises(ValueError):
                ram_media.verify_sd_candidate(selected,"0"*64,cfg)
            old=(llm/"LOCAL.ID").read_bytes()
            (llm/"LOCAL.ID").write_bytes(b"x"*16)
            with self.assertRaisesRegex(ValueError,"different model card"):
                ram_media.verify_sd_candidate(selected,sm["image_sha256"],cfg)
            (llm/"LOCAL.ID").write_bytes(old)
            # Simulate tampering after the image has been built, even if someone
            # recalculates the outer SHA. Inner per-file hashes must still fail.
            bad=root/"bad-kernel";bad.write_bytes(b"bad kernel")
            media.run("mcopy","-o","-i",str(selected/"boot.img")+"@@1048576",
                      str(bad),"::/LLM/KERNEL.ELF")
            modified=(selected/"boot.img").read_bytes()
            tampered=media.digest(modified)
            sm["image_sha256"]=tampered
            sm["files"]["LLM/KERNEL.ELF"]={"bytes":len(b"bad kernel"),"sha256":media.digest(b"bad kernel")}
            (selected/"manifest.json").write_text(json.dumps(sm))
            with self.assertRaises(ValueError):
                ram_media.verify_sd_candidate(selected,tampered,cfg)
            (llm/"EXT4.CFG").write_bytes(b"x")
            with self.assertRaises(ValueError):ram_media.config_files(cfg)
