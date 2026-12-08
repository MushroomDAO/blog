"""Opt-in remote chat POC over the existing pinned HTTPS/CDC connection."""
import re
import time
import http.client
from .media import parse_json

def valid_hex(value,n):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{"+str(n)+"}",value) is not None

def encode_prompt(prompt):
    if not isinstance(prompt,str):
        raise ValueError("prompt must be text")
    try:raw=prompt.encode("ascii")
    except UnicodeEncodeError as exc:raise ValueError("POC supports ASCII only") from exc
    if not 1<=len(raw)<=38 or not raw.strip() or any(x<32 or x>126 for x in raw):
        raise ValueError("prompt must be 1..38 printable ASCII bytes, nonblank")
    return raw

def validate_status(s,boot):
    if not isinstance(s,dict) or not valid_hex(boot,16) or s.get("boot_id")!=boot:
        raise ValueError("stale chat session")
    link=s.get("usb_link")
    if type(link) is not int or not 0<=link<2**32 or not valid_hex(s.get("build_id"),40):
        raise ValueError("invalid chat identity")
    if type(s.get("model_index")) is not int or not 1<=s["model_index"]<=4:
        raise ValueError("invalid running model")
    if s.get("state") not in ("idle","queued","sent","done","error"):
        raise ValueError("unknown chat state")
    for key in ("ready_nonce","request_id"):
        if s.get(key)!="" and not valid_hex(s.get(key),16):
            raise ValueError("invalid chat nonce")
    raw=s.get("reply_hex")
    if not isinstance(raw,str) or len(raw)>1800 or not re.fullmatch(r"(?:[0-9a-f]{2})*",raw):
        raise ValueError("invalid chat reply")
    if s["state"]=="done" and (not s["request_id"] or not raw):
        raise ValueError("incomplete chat reply")
    if s["state"]!="done" and raw:
        raise ValueError("unexpected chat reply")
    if s["state"] in ("queued","sent") and (not s["request_id"] or s["ready_nonce"]):
        raise ValueError("invalid in-flight chat state")
    return s

def ask(client,prompt,*,timeout=120):
    raw=encode_prompt(prompt)
    if type(timeout) is not int or not 5<=timeout<=600:
        raise ValueError("timeout must be 5..600 seconds")
    boot=client.boot_status()
    idle=client.chat_status()
    nonce=idle["ready_nonce"]
    if (boot.get("state")!="exposed" or boot.get("boot_id")!=idle["boot_id"] or
        boot.get("build_id")!=idle["build_id"] or not valid_hex(boot.get("sha256"),64) or
        idle["state"] in ("queued","sent") or not nonce):
        raise ValueError("no idle chat-enabled Deck capsule; do not retry an unknown action")
    headers={"Content-Type":"text/plain","X-Boot-Id":idle["boot_id"],
             "X-USB-Link":f'{idle["usb_link"]:08x}',"X-Reboot-Nonce":nonce,
             "X-Active-SHA256":boot["sha256"]}
    kind,body=client.request("POST","/v1/chat/ask",raw,headers)
    if kind!="application/json" or parse_json(body)!={"queued":True,"request_id":nonce,"inference_verified":False}:
        raise ValueError("request outcome unknown; inspect chat-status, do not resend")
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:result=client.chat_status()
        except (OSError,http.client.HTTPException):
            time.sleep(0.5);continue
        if any(result[k]!=idle[k] for k in ("boot_id","usb_link","build_id","model_index")):
            raise ValueError("Deck/CoreS3 session changed; request outcome unknown")
        if result["request_id"]==nonce:
            if result["state"]=="error":
                raise ValueError("Deck reported no complete answer or USB write failed")
            if result["state"]=="done":
                active=client.boot_status()
                if any(active.get(k)!=boot.get(k) for k in ("state","boot_id","build_id","sha256")):
                    raise ValueError("active capsule changed during chat")
                return {"request_id":nonce,"model_index":idle["model_index"],"build_id":idle["build_id"],
                        "reply":bytes.fromhex(result["reply_hex"]).decode("utf-8",errors="replace"),
                        "reply_hex":result["reply_hex"],"inference_verified":True,
                        "usb_link":idle["usb_link"]}
        time.sleep(0.5)
    raise TimeoutError("chat outcome unknown; inspect chat-status, do not resend")
