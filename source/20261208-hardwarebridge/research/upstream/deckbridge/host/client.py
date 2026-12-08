"""Pinned HTTPS client for CoreS3. No emulated success."""
import hashlib
import hmac
import http.client
import json
import os
import re
import select
import ssl
import time
import uuid
from urllib.parse import urlsplit
from .media import approved_candidate, parse_json
from .capabilities import normalize
from .device_lease import serialized_method

KEYS=frozenset([f"KEY_{i}" for i in range(1,9)]+["UP","DOWN","LEFT","RIGHT","ENTER","ESC"])
BOOT_READS=frozenset({"/v1/status","/v1/boot/status","/v1/usb/reply","/v1/usb/gpu"})

class BridgeRestarted(ValueError):
    """The observed CoreS3 boot no longer owns the volatile deployment."""


class BridgeClient:
    def __init__(self,url,pin,token):
        u=urlsplit(url)
        if (u.scheme!="https" or not u.hostname or u.username or u.password or
            u.path not in ("","/") or u.query or u.fragment):
            raise ValueError("explicit https://device[:port] required")
        if not re.fullmatch(r"[0-9a-fA-F]{64}",pin):
            raise ValueError("physically verified TLS certificate SHA-256 required")
        if not re.fullmatch(r"[0-9a-fA-F]{64}",token):
            raise ValueError("256-bit hex pairing token required")
        self.host,self.port,self.pin,self.token=u.hostname,u.port or 443,pin.lower(),token
    @classmethod
    def configured(cls):
        from pathlib import Path
        url=os.environ.get("DECKBRIDGE_URL","")
        pairing=os.environ.get("DECKBRIDGE_PAIRING_DIR")
        if pairing:
            # Reuse existing lab credentials without copying them into source
            # or passing secrets as command arguments.
            from package_runtime import regular_bytes
            root=Path(pairing)
            token=regular_bytes(root/"token.txt",256).decode("ascii").strip()
            cert=regular_bytes(root/"cert.pem",16384).decode("ascii")
            pin=hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert)).hexdigest()
            return cls(url,pin,token)
        return cls(url,os.environ.get("DECKBRIDGE_CERT_SHA256",""),
                   os.environ.get("DECKBRIDGE_TOKEN",""))
    @staticmethod
    def send_capsule(conn, path, body, headers):
        # Leave time for ESP32 to accept the upload headers. Pace 4 KiB writes
        # and stop sending immediately if the device rejects the request.
        if not isinstance(body, bytes) or headers.get("Content-Length") != str(len(body)):
            raise ValueError("boot upload requires an exact Content-Length")
        conn.putrequest("PUT", path, skip_accept_encoding=True)
        for key, value in headers.items():
            conn.putheader(key, value)
        conn.endheaders()
        if select.select([conn.sock], [], [], 0.2)[0]:
            return
        for offset in range(0, len(body), 4096):
            conn.send(body[offset:offset + 4096])
            if select.select([conn.sock], [], [], 0.002)[0]:
                break

    def request(self,method,path,body=None,headers=None,limit=65536,timeout=10):
        # A self-signed certificate is authenticated by exact out-of-band pin,
        # BEFORE credentials or request body are sent. No redirects or proxy.
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname=False
        ctx.verify_mode=ssl.CERT_NONE
        ctx.minimum_version=ssl.TLSVersion.TLSv1_2
        conn=http.client.HTTPSConnection(self.host,self.port,context=ctx,timeout=timeout)
        try:
            try:
                conn.connect()
            except TimeoutError:
                if method!="GET" or path not in BOOT_READS or body is not None:
                    raise
                # Surface observed intermittent handshake timeouts while
                # reading native evidence. Retry only before sending a GET.
                conn.close()
                conn.connect()
            der=conn.sock.getpeercert(binary_form=True)
            if not der or not hmac.compare_digest(hashlib.sha256(der).hexdigest(),self.pin):
                raise ValueError("device certificate pin mismatch; no request sent")
            h={"Authorization":"Bearer "+self.token,"Connection":"close",**(headers or {})}
            if method == "PUT" and path in ("/v1/boot/stage", "/v1/boot/next/stage", "/v1/boot/bootstrap"):
                self.send_capsule(conn, path, body, h)
            else:
                conn.request(method,path,body=body,headers=h)
            response=conn.getresponse()
            data=response.read(limit+1)
            if len(data)>limit:
                raise ValueError("response exceeds bound")
            if not 200<=response.status<300:
                raise ValueError(f"bridge HTTP {response.status}; do not retry an unknown action")
            return response.getheader("Content-Type","").split(";")[0],data
        finally:
            conn.close()
    def json_request(self,method,path,body=None):
        kind,data=self.request(method,path,None if body is None else json.dumps(body).encode(),
                              {"Content-Type":"application/json"})
        if kind!="application/json":
            raise ValueError("expected JSON response")
        return parse_json(data)
    def status(self):
        return normalize(self.json_request("GET","/v1/status"))
    def snapshot(self):
        if self.status().get("capabilities",{}).get("snapshot") is not True:
            raise ValueError("camera capability unavailable")
        kind,data=self.request("GET","/v1/snapshot",limit=512<<10)
        if kind!="image/jpeg" or not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
            raise ValueError("invalid JPEG response")
        return data
    def arm(self,capability,status=None):
        s=self.status() if status is None else status
        if s.get("capabilities",{}).get(capability) is not True or s.get("armed") is not True:
            raise ValueError("capability unavailable or device not physically armed")
        ids={k:s.get(k) for k in ("boot_id","arm_epoch")}
        if any(not isinstance(v,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}",v) for v in ids.values()):
            raise ValueError("invalid device session identifiers")
        return {"request_id":str(uuid.uuid4()),**ids}
    @serialized_method
    def tap(self,key):
        if key not in KEYS:
            raise ValueError("navigation key not permitted")
        status=self.status()
        session=self.arm("hid_tap",status)
        if status.get("protocol") in ("cores3-lab-ascii-v1","hardwarebridge-cores3-v1"):
            if not re.fullmatch(r"[0-9a-f]{16}",session["boot_id"]) or not re.fullmatch(
                    r"[0-9a-f]{8}",session["arm_epoch"]):
                raise ValueError("invalid lab session")
            request_id=uuid.UUID(session["request_id"]).hex
            body=f"{request_id} {session['boot_id']} {session['arm_epoch']} {key}".encode("ascii")
            kind,data=self.request("POST","/v1/hid/tap",body,{"Content-Type":"text/plain"})
            result=parse_json(data)
            if (kind!="application/json" or result.get("action_id")!=request_id or
                result.get("report_sent") is not True or result.get("release_sent") is not True):
                raise ValueError("HID outcome unknown; observe target before any new action")
            return {**result,"target_effect_verified":False}
        return self.json_request("POST","/v1/hid/tap",{"key":key,**session})
    def disarm(self):
        return self.json_request("POST","/v1/hid/disarm",{})
    def usb_preboot(self):
        status = self.status()
        marker = self.json_request("GET", "/v1/usb/preboot")
        index = marker.get("model_index")
        if (not status.get("boot_id") or marker.get("boot_id") != status["boot_id"]
                or marker.get("phase") != "uefi" or marker.get("event") != "model-ready"
                or type(index) is not int or not 1 <= index <= 8):
            raise ValueError("invalid or stale USB preboot marker")
        return marker
    def usb_reply(self, *, expected_build_id=None, after_link=None, expected_model=None):
        if expected_build_id is not None and not re.fullmatch(r"[0-9a-f]{40}", expected_build_id):
            raise ValueError("expected build ID must be a full lowercase Git SHA")
        if after_link is not None and (type(after_link) is not int or not 0 <= after_link < 2**32):
            raise ValueError("USB link generation must be a uint32")
        status = self.status()
        frame = self.json_request("GET", "/v1/usb/reply")
        raw = frame.get("reply_hex")
        build_id = frame.get("build_id", "")
        link = frame.get("usb_link")
        if (not status.get("boot_id") or frame.get("boot_id") != status["boot_id"]
                or frame.get("phase") != "native" or frame.get("event") != "model-reply"
                or type(frame.get("model_index")) is not int or not 1 <= frame["model_index"] <= 4
                or not isinstance(raw, str) or not 0 < len(raw) <= 1800 or len(raw) % 2
                or any(c not in "0123456789abcdef" for c in raw)
                or not isinstance(build_id, str) or (build_id and not re.fullmatch(r"[0-9a-f]{40}", build_id))
                or ("usb_link" in frame and (type(link) is not int or not 0 <= link < 2**32))):
            raise ValueError("invalid or stale native USB reply")
        if expected_model is not None and frame["model_index"]!=expected_model:
            raise ValueError("native reply did not report the expected model index")
        if expected_build_id is not None and build_id != expected_build_id:
            raise ValueError("native reply did not report the expected build ID")
        if after_link is not None and (link is None or not 0 < (link - after_link) % 2**32 < 2**31):
            raise ValueError("native reply did not arrive on a newer USB link")
        return {**frame, "reply": bytes.fromhex(raw).decode("utf-8")}
    def gpu_info(self):
        from .gpu_info import read
        return read(self)
    def metrics(self,request_id=None):
        from .metrics import read
        return read(self,request_id)
    def chat_status(self):
        from .chat import validate_status
        s=self.status()
        if s.get("capabilities",{}).get("deck_chat") is not True:
            raise ValueError("CoreS3 remote chat firmware unavailable")
        result=self.json_request("GET","/v1/chat/status")
        if s.get("capabilities",{}).get("deck_models") is not True:
            result.setdefault("model_index",2)  # legacy 0.3 only supported QWEN17
        return validate_status(result,s.get("boot_id"))
    @serialized_method
    def chat(self,prompt,*,timeout=120):
        from .chat import ask
        return ask(self,prompt,timeout=timeout)
    def uart_read(self,cursor=0,limit=512):
        if type(cursor) is not int or not 0<=cursor<=2**64-1 or type(limit) is not int or not 1<=limit<=512:
            raise ValueError("UART cursor or limit outside supported bounds")
        status=self.status()
        if status.get("capabilities",{}).get("uart_read") is not True:
            raise ValueError("UART capture unavailable or locally disabled")
        result=self.json_request("GET",f"/v1/uart/log?cursor={cursor}&limit={limit}")
        from .uart import validate_page
        return validate_page(result,cursor,limit,status.get("boot_id"))
    def boot_status(self):
        s=self.status()
        if s.get("capabilities",{}).get("deck_boot_stage") is not True:
            raise ValueError("CoreS3 virtual boot capability unavailable")
        result=self.json_request("GET","/v1/boot/status")
        if (result.get("boot_id")!=s.get("boot_id") or result.get("image_bytes")!=4194304 or
            result.get("state") not in ("empty","armed","receiving","ready","exposed") or
            result.get("volatile") is not True or result.get("physical_activation_required") is not True):
            raise ValueError("invalid boot capsule status")
        return result
    @staticmethod
    def _approved_boot(directory,approved_sha,sd_dev_config=None):
        from .ram_media import approved, verify_sd_candidate
        if sd_dev_config is None:
            return approved(directory,approved_sha)
        # Explicit experimental path only. Verify the actual image and enrolled
        # card marker before sending any request. Never enable legacy USB boot.
        proof=verify_sd_candidate(directory,approved_sha,sd_dev_config)
        meta,raw=approved(directory,approved_sha,allow_sd_preview=True)
        if (proof.get("runtime_mode")!="dev" or meta.get("runtime_mode")!="dev"
                or proof.get("build_id")!=meta.get("build_id")
                or proof.get("bt_inquiry",False)!=meta.get("bt_inquiry",False)
                or proof.get("bt_peer")!=meta.get("bt_peer")
                or proof.get("wifi_init",False)!=meta.get("wifi_init",False)):
            raise ValueError("explicit fixed-SD Dev Mode candidate required")
        return meta,raw

    @serialized_method
    def boot_stage(self,directory,approved_sha,*,sd_dev_config=None,automatic=False):
        from .ram_media import upload_body
        meta,raw=self._approved_boot(directory,approved_sha,sd_dev_config)
        state=self.boot_status()
        boot,epoch=state.get("boot_id"),state.get("epoch")
        if not isinstance(boot,str) or not re.fullmatch(r"[0-9a-f]{16}",boot):
            raise ValueError("invalid bridge boot identity")
        if automatic:
            if (state.get("state")!="empty" or state.get("bootstrap_state")!="offered" or
                state.get("bootstrap_sha256")!=approved_sha):
                raise ValueError("CoreS3 did not offer automatic upload for this exact capsule")
            endpoint="/v1/boot/bootstrap"
            session={}
        else:
            if state.get("state")!="armed" or not isinstance(epoch,str) or not re.fullmatch(r"[0-9a-f]{8}",epoch):
                raise ValueError("locally arm a new capsule; no remote activation")
            endpoint="/v1/boot/stage"
            session={"X-Boot-Epoch":epoch}
        raw, format_header = upload_body(raw, state.get("sparse_upload") is True)
        headers={**format_header,**session,
            "Content-Type":"application/octet-stream","Content-Length":str(len(raw)),
            "X-Image-SHA256":approved_sha,"X-Source-Commit":meta["source_commit"],
            "X-Boot-Id":boot}
        if "build_id" in meta:
            headers["X-Build-Id"]=meta["build_id"]
        kind,data=self.request("PUT",endpoint,raw,headers,timeout=130)
        result=parse_json(data)
        physical_activation=not automatic
        if (kind!="application/json" or result.get("state")!="ready" or
            result.get("verified_sha256")!=approved_sha or result.get("exposed") is not False or
            result.get("physical_activation_required") is not physical_activation):
            raise ValueError("device did not confirm staged, hidden capsule")
        return {**result,"deck_boot_verified":False}
    def verify_boot_reply(self, directory, approved_sha, *, after_link=None, expected_bridge_boot=None, sd_dev_config=None, observe_only=False):
        from .ram_media import parse_dev_ready
        if observe_only and sd_dev_config is None:
            raise ValueError("read-only observation is only available for fixed-SD Dev Mode")
        meta, _ = self._approved_boot(directory,approved_sha,sd_dev_config)
        expected_build = meta.get("build_id", meta["source_commit"])
        state = self.boot_status()
        if expected_bridge_boot is not None and state["boot_id"] != expected_bridge_boot:
            raise BridgeRestarted("CoreS3 restarted during activation; its volatile capsule was lost")
        if (state.get("state") != "exposed" or state.get("sha256") != approved_sha
                or state.get("source_commit") != meta["source_commit"]
                or state.get("build_id", state.get("source_commit")) != expected_build):
            raise ValueError("CoreS3 is not exposing the approved capsule")
        from .ram_media import expected_model
        reply = self.usb_reply(expected_build_id=expected_build, after_link=after_link,
                               expected_model=expected_model(meta))
        confirmed = self.boot_status()
        if expected_bridge_boot is not None and confirmed["boot_id"] != expected_bridge_boot:
            raise BridgeRestarted("CoreS3 restarted during activation; its volatile capsule was lost")
        # Heap telemetry changes as each pinned HTTPS connection is served.
        # Compare the complete deployment state except that live measurement.
        stable = lambda value: {k:v for k,v in value.items() if k!="psram"}
        if reply["boot_id"] != state["boot_id"] or stable(confirmed) != stable(state):
            raise ValueError("the CoreS3 capsule changed during reply verification")
        if not reply["reply"].strip() or "\0" in reply["reply"]:
            raise ValueError("the deployed model reply did not contain usable text")
        if sd_dev_config is not None:
            try:
                hardware=parse_dev_ready(reply["reply"])
                inquiry=hardware.get("bluetooth",{}).get("inquiry")
                if meta.get("bt_inquiry",False):
                    if inquiry is None or inquiry["state"]=="disabled":
                        raise ValueError("approved inquiry receipt missing")
                elif inquiry is not None and inquiry["state"]!="disabled":
                    raise ValueError("unexpected active inquiry in ordinary Dev candidate")
                nonce=reply.get("reboot_nonce","")
                warm_ready=isinstance(nonce,str) and bool(re.fullmatch(r"[0-9a-f]{16}",nonce))
                if not warm_ready and not observe_only:
                    raise ValueError("invalid reboot nonce")
            except (TypeError,ValueError) as exc:
                raise ValueError("no matching native fixed-SD Dev READY/reboot nonce") from exc
            result={**reply,"event":"dev-ready","runtime_mode":"dev","model_inference":False,
                    "hardware":hardware,"capsule_sha256":approved_sha,"deck_boot_verified":True}
            if observe_only:
                # A fresh matching native receipt is useful after Wi-Fi loss,
                # but it does not grant permission to stage or reboot.
                result.update(event="dev-observed",deck_boot_verified=False,
                              native_build_observed=True,observation_only=True,
                              fresh_link_verified=after_link is not None,
                              reboot_nonce_present=warm_ready)
            return result
        if reply["reply"].startswith("DECKAI DEV READY"):
            raise ValueError("diagnostic READY is not model inference")
        return {**reply, "capsule_sha256": approved_sha, "deck_boot_verified": True}
    @staticmethod
    def reboot_headers(reply, active_sha):
        nonce = reply.get("reboot_nonce")
        link = reply.get("usb_link")
        if not isinstance(nonce, str) or not re.fullmatch(r"[0-9a-f]{16}", nonce) or link is None:
            raise ValueError("the idle Deck has not armed this capsule for a reboot")
        return {"X-Boot-Id": reply["boot_id"], "X-USB-Link": f"{link:08x}",
                "X-Reboot-Nonce": nonce, "X-Active-SHA256": active_sha}

    @serialized_method
    def queue_reboot(self, endpoint, headers):
        kind, body = self.request("POST", endpoint, headers=headers)
        result = parse_json(body)
        if kind != "application/json" or result != {"queued": True, "deck_reboot_verified": False}:
            raise ValueError("CoreS3 did not confirm a queued reboot")
        return result

    @serialized_method
    def reboot_deck(self, directory, approved_sha, *, sd_dev_config=None):
        reply = self.verify_boot_reply(directory, approved_sha, **({"sd_dev_config":sd_dev_config} if sd_dev_config is not None else {}))
        headers = self.reboot_headers(reply, approved_sha)
        result = self.queue_reboot("/v1/boot/reboot", headers)
        return {**result, "previous_usb_link": reply["usb_link"]}

    @serialized_method
    def deploy(self, directory, approved_sha, *, timeout=360, expected_active=None, cpu_test=False, sd_dev_config=None):
        from .ram_media import parse_dev_ready, upload_body
        if sd_dev_config is not None and cpu_test:
            raise ValueError("Dev Mode cannot run a model CPU experiment")
        if type(timeout) is not int or not 10 <= timeout <= 1800:
            raise ValueError("verification timeout must be between 10 and 1800 seconds")
        meta, raw = self._approved_boot(directory,approved_sha,sd_dev_config)
        expected_build = meta.get("build_id")
        if not expected_build:
            raise ValueError("candidate must identify the exact EFI/kernel build")
        state = self.boot_status()
        active_sha, active_build = state.get("sha256"), state.get("build_id")
        if (state.get("state") != "exposed" or not isinstance(active_sha, str)
                or not re.fullmatch(r"[0-9a-f]{64}", active_sha)
                or not isinstance(active_build, str) or not re.fullmatch(r"[0-9a-f]{40}", active_build)
                or active_sha == approved_sha):
            raise ValueError("online deployment requires a running capsule and a distinct approved image")
        reply = self.usb_reply(expected_build_id=active_build)
        if reply["boot_id"] != state["boot_id"] or not reply["reply"].strip():
            raise ValueError("current capsule and native USB evidence do not match")
        if sd_dev_config is not None:
            try:
                parse_dev_ready(reply["reply"])
                if active_build==expected_build:
                    raise ValueError("same build")
            except ValueError as exc:
                raise ValueError("warm Dev deployment requires current fixed-SD READY and distinct build") from exc
        elif reply["reply"].startswith("DECKAI DEV READY"):
            raise ValueError("use explicit fixed-SD Dev Mode deployment")
        if expected_active is not None:
            actual = {"sha256":active_sha,"build_id":active_build,
                      "boot_id":state["boot_id"],"usb_link":reply.get("usb_link")}
            if actual != expected_active:
                raise ValueError("active deployment baseline changed; no mutation sent")
        from .ram_media import expected_model
        if expected_model(meta)!=2 and self.status().get("capabilities",{}).get("deck_models") is not True:
            raise ValueError("CoreS3 multi-model firmware required")
        if cpu_test:
            if "cpu_profile" not in meta or "model_index" not in meta or self.status().get("capabilities",{}).get("deck_cpu_profile") is not True:
                raise ValueError("approved CPU profile and matching CoreS3 firmware required")
        if active_build==expected_build:
            # Same executable pair: distinct model, or explicit CPU test.
            from .ram_media import expected_model
            if ("model_index" not in meta or (not cpu_test and reply.get("model_index")==expected_model(meta)) or
                type(reply.get("model_index")) is not int or not 1<=reply["model_index"]<=4):
                raise ValueError("same-build deployment requires a distinct known model")
            if self.status().get("capabilities",{}).get("deck_models") is not True:
                raise ValueError("CoreS3 multi-model firmware required")
        if cpu_test or active_build==expected_build:
            # Verify the actual capsule catalogue, pair and optional CPU profile.
            from .release_loop import inspect
            checked,_=inspect(directory,approved_sha)
            if checked!=meta:raise ValueError("candidate changed during inspection")
        proof = self.reboot_headers(reply, active_sha)
        raw, format_header = upload_body(raw, state.get("sparse_upload") is True)
        headers = {**proof, **format_header, "Content-Type": "application/octet-stream", "Content-Length": str(len(raw)),
                   "X-Image-SHA256": approved_sha, "X-Source-Commit": meta["source_commit"],
                   "X-Build-Id": expected_build}
        kind, body = self.request("PUT", "/v1/boot/next/stage", raw, headers, timeout=130)
        staged = {"state": "ready", "verified_sha256": approved_sha,
                  "build_id": expected_build, "exposed": False}
        if kind != "application/json" or parse_json(body) != staged:
            raise ValueError("CoreS3 did not confirm the approved hidden candidate")
        self.queue_reboot("/v1/boot/next/activate", {
            **proof, "X-Next-SHA256": approved_sha, "X-Next-Build-Id": expected_build,
        })

        deadline = time.monotonic() + timeout
        while True:
            try:
                return self.verify_boot_reply(directory, approved_sha, after_link=reply["usb_link"],
                                              expected_bridge_boot=reply["boot_id"],
                                              **({"sd_dev_config":sd_dev_config} if sd_dev_config is not None else {}))
            except BridgeRestarted:
                raise
            except (ValueError, OSError, http.client.HTTPException):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ValueError("activation queued; no fresh matching reply before timeout") from None
                time.sleep(min(2, remaining))

    @serialized_method
    def stage(self,directory,approved_sha):
        manifest,raw=approved_candidate(directory,approved_sha)
        session=self.arm("media_stage")
        kind,data=self.request("PUT","/v1/media/stage",raw,{
            "Content-Type":"application/octet-stream",
            "Content-Length":str(len(raw)),
            "X-Image-SHA256":approved_sha,"X-Source-Commit":manifest["source_commit"],
            "X-Request-Id":session["request_id"],"X-Boot-Id":session["boot_id"],
            "X-Arm-Epoch":session["arm_epoch"]},timeout=120)
        if kind!="application/json":
            raise ValueError("expected stage JSON")
        result=parse_json(data)
        if result.get("verified_sha256")!=approved_sha:
            raise ValueError("device has not confirmed exact staged hash")
        return result
