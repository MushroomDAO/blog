import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile
import shutil

from deckbridge.host import release_loop as r,media,ram_media
from deckbridge.host.client import BridgeClient,BridgeRestarted
from deckbridge.host import device_lease as lease
from concurrent.futures import ThreadPoolExecutor
from select_model import _format

@unittest.skipUnless(all(shutil.which(x) for x in ("mkfs.fat","mmd","mcopy")),"FAT tools required")
class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve()
        self.cfg=self.root/"cfg";llm=self.cfg/"LLM";(llm/"QWEN06").mkdir(parents=True);(llm/"QWEN17").mkdir()
        (llm/"CATALOG.BIN").write_bytes(_format.encode_catalog([{"id":"QWEN06","label":"fixture 1"},{"id":"QWEN17","label":"fixture 2"}],1,10))
        (llm/"LOCAL.ID").write_bytes(b"0123456789abcdef")
        for model in ("QWEN06","QWEN17"):(llm/model/"CMDLINE.TXT").write_text('prompt="Hello" shutdown=0')
        self.a,self.ma=self.build("a");self.b,self.mb=self.build("b")
        self.state=self.root/"state";self.state.mkdir()
        self.j=r.Journal(self.state)
        self.client=Mock(spec=BridgeClient);self.client.pin="1"*64
        self.lease_root=self.root/"leases";self.lease_root.mkdir()
        self.lease_patch=patch.object(lease,"_lease_root",return_value=self.lease_root)
        self.lease_patch.start();self.addCleanup(self.lease_patch.stop)
    def tearDown(self):self.tmp.cleanup()
    def build(self,label,allow=True,model_index=None):
        files={n:("fixture:"+label+n).encode() for n in (*media.RUNTIME,"LICENSE","licenses/llm-asm-LICENSE.txt","THIRD_PARTY.md")}
        rec={"package_kind":"deckai_runtime_overlay","source_commit":label*40,"profile":"avx2",
             "static_binary_validation":"passed","model_weights_included":False,
             "files":{k:{"bytes":len(v),"sha256":media.digest(v)} for k,v in files.items()}}
        path=self.root/(label+".zip")
        with zipfile.ZipFile(path,"w") as z:
            for k,v in files.items():z.writestr(k,v)
            z.writestr("RELEASE.json",json.dumps(rec))
        out=self.root/label
        return out,ram_media.build(path,self.cfg,out,allow_reboot=allow,model_index=model_index)
    def proof(self,m,link,boot="0123456789abcdef"):
        return {"deck_boot_verified":True,"capsule_sha256":m["image_sha256"],"build_id":m["build_id"],
                "boot_id":boot,"usb_link":link,"model_index":2,"reply":"Hello","reboot_nonce":"e"*16}
    def adopt(self):
        self.client.verify_boot_reply.return_value=self.proof(self.ma,11)
        self.j.adopt(self.client,self.a,self.ma["image_sha256"])
    def test_verified_upgrade_and_rollback(self):
        self.adopt();self.client.deploy.return_value=self.proof(self.mb,19)
        s=self.j.deploy(self.client,self.b,self.mb["image_sha256"])
        self.assertEqual(s["current"]["build_id"],self.mb["build_id"])
        self.assertEqual(s["previous"]["sha256"],self.ma["image_sha256"])
        self.assertIsNone(s["pending"])
        self.assertNotIn("e"*16,json.dumps(s))
        self.assertEqual(self.client.deploy.call_args.kwargs["expected_active"]["usb_link"],11)
        self.client.deploy.return_value=self.proof(self.ma,20)
        s=self.j.rollback(self.client,self.ma["image_sha256"])
        self.assertEqual(s["current"]["build_id"],self.ma["build_id"])
        self.assertEqual(s["retained_images"],2)
    def test_ambiguous_persists_and_reconcile_no_replay(self):
        self.adopt();self.client.deploy.side_effect=TimeoutError("network")
        with self.assertRaises(TimeoutError):self.j.deploy(self.client,self.b,self.mb["image_sha256"])
        j=r.Journal(self.state)
        self.assertIsNotNone(j.status()["pending"])
        with self.assertRaises(ValueError):j.deploy(self.client,self.b,self.mb["image_sha256"])
        self.client.deploy.assert_called_once()
        self.client.verify_boot_reply.return_value=self.proof(self.mb,19)
        s=j.reconcile(self.client)
        self.assertIsNone(s["pending"]);self.assertEqual(s["current"]["usb_link"],19)
        self.client.deploy.assert_called_once()
        self.assertEqual(self.client.verify_boot_reply.call_args.kwargs["after_link"],11)
    def test_stale_reply_and_power_loss(self):
        self.adopt();self.client.deploy.return_value=self.proof(self.mb,11)
        with self.assertRaises(ValueError):self.j.deploy(self.client,self.b,self.mb["image_sha256"])
        self.client.verify_boot_reply.side_effect=BridgeRestarted("lost")
        with self.assertRaises(BridgeRestarted):self.j.reconcile(self.client)
        self.assertIsNotNone(self.j.status()["pending"])
        self.client.verify_boot_reply.side_effect=None
        self.client.verify_boot_reply.return_value=self.proof(self.ma,12)
        with self.assertRaises(ValueError):self.j.adopt(self.client,self.a,self.ma["image_sha256"],recovery=True)
        self.client.verify_boot_reply.return_value=self.proof(self.ma,1,"fedcba9876543210")
        s=self.j.adopt(self.client,self.a,self.ma["image_sha256"],recovery=True)
        self.assertIsNone(s["pending"]);self.assertEqual(s["current"]["boot_id"],"fedcba9876543210")
    def test_pin_and_metadata_refusals(self):
        self.adopt();self.client.pin="2"*64
        with self.assertRaises(ValueError):self.j.deploy(self.client,self.b,self.mb["image_sha256"])
        self.client.deploy.assert_not_called()
        path=self.b/"manifest.json";m=json.loads(path.read_text());m["build_id"]="f"*40;path.write_text(json.dumps(m))
        with self.assertRaises(ValueError):r.inspect(self.b,self.mb["image_sha256"])
        c,mc=self.build("c",allow=False)
        with self.assertRaises(ValueError):r.inspect(c,mc["image_sha256"])

    def test_export_and_refresh(self):
        self.adopt()
        # Original files may disappear after enrollment; archived bytes are independent.
        shutil.rmtree(self.a)
        restored=self.root/"restored"
        self.j.export(self.ma["image_sha256"],restored)
        self.assertEqual(media.digest((restored/"boot.img").read_bytes()),self.ma["image_sha256"])
        with self.assertRaises(FileExistsError):self.j.export(self.ma["image_sha256"],restored)
        self.client.verify_boot_reply.return_value=self.proof(self.ma,12)
        s=self.j.refresh(self.client)
        self.assertEqual(s["current"]["usb_link"],12)
        self.client.verify_boot_reply.return_value=self.proof(self.ma,11)
        with self.assertRaises(ValueError):self.j.refresh(self.client)
        self.client.verify_boot_reply.return_value=self.proof(self.ma,1,"fedcba9876543210")
        with self.assertRaises(ValueError):self.j.refresh(self.client)
        self.client.deploy.assert_not_called()

    def test_busy_managed_deploy_creates_no_intent(self):
        self.adopt()
        with lease.device_lease(self.client.pin), ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(self.j.deploy,self.client,self.b,self.mb["image_sha256"])
            with self.assertRaises(lease.DeviceBusy):future.result(timeout=5)
        self.assertIsNone(self.j.status()["pending"])
        self.client.deploy.assert_not_called()

    def test_managed_deploy_holds_lease_through_verification(self):
        self.adopt()
        def deployed(*args,**kwargs):
            with ThreadPoolExecutor(max_workers=1) as pool:
                def competing():
                    with lease.device_lease(self.client.pin):
                        return True
                with self.assertRaises(lease.DeviceBusy):pool.submit(competing).result(timeout=5)
            return self.proof(self.mb,19)
        self.client.deploy.side_effect=deployed
        state=self.j.deploy(self.client,self.b,self.mb["image_sha256"])
        self.assertIsNone(state["pending"])
        with lease.device_lease(self.client.pin):pass

    def test_acceptance_three_distinct_builds_responsive_rollback_and_restart(self):
        self.adopt()
        self.assertEqual(self.j.verify_archive()["capsule"]["build_id"], self.ma["build_id"])
        candidates = [(self.b, self.mb), self.build("c"), self.build("d")]
        for link, (directory, meta) in enumerate(candidates, 12):
            sha = meta["image_sha256"]
            job_id = f"trial-{link}"
            plan = r.plan_acceptance(directory, sha)
            self.assertEqual(plan["candidate"]["model_index"], 2)

            def deploy(staged, approved_sha, *, timeout, expected_active):
                pending = self.j.status()["pending"]
                self.assertEqual(pending["job_id"], job_id)
                self.assertEqual(pending["sha256"], sha)
                self.assertEqual(self.j.acceptance_result(job_id)["status"], "UNKNOWN")
                self.assertEqual(expected_active["usb_link"], link - 1)
                with ThreadPoolExecutor(max_workers=1) as pool:
                    with self.assertRaises(lease.DeviceBusy):
                        pool.submit(self.j.refresh, self.client).result(timeout=5)
                self.assertEqual(approved_sha, sha)
                self.assertEqual(ram_media.approved(staged, sha)[0], meta)
                return self.proof(meta, link)

            self.client.deploy.side_effect = deploy
            receipt = self.j.accept(self.client, job_id, sha, directory, allow_warm_reboot=True)
            self.assertEqual(receipt["status"], "PASS")
            self.assertEqual(receipt["evidence"]["build_id"], meta["build_id"])
            self.assertEqual(receipt["evidence"]["usb_link"], link)
            self.assertNotIn("e"*16, json.dumps(receipt))
            self.client.verify_boot_reply.return_value = self.proof(meta, link)
        previous = candidates[1][1]
        self.client.deploy.side_effect = None
        self.client.deploy.return_value = self.proof(previous, 15)
        sha = previous["image_sha256"]
        receipt = self.j.accept(self.client, "responsive-rollback", sha, allow_warm_reboot=True)
        self.assertEqual(receipt["status"], "PASS")
        self.assertEqual(receipt["evidence"]["sha256"], sha)
        self.assertEqual(receipt["request"]["operation"], "rollback")
        self.assertEqual(receipt["evidence"]["usb_link"], 15)
        restarted = r.Journal(self.state)
        self.assertEqual(restarted.accept(self.client, "responsive-rollback", sha), receipt)
        self.assertEqual(restarted.accept(self.client, "responsive-rollback", "8"*64)["status"], "FAIL")
        self.assertEqual(self.client.deploy.call_count, 4)

    def test_acceptance_preflight_stops_before_intent(self):
        self.adopt()
        sha = self.mb["image_sha256"]
        receipt = self.j.accept(self.client, "needs-approval", sha, self.b)
        self.assertEqual(receipt["next_action"], "NEEDS_OPERATOR")
        self.assertEqual(self.j.accept(self.client, "wrong-digest", "8"*64, self.b,
                                       allow_warm_reboot=True)["status"], "FAIL")
        with lease.device_lease(self.client.pin), ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(self.j.accept, self.client, "busy", sha, self.b, allow_warm_reboot=True)
            self.assertEqual(job.result(timeout=5)["next_action"], "DEVICE_BUSY")
        directory, model_1 = self.build("c", model_index=1)
        with self.assertRaisesRegex(ValueError, "default model 2"):
            r.plan_acceptance(directory, model_1["image_sha256"])
        self.client.verify_boot_reply.return_value = {**self.proof(self.ma, 11), "reboot_nonce": ""}
        receipt = self.j.accept(self.client, "unresponsive", sha, self.b, allow_warm_reboot=True)
        self.assertEqual(receipt["next_action"], "NEEDS_OPERATOR")
        self.client.verify_boot_reply.return_value = self.proof(self.ma, 12)
        receipt = self.j.accept(self.client, "changed-link", sha, self.b, allow_warm_reboot=True)
        self.assertEqual(receipt["next_action"], "NEEDS_OPERATOR")
        self.assertIsNone(self.j.status()["pending"])
        self.client.deploy.assert_not_called()

    def test_acceptance_lost_link_reconciles_without_replaying(self):
        self.adopt()
        sha = self.mb["image_sha256"]
        self.client.deploy.side_effect = TimeoutError("link dropped")
        receipt = self.j.accept(self.client, "interrupted", sha, self.b, allow_warm_reboot=True)
        self.assertEqual(receipt["status"], "UNKNOWN")
        self.assertEqual(receipt["next_action"], "RECONCILE_READ_ONLY")
        j = r.Journal(self.state)
        self.assertEqual(j.accept(self.client, "interrupted", sha, self.b, allow_warm_reboot=True), receipt)
        self.client.verify_boot_reply.return_value = self.proof(self.mb, 11)
        unresolved = j.reconcile(self.client, job_id="interrupted")
        self.assertEqual(unresolved["status"], "UNKNOWN")
        self.assertEqual(unresolved["next_action"], "NEEDS_OPERATOR")
        later = self.proof(self.mb, 19)
        self.client.verify_boot_reply.return_value = {**later, "build_id": self.ma["build_id"]}
        self.assertEqual(j.reconcile(self.client, job_id="interrupted")["status"], "UNKNOWN")
        self.client.verify_boot_reply.return_value = later
        receipt = j.reconcile(self.client, job_id="interrupted")
        self.assertEqual(receipt["status"], "PASS")
        self.assertEqual(receipt["evidence"]["usb_link"], 19)
        self.assertEqual(j.acceptance_result("interrupted"), receipt)
        self.assertIsNone(j.status()["pending"])
        self.client.deploy.assert_called_once()

    def test_archive_corruption_blocks_acceptance(self):
        self.adopt()
        with self.j.tx() as db:
            db.execute("UPDATE images SET data=? WHERE sha=?", (b"damaged", self.ma["image_sha256"]))
        with self.assertRaisesRegex(ValueError, "archived capsule corrupt"):
            self.j.verify_archive()
        receipt = self.j.accept(self.client, "bad-archive", self.mb["image_sha256"], self.b,
                                allow_warm_reboot=True)
        self.assertEqual(receipt["status"], "FAIL")
        self.assertIsNone(self.j.status()["pending"])
        self.client.deploy.assert_not_called()

    def test_acceptance_process_interruption_retains_intent_through_recovery(self):
        self.adopt()
        job_id = "process-interrupted"
        sha = self.mb["image_sha256"]
        self.client.deploy.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.j.accept(self.client, job_id, sha, self.b, allow_warm_reboot=True)
        restarted = r.Journal(self.state)
        receipt = restarted.accept(self.client, job_id, sha, self.b, allow_warm_reboot=True)
        self.assertEqual(receipt["next_action"], "RECONCILE_READ_ONLY")
        self.client.verify_boot_reply.return_value = self.proof(self.ma, 1, "fedcba9876543210")
        restarted.adopt(self.client, self.a, self.ma["image_sha256"], recovery=True)
        receipt = restarted.reconcile(self.client, job_id=job_id)
        self.assertEqual(receipt["status"], "UNKNOWN")
        self.assertEqual(receipt["next_action"], "NEEDS_OPERATOR")
        self.assertIsNone(restarted.status()["pending"])
        self.client.deploy.assert_called_once()

    def test_acceptance_and_probe_through_bridge_protocol(self):
        client = BridgeClient("https://127.0.0.1", self.client.pin, "f"*64)
        active, link = self.ma, 11
        boot_id = "0123456789abcdef"
        mutations = []

        def request(method, path, body=None, headers=None, **kwargs):
            nonlocal active, link
            if (method, path) == ("GET", "/v1/status"):
                response = {"boot_id": boot_id, "protocol": "hardwarebridge-cores3-v1",
                            "firmware_version": "0.10-deck-iommu", "usb_mounted": True,
                            "capabilities": {"deck_boot_stage": True}}
            elif (method, path) == ("GET", "/v1/boot/status"):
                response = {"boot_id": boot_id, "image_bytes": ram_media.SIZE,
                            "state": "exposed", "volatile": True, "physical_activation_required": True,
                            "sha256": active["image_sha256"], "source_commit": active["source_commit"],
                            "build_id": active["build_id"]}
            elif (method, path) == ("GET", "/v1/usb/reply"):
                response = {"boot_id": boot_id, "phase": "native", "event": "model-reply",
                            "reply_hex": b"Hello".hex(), "model_index": 2, "usb_link": link,
                            "build_id": active["build_id"], "reboot_nonce": "e"*16}
            elif (method, path) == ("PUT", "/v1/boot/next/stage"):
                mutations.append("stage")
                self.assertEqual(self.j.status()["pending"]["job_id"], "wire")
                self.assertEqual(media.digest(body), self.mb["image_sha256"])
                self.assertEqual(headers["X-USB-Link"], "0000000b")
                response = {"state": "ready", "verified_sha256": self.mb["image_sha256"],
                            "build_id": self.mb["build_id"], "exposed": False}
            elif (method, path) == ("POST", "/v1/boot/next/activate"):
                mutations.append("activate")
                self.assertEqual(headers["X-Next-SHA256"], self.mb["image_sha256"])
                active, link = self.mb, 19
                response = {"queued": True, "deck_reboot_verified": False}
            else:
                self.fail(f"unexpected request {method} {path}")
            return "application/json", json.dumps(response).encode()

        with patch.object(client, "request", side_effect=request):
            self.j.adopt(client, self.a, self.ma["image_sha256"])
            observed = r.probe(client)
            self.assertEqual(observed["status"], "OBSERVED")
            self.assertEqual(observed["bridge"]["firmware_version"], "0.10-deck-iommu")
            self.assertEqual(observed["native"]["usb_link"], 11)
            self.assertNotIn("reboot_nonce", json.dumps(observed))
            self.assertEqual(mutations, [])
            receipt = self.j.accept(client, "wire", self.mb["image_sha256"], self.b,
                                    allow_warm_reboot=True)
            self.assertEqual(receipt["status"], "PASS")
            self.assertEqual(receipt["evidence"]["usb_link"], 19)
        self.assertEqual(mutations, ["stage", "activate"])
