import json
import shutil
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import zipfile
from deckbridge.host import media,ram_media
from deckbridge.host.client import BridgeClient
from select_model import _format

@unittest.skipUnless(all(shutil.which(x) for x in ("mkfs.fat","mcopy","mmd")),"FAT tools required")
class ModelCapsules(unittest.TestCase):
    def test_four_model_capsules_keep_same_pair(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();cfg=root/"cfg";llm=cfg/"LLM";llm.mkdir(parents=True)
            (llm/"LOCAL.ID").write_bytes(b"0123456789abcdef")
            (llm/"CATALOG.BIN").write_bytes(_format.encode_catalog(
                [{"id":m,"label":m} for m in ram_media.MODEL_IDS],1,10))
            original=(llm/"CATALOG.BIN").read_bytes()
            for m in ram_media.MODEL_IDS:
                (llm/m).mkdir();(llm/m/"CMDLINE.TXT").write_text('prompt="Hello" shutdown=0')
            files={n:("fixture:"+n).encode() for n in (*media.RUNTIME,"LICENSE","licenses/llm-asm-LICENSE.txt","THIRD_PARTY.md")}
            receipt={"package_kind":"deckai_runtime_overlay","source_commit":"a"*40,"profile":"avx2",
                "static_binary_validation":"passed","model_weights_included":False,
                "files":{k:{"bytes":len(v),"sha256":media.digest(v)} for k,v in files.items()}}
            package=root/"runtime.zip"
            with zipfile.ZipFile(package,"w") as z:
                for k,v in files.items():z.writestr(k,v)
                z.writestr("RELEASE.json",json.dumps(receipt))
            builds=set();images=set()
            from deckbridge.host.release_loop import inspect
            for n,m in enumerate(ram_media.MODEL_IDS,1):
                out=root/str(n)
                meta=ram_media.build(package,cfg,out,allow_reboot=True,allow_chat=True,model_index=n)
                self.assertEqual((meta["model_index"],meta["model_id"]),(n,m))
                self.assertEqual(ram_media.expected_model(meta),n)
                inspect(out,meta["image_sha256"])
                builds.add(meta["build_id"]);images.add(meta["image_sha256"])
                dst=root/(str(n)+".txt")
                media.run("mcopy","-i",str(out/"boot.img")+"@@1048576","::/LLM/"+m+"/CMDLINE.TXT",str(dst))
                self.assertIn("deck_chat=1",dst.read_text())
                self.assertNotIn("deck_usb_cycle=",dst.read_text())
            self.assertEqual(len(builds),1);self.assertEqual(len(images),4)
            self.assertEqual((llm/"CATALOG.BIN").read_bytes(),original)
            with self.assertRaises(ValueError):
                ram_media.build(package,cfg,root/"bad-cycle",cycle_usb=True)
            cycle=root/"cycle"
            cmeta=ram_media.build(package,cfg,cycle,model_index=2,allow_reboot=True,allow_chat=True,cycle_usb=True)
            inspect(cycle,cmeta["image_sha256"])
            command=root/"cycle.txt"
            media.run("mcopy","-i",str(cycle/"boot.img")+"@@1048576","::/LLM/QWEN17/CMDLINE.TXT",str(command))
            self.assertIn("deck_usb_cycle=1",command.read_text())
            self.assertEqual(cmeta["build_id"],next(iter(builds)))
            self.assertNotIn("deck_usb_cycle",(llm/"QWEN17/CMDLINE.TXT").read_text())
            # Real FAT16 images: all eight variants share one workload and pair.
            from deckbridge.host.cpu_bench import prepare,load_cases
            (llm/"QWEN359"/"CMDLINE.TXT").write_text('prompt="Hello" max_tokens=16 ctx=512 threads=1 shutdown=0')
            plan=prepare(package,cfg,root/"cpu-plan",4,True)
            approvals=[v["sha256"] for v in plan["cases"]]
            cases=load_cases(root/"cpu-plan",approvals)
            self.assertEqual(len(cases),8)
            self.assertEqual(len({m["cpu_profile"]["workload_sha256"] for _,_,m in cases}),1)
            with self.assertRaises(ValueError):load_cases(root/"cpu-plan",list(reversed(approvals)))

class ModelClient(unittest.TestCase):
    def test_model_switch_same_build(self):
        c=BridgeClient("https://192.0.2.3","a"*64,"b"*64)
        boot="1"*16;build="2"*40;old="3"*64;new="4"*64
        s=dict(state="exposed",boot_id=boot,sha256=old,build_id=build)
        reply=dict(boot_id=boot,usb_link=19,reboot_nonce="5"*16,reply="Hello",model_index=2)
        meta=dict(source_commit="6"*40,build_id=build,model_index=4,model_id="QWEN359")
        staged=dict(state="ready",verified_sha256=new,build_id=build,exposed=False)
        queued=dict(queued=True,deck_reboot_verified=False)
        verified=dict(boot_id=boot,usb_link=20,build_id=build,model_index=4,deck_boot_verified=True)
        with patch("deckbridge.host.ram_media.approved",return_value=(meta,b"image")),patch("deckbridge.host.release_loop.inspect",return_value=(meta,b"image")),patch.object(c,"boot_status",return_value=s),patch.object(c,"status",return_value={"capabilities":{"deck_models":True}}),patch.object(c,"usb_reply",return_value=reply),patch.object(c,"verify_boot_reply",return_value=verified),patch.object(c,"request",side_effect=[("application/json",json.dumps(staged).encode()),("application/json",json.dumps(queued).encode())]) as request:
            self.assertEqual(c.deploy("candidate",new)["model_index"],4)
            self.assertEqual(request.call_count,2)
            request.reset_mock()
            reply["model_index"]=4
            with self.assertRaisesRegex(ValueError,"distinct known model"):c.deploy("candidate",new)
            request.assert_not_called()
    def test_expected_model_rejects_wrong_reply(self):
        c=BridgeClient("https://192.0.2.3","a"*64,"b"*64)
        f=dict(boot_id="1"*16,phase="native",event="model-reply",model_index=4,
               build_id="2"*40,usb_link=20,reply_hex="4869")
        with patch.object(c,"status",return_value={"boot_id":f["boot_id"]}),patch.object(c,"json_request",return_value=f):
            self.assertEqual(c.usb_reply(expected_model=4)["reply"],"Hi")
            with self.assertRaisesRegex(ValueError,"expected model"):c.usb_reply(expected_model=2)
