"""Tests for fixed-entry candidate manifests; no target devices."""
import hashlib
import struct
import unittest

from deckbridge.host import sd_manifest as sd


class SdManifestTests(unittest.TestCase):
    def setUp(self):
        self.card = b"0123456789abcdef"
        self.files = {
            sd.EFI: b"fixture EFI", sd.KERNEL: b"fixture kernel",
            sd.CATALOG: b"test catalog", sd.STORE: self.card,
            "LLM/QWEN06/CMDLINE.TXT": b"ctx=64",
            "LLM/QWEN17/CMDLINE.TXT": b"ctx=512",
        }
        self.raw = sd.build_manifest(self.files)

    def ids(self, data):
        if data != self.files[sd.CATALOG]:
            raise ValueError("invalid fixture catalog")
        return ["QWEN06", "QWEN17"]

    def read(self, name, limit):
        return self.files[name][:limit]

    def check(self, raw=None, card=None):
        return sd.verify_manifest(self.raw if raw is None else raw,
                                  self.card if card is None else card,
                                  self.read, self.ids)

    def test_roundtrip_pair_and_all_files(self):
        result = self.check()
        self.assertEqual(result["files"], self.files)
        pair = hashlib.sha256(hashlib.sha256(self.files[sd.EFI]).digest() +
                              hashlib.sha256(self.files[sd.KERNEL]).digest()).hexdigest()[:40]
        self.assertEqual(result["build_id"], pair)
        self.assertEqual(len(self.raw), 64 + 6*112)

    def test_manifest_is_deterministic(self):
        self.assertEqual(self.raw, sd.build_manifest(dict(reversed(list(self.files.items())))))

    def test_each_file_tampered_or_truncated(self):
        for name in list(self.files):
            original = self.files[name]
            for bad in (original[:-1], original + b"!", bytes([original[0]^1])+original[1:]):
                with self.subTest(name=name, length=len(bad)):
                    self.files[name] = bad
                    with self.assertRaises(ValueError):
                        self.check()
            self.files[name] = original

    def test_card_binding(self):
        with self.assertRaisesRegex(ValueError, "different model card"):
            self.check(card=b"x"*16)

    def test_missing_file(self):
        del self.files[sd.KERNEL]
        with self.assertRaises(KeyError):
            self.check()

    def test_bad_header(self):
        for raw in (self.raw[:-1], self.raw+b"\0", b"BADMAGIC"+self.raw[8:],
                    self.raw[:8]+b"\x03\0"+self.raw[10:]):
            with self.subTest(raw=raw[:16]), self.assertRaises(ValueError):
                self.check(raw=raw)

    def test_bad_path_and_noncanonical_padding(self):
        for path in (b"../KERNEL.ELF", b"LLM/QWEN17/CMDLINE.TXT",
                     b"LLM/QWEN06/CMDLINE.TXT\0x"):
            raw = bytearray(self.raw)
            offset = sd.HEADER.size + 4*sd.RECORD.size
            raw[offset:offset+64] = path.ljust(64,b"\0")
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(raw=bytes(raw))

    def test_wrong_build_id(self):
        raw=bytearray(self.raw)
        raw[32] ^= 1
        with self.assertRaisesRegex(ValueError,"build ID"):
            self.check(raw=bytes(raw))

    def test_unlisted_catalog_command(self):
        del self.files["LLM/QWEN17/CMDLINE.TXT"]
        raw=sd.build_manifest(self.files)
        with self.assertRaisesRegex(ValueError,"every catalogue command"):
            self.check(raw=raw)

    def test_refuse_unsupported_extra_files(self):
        for name in ("LLM/WIFI.BIN","LLM/EXT4.CFG","LLM/LOCAL.ID","LLM/MODEL.000"):
            with self.subTest(name=name):
                self.files[name]=b"x"
                with self.assertRaises(ValueError):
                    sd.build_manifest(self.files)
                del self.files[name]

    def test_refuse_oversized_command(self):
        self.files["LLM/QWEN17/CMDLINE.TXT"]=b"a"*1024
        with self.assertRaises(ValueError):
            sd.build_manifest(self.files)

    def test_candidate_choice_and_fallback(self):
        candidate=(self.raw,self.read)
        self.assertEqual(sd.choose(self.card,[],self.ids)["reason"],"NO_CANDIDATE")
        self.assertEqual(sd.choose(self.card,[candidate,candidate],self.ids)["reason"],"AMBIGUOUS")
        self.assertEqual(sd.choose(self.card,[candidate],self.ids)["decision"],"CANDIDATE")
        self.files[sd.KERNEL]=b"broken"
        self.assertEqual(sd.choose(self.card,[candidate],self.ids),
                         {"decision":"LOCAL_GOOD","reason":"INVALID_CANDIDATE"})

    def test_missing_io_falls_back(self):
        def unavailable(*_):
            raise OSError("disconnected")
        self.assertEqual(sd.choose(self.card,[(self.raw,unavailable)],self.ids)["decision"],"LOCAL_GOOD")


if __name__ == "__main__":
    unittest.main()
