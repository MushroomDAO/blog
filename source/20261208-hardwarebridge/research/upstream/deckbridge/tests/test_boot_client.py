import json
import unittest
from unittest.mock import Mock, call, patch
from deckbridge.host.client import BridgeClient, BridgeRestarted

class BootClientTests(unittest.TestCase):
    def test_reboot_is_bound_to_verified_capsule_link_and_nonce(self):
        client = BridgeClient("https://192.0.2.2", "a" * 64, "b" * 64)
        digest = "c" * 64
        reply = {"boot_id": "1234567890abcdef", "usb_link": 42, "reboot_nonce": "9" * 16}
        with patch.object(client, "verify_boot_reply", return_value=reply) as verify, \
             patch.object(client, "request", return_value=(
                 "application/json", b'{"queued":true,"deck_reboot_verified":false}')) as request:
            self.assertEqual(client.reboot_deck("local", digest)["previous_usb_link"], 42)
            verify.assert_called_once_with("local", digest)
            request.assert_called_once_with("POST", "/v1/boot/reboot", headers={
                "X-Boot-Id": reply["boot_id"], "X-USB-Link": "0000002a",
                "X-Reboot-Nonce": reply["reboot_nonce"], "X-Active-SHA256": digest,
            })
        with patch.object(client, "verify_boot_reply", return_value={**reply, "reboot_nonce": ""}), \
             patch.object(client, "request") as request:
            with self.assertRaisesRegex(ValueError, "has not armed"):
                client.reboot_deck("local", digest)
            request.assert_not_called()

    def test_boot_verification_binds_reply_to_capsule_and_link(self):
        client = BridgeClient("https://192.0.2.2", "a" * 64, "b" * 64)
        boot = "1234567890abcdef"
        build = "d" * 40
        digest = "c" * 64
        exposed = {"boot_id": boot, "state": "exposed", "source_commit": build, "sha256": digest}
        frame = {"boot_id": boot, "phase": "native", "event": "model-reply", "model_index": 2,
                 "build_id": build, "usb_link": 2, "reply_hex": "48656c6c6f"}
        with patch("deckbridge.host.ram_media.approved", return_value=({"source_commit": build}, b"image")), \
             patch.object(client, "boot_status", return_value=exposed), \
             patch.object(client, "status", return_value={"boot_id": boot}), \
             patch.object(client, "json_request", return_value=frame) as request:
            verified = client.verify_boot_reply("local", digest, after_link=0xffffffff)
            self.assertEqual(verified["reply"], "Hello")
            self.assertTrue(verified["deck_boot_verified"])
            with self.assertRaisesRegex(ValueError, "newer USB link"):
                client.verify_boot_reply("local", digest, after_link=2)
            for malformed in ({**frame, "build_id": ""}, {**frame, "build_id": "e" * 40}):
                request.return_value = malformed
                with self.assertRaisesRegex(ValueError, "expected build ID"):
                    client.verify_boot_reply("local", digest)
            request.return_value = frame
            with patch.object(client, "boot_status", side_effect=[exposed, {**exposed, "state": "empty"}]):
                with self.assertRaisesRegex(ValueError, "changed during"):
                    client.verify_boot_reply("local", digest)
            with patch.object(client, "boot_status",
                              return_value={**exposed, "boot_id": "fedcba0987654321", "state": "empty"}):
                with self.assertRaisesRegex(BridgeRestarted, "volatile capsule was lost"):
                    client.verify_boot_reply("local", digest, after_link=2, expected_bridge_boot=boot)


    def test_capsule_transport_checks_early_reply_between_bounded_writes(self):
        conn = Mock()
        data = b"x" * 4097
        headers = {"Content-Length": str(len(data))}
        with patch("deckbridge.host.client.select.select",
                   side_effect=[([], [], []), ([conn.sock], [], [])]):
            BridgeClient.send_capsule(conn, "/v1/boot/next/stage", data, headers)
        self.assertEqual(conn.send.call_args_list, [call(data[:4096])])
        conn.reset_mock()
        with patch("deckbridge.host.client.select.select", return_value=([], [], [])):
            BridgeClient.send_capsule(conn, "/v1/boot/next/stage", data, headers)
        self.assertEqual(conn.send.call_args_list, [call(data[:4096]), call(data[4096:])])

    def test_deploy_checks_hidden_digest_then_verifies_new_link(self):
        client = BridgeClient("https://192.0.2.2", "a" * 64, "b" * 64)
        boot, old_sha, old_build = "1234567890abcdef", "1" * 64, "2" * 40
        new_sha, new_build = "3" * 64, "4" * 40
        state = {"state": "exposed", "boot_id": boot, "sha256": old_sha, "build_id": old_build}
        reply = {"boot_id": boot, "usb_link": 42, "reboot_nonce": "5" * 16, "reply": "Hello"}
        verified = {"boot_id": boot, "usb_link": 43, "build_id": new_build,
                    "reply": "Hello again", "deck_boot_verified": True}
        staged = {"state": "ready", "verified_sha256": new_sha, "build_id": new_build, "exposed": False}
        queued = {"queued": True, "deck_reboot_verified": False}
        with patch("deckbridge.host.ram_media.approved",
                   return_value=({"source_commit": "6" * 40, "build_id": new_build}, b"image")), \
             patch.object(client, "boot_status", return_value=state), \
             patch.object(client, "usb_reply", return_value=reply), \
             patch.object(client, "verify_boot_reply", return_value=verified) as verify, \
             patch.object(client, "request") as request:
            request.side_effect = [
                ("application/json", json.dumps(staged).encode()),
                ("application/json", json.dumps(queued).encode()),
            ]
            self.assertEqual(client.deploy("candidate", new_sha)["reply"], "Hello again")
            verify.assert_called_once_with("candidate", new_sha, after_link=42, expected_bridge_boot=boot)
            upload, activate = request.call_args_list
            self.assertEqual(upload.args[:3], ("PUT", "/v1/boot/next/stage", b"image"))
            self.assertEqual(upload.args[3]["X-Active-SHA256"], old_sha)
            self.assertEqual(activate.args, ("POST", "/v1/boot/next/activate"))
            self.assertEqual(activate.kwargs["headers"]["X-Next-Build-Id"], new_build)
            self.assertEqual(activate.kwargs["headers"]["X-Reboot-Nonce"], reply["reboot_nonce"])
            request.reset_mock()
            verify.reset_mock()
            request.side_effect = [("application/json", json.dumps({**staged, "exposed": True}).encode())]
            with self.assertRaisesRegex(ValueError, "hidden candidate"):
                client.deploy("candidate", new_sha)
            self.assertEqual(request.call_count, 1)
            verify.assert_not_called()

    def test_staging_only(self):
        c=BridgeClient("https://192.0.2.2","a"*64,"b"*64);sha="c"*64
        status={"state":"armed","boot_id":"1234567890abcdef","epoch":"00000001"}
        with patch("deckbridge.host.ram_media.approved",return_value=({"source_commit":"d"*40},b"image")),patch.object(c,"boot_status",return_value=status),patch.object(c,"request",return_value=("application/json",json.dumps({"state":"ready","verified_sha256":sha,"exposed":False,"physical_activation_required":True}).encode())) as call:
            self.assertFalse(c.boot_stage("local",sha)["deck_boot_verified"])
            self.assertEqual(call.call_args.args[:2],("PUT","/v1/boot/stage"))
        with patch("deckbridge.host.ram_media.approved",return_value=({"source_commit":"d"*40},b"image")),patch.object(c,"boot_status",return_value={**status,"state":"exposed"}),patch.object(c,"request") as call:
            with self.assertRaises(ValueError):c.boot_stage("local",sha)
            call.assert_not_called()
    def test_legacy_refused(self):
        c=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        with patch.object(c,"status",return_value={"capabilities":{}}):
            with self.assertRaises(ValueError):c.boot_status()

    def test_automatic_dev_stage_requires_exact_offer_and_keeps_boot_unverified(self):
        client=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        boot,digest="1234567890abcdef","c"*64
        status={"state":"empty","boot_id":boot,"bootstrap_state":"offered","bootstrap_sha256":digest}
        result={"state":"ready","verified_sha256":digest,"exposed":False,"physical_activation_required":False}
        meta={"source_commit":"d"*40,"build_id":"e"*40,"runtime_mode":"dev"}
        with patch("deckbridge.host.ram_media.verify_sd_candidate",return_value=meta) as approved, \
             patch("deckbridge.host.ram_media.approved",return_value=(meta,b"x")), \
             patch.object(client,"boot_status",return_value=status) as boot_status, \
             patch.object(client,"request",return_value=("application/json",json.dumps(result).encode())) as request:
            self.assertFalse(client.boot_stage("candidate",digest,sd_dev_config="card",automatic=True)["deck_boot_verified"])
            approved.assert_called_once()
            method,path,_,headers=request.call_args.args
            self.assertEqual((method,path,headers["X-Boot-Id"]),("PUT","/v1/boot/bootstrap",boot))
            self.assertNotIn("X-Boot-Epoch",headers)
            request.reset_mock()
            for update in ({"bootstrap_state":"expired"},{"bootstrap_sha256":"e"*64},{"state":"ready"}):
                boot_status.return_value={**status,**update}
                with self.assertRaisesRegex(ValueError,"exact capsule"):
                    client.boot_stage("candidate",digest,sd_dev_config="card",automatic=True)
            request.assert_not_called()
    def test_fixed_sd_dev_ready_is_not_model_reply(self):
        from deckbridge.host.ram_media import DEV_READY
        client=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        boot,build,digest="1234567890abcdef","d"*40,"c"*64
        meta={"source_commit":"e"*40,"build_id":build,"runtime_mode":"dev",
              "model_index":2,"model_id":"QWEN17"}
        exposed={"boot_id":boot,"state":"exposed","source_commit":meta["source_commit"],
                 "build_id":build,"sha256":digest}
        frame={"boot_id":boot,"usb_link":43,"build_id":build,"model_index":2,
               "reboot_nonce":"9"*16,"reply":DEV_READY}
        with patch("deckbridge.host.ram_media.verify_sd_candidate",
                   return_value={"runtime_mode":"dev","build_id":build}) as check, \
             patch("deckbridge.host.ram_media.approved",return_value=(meta,b"image")), \
             patch.object(client,"boot_status",return_value=exposed), \
             patch.object(client,"usb_reply",return_value=frame) as reply:
            result=client.verify_boot_reply("candidate",digest,after_link=42,sd_dev_config="cfg")
            self.assertTrue(result["deck_boot_verified"])
            self.assertEqual(result["event"],"dev-ready")
            self.assertFalse(result["model_inference"])
            check.assert_called_once_with("candidate",digest,"cfg")
            reply.assert_called_once_with(expected_build_id=build,after_link=42,expected_model=2)
            for bad in ({**frame,"reply":"Hello"}, {**frame,"reply":"DECKAI DEV READY\n"},
                        {**frame,"reboot_nonce":""}):
                reply.return_value=bad
                with self.assertRaisesRegex(ValueError,"no matching native"):
                    client.verify_boot_reply("candidate",digest,sd_dev_config="cfg")
            reply.return_value=frame
            with self.assertRaisesRegex(ValueError,"not model inference"):
                client.verify_boot_reply("candidate",digest)

    def test_dev_ready_hardware_is_bounded_and_not_connection_proof(self):
        from deckbridge.host.ram_media import DEV_READY,parse_dev_ready
        # One consistent segment-0 type-0 RTL8822CE candidate record.
        h=[0]*16
        h[0]=0xc82210ec
        h[2]=0x02800001
        h[11]=0x123410ec
        frame="DLOG net-pci:"+"".join(f"{w:08x}" for w in [1,1,1,0,0x400,1,*h])+"\n"
        ready=DEV_READY+"DEV HW BT_PORT=5\n"+frame
        report=parse_dev_ready(ready)
        self.assertEqual(report["bluetooth"]["root_port"],5)
        self.assertFalse(report["bluetooth"]["hci_initialized"])
        self.assertEqual(report["network"]["devices"][0]["candidate"],"rtw8822ce")
        self.assertFalse(report["network"]["wifi_connected"])
        self.assertIsNone(report["network"]["ip_address"])
        self.assertEqual(parse_dev_ready(DEV_READY)["status"],"legacy-no-hardware-report")
        omitted=parse_dev_ready(DEV_READY+"DEV HW BT_PORT=0\nDEV HW NET=serial-only\n")
        self.assertTrue(omitted["network_serial_only"])
        self.assertFalse(omitted["bluetooth"]["route_mapped"])
        hci="DECKAI_BT_HCI_V1=d3135335020100810a0c000a5d002288\n"
        observed=parse_dev_ready(ready+hci)["bluetooth"]
        self.assertEqual((observed["vid_pid"],observed["hci_revision"],observed["event_endpoint"]),
                         ("13d3:3553",12,0x81))
        self.assertTrue(observed["hci_initialized"])
        rom=parse_dev_ready(ready+hci.rstrip()+",rom=03\n")["bluetooth"]
        self.assertEqual(rom["rom_version"],3)
        failure=parse_dev_ready(ready+"DECKAI_BT_HCI_V1=err:fffffff8\n")["bluetooth"]
        self.assertEqual(failure["hci_status"],-8)
        self.assertFalse(failure["hci_initialized"])
        for malformed in (ready.replace("PORT=5","PORT=256"),ready[:-1],
                          ready+"extra\n",ready.replace("net-pci:","net-pci:xyz"),
                          DEV_READY+"x"*901,ready+hci+hci,
                          ready.replace("PORT=5","PORT=0")+hci,ready+hci.replace("d313","d413")):
            with self.assertRaises(ValueError):
                parse_dev_ready(malformed)

    def test_bluetooth_feature_receipt_classic_le_and_errors(self):
        from deckbridge.host.ram_media import DEV_READY,parse_dev_ready
        prefix=DEV_READY+"DEV HW BT_PORT=5\nDEV HW NET=serial-only\n"
        hci="DECKAI_BT_HCI_V1=d3135335000000810a0c000a5d002288\n"
        caps="DECKAI_BT_CAPS_V1="
        def decode(value,version=hci,head=prefix):
            return parse_dev_ready(head+version+caps+value+"\n")["bluetooth"]
        both=decode("ffff8ffe40000080,0100000000000000")["capabilities"]
        self.assertTrue(both["lmp"]["classic_supported"])
        self.assertTrue(both["lmp"]["le_supported"])
        self.assertEqual(both["le"],{"state":"reported","mask_hex":"0100000000000000"})
        classic=decode("ffff8ffe00000080,skip")["capabilities"]
        self.assertFalse(classic["lmp"]["le_supported"])
        self.assertEqual(classic["le"]["state"],"not_queried")
        le_only=decode("0000000060000000,0000000000000000")["capabilities"]
        self.assertFalse(le_only["lmp"]["classic_supported"])
        self.assertTrue(le_only["lmp"]["le_supported"])
        self.assertEqual(decode("err:fffffffc,skip")["capabilities"]["lmp"]["status"],-4)
        self.assertEqual(decode("ffff8ffe40000080,err:00000001")["capabilities"]["le"]["status"],1)
        unavailable=decode("skip,skip","DECKAI_BT_HCI_V1=err:fffffff9\n",
                           prefix.replace("BT_PORT=5","BT_PORT=0"))
        self.assertFalse(unavailable["hci_initialized"])
        for bad in ("ffff8ffe00000080,0100000000000000","skip,err:00000001",
                    "err:00000000,skip","err:fffffff5,skip","0,skip",
                    "ffff8ffe40000080,skip,skip"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decode(bad)
        with self.assertRaises(ValueError):
            decode("ffff8ffe40000080,skip","DECKAI_BT_HCI_V1=err:fffffff8\n")

    def test_classic_inquiry_receipt_only_lists_unpaired_keyboard_candidates(self):
        import struct
        from deckbridge.host.ram_media import DEV_READY,parse_dev_ready
        prefix=DEV_READY+"DEV HW BT_PORT=5\nDEV HW NET=serial-only\n"
        hci="DECKAI_BT_HCI_V1=d3135335000000810a0c000a5d002288\n"
        caps="DECKAI_BT_CAPS_V1=ffff8ffe40000080,skip\n"
        line="DECKAI_BT_INQUIRY_V1="
        def decode(value,base=prefix+hci+caps):
            return parse_dev_ready(base+line+value+"\n")["bluetooth"]["inquiry"]
        # Synthetic address 02:00:00:00:00:01 in Bluetooth wire byte order.
        record=bytes.fromhex("010000000002400500")
        good=struct.pack("<HBB",3,1,0)+record+bytes(27)
        observed=decode("ok:"+good.hex())
        self.assertEqual(observed,{"state":"complete","response_count":3,
            "keyboard_candidates":[{"address":"02:00:00:00:00:01",
                "class_of_device":"000540","paired":False}]})
        self.assertEqual(decode("off")["state"],"disabled")
        self.assertEqual(decode("skip")["state"],"not_queried")
        self.assertEqual(decode("err:fffffffa")["state"],"incomplete_or_error")
        for raw in (struct.pack("<HBB",1,2,0)+record*2+bytes(18),
                    struct.pack("<HBB",3,2,0)+record*2+bytes(18),
                    good[:-1]+b"\x01",good[:3]+b"\x01"+good[4:],
                    good[:10]+bytes.fromhex("800500")+good[13:]):
            with self.assertRaises(ValueError):
                decode("ok:"+raw.hex())
        with self.assertRaises(ValueError):
            decode("ok:"+good.hex(),prefix+hci+caps.replace("40000080","60000080"))
        with self.assertRaises(ValueError):
            decode("err:00000000")

    def test_observe_approved_dev_after_disconnect_without_authorizing_reboot(self):
        from deckbridge.host.ram_media import DEV_READY
        client=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        boot,build,sha="1234567890abcdef","2"*40,"3"*64
        meta={"source_commit":"4"*40,"build_id":build,"runtime_mode":"dev",
              "model_index":2,"model_id":"QWEN17"}
        state={"state":"exposed","boot_id":boot,"sha256":sha,"build_id":build,
               "source_commit":meta["source_commit"]}
        reply={"boot_id":boot,"usb_link":42,"reboot_nonce":"","reply":DEV_READY}
        with patch.object(client,"_approved_boot",return_value=(meta,b"image")), \
             patch.object(client,"boot_status",return_value=state), \
             patch.object(client,"usb_reply",return_value=reply) as observed, \
             patch.object(client,"request") as request:
            evidence=client.verify_boot_reply("candidate",sha,after_link=41,
                expected_bridge_boot=boot,sd_dev_config="cfg",observe_only=True)
            self.assertTrue(evidence["native_build_observed"])
            self.assertTrue(evidence["fresh_link_verified"])
            self.assertFalse(evidence["deck_boot_verified"])
            self.assertFalse(evidence["reboot_nonce_present"])
            self.assertEqual(evidence["event"],"dev-observed")
            observed.assert_called_with(expected_build_id=build,after_link=41,expected_model=2)
            with self.assertRaisesRegex(ValueError,"READY/reboot nonce"):
                client.reboot_deck("candidate",sha,sd_dev_config="cfg")
            with self.assertRaisesRegex(ValueError,"only available"):
                client.verify_boot_reply("candidate",sha,observe_only=True)
            with self.assertRaises(BridgeRestarted):
                client.verify_boot_reply("candidate",sha,expected_bridge_boot="0"*16,
                    sd_dev_config="cfg",observe_only=True)
            request.assert_not_called()

    def test_fixed_sd_dev_warm_deploy_reuses_existing_nonce_protocol(self):
        from deckbridge.host.ram_media import DEV_READY
        client=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        boot,old_sha,old_build="1234567890abcdef","1"*64,"2"*40
        new_sha,new_build="3"*64,"4"*40
        state={"state":"exposed","boot_id":boot,"sha256":old_sha,"build_id":old_build}
        reply={"boot_id":boot,"usb_link":42,"reboot_nonce":"5"*16,"reply":DEV_READY}
        meta={"source_commit":"6"*40,"build_id":new_build,"runtime_mode":"dev",
              "model_index":2,"model_id":"QWEN17"}
        staged={"state":"ready","verified_sha256":new_sha,"build_id":new_build,"exposed":False}
        queued={"queued":True,"deck_reboot_verified":False}
        with patch.object(client,"_approved_boot",return_value=(meta,b"image")), \
             patch.object(client,"boot_status",return_value=state), \
             patch.object(client,"usb_reply",return_value=reply) as observed, \
             patch.object(client,"verify_boot_reply",return_value={"event":"dev-ready","deck_boot_verified":True}) as verify, \
             patch.object(client,"request",side_effect=[
                 ("application/json",json.dumps(staged).encode()),
                 ("application/json",json.dumps(queued).encode())]) as request:
            self.assertEqual(client.deploy("new",new_sha,sd_dev_config="cfg")["event"],"dev-ready")
            verify.assert_called_once_with("new",new_sha,after_link=42,
                                            expected_bridge_boot=boot,sd_dev_config="cfg")
            self.assertEqual(request.call_count,2)
            request.reset_mock()
            observed.return_value={**reply,"reply":"Hello"}
            with self.assertRaisesRegex(ValueError,"current fixed-SD READY"):
                client.deploy("new",new_sha,sd_dev_config="cfg")
            request.assert_not_called()

    def test_sd_dev_approval_refuses_other_mode_before_request(self):
        client=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        with patch("deckbridge.host.ram_media.verify_sd_candidate",
                   return_value={"runtime_mode":"model","build_id":"d"*40}), \
             patch("deckbridge.host.ram_media.approved",
                   return_value=({"runtime_mode":"model","build_id":"d"*40},b"image")), \
             patch.object(client,"request") as request:
            with self.assertRaisesRegex(ValueError,"explicit fixed-SD Dev Mode"):
                client.boot_stage("candidate","c"*64,sd_dev_config="cfg")
            request.assert_not_called()
