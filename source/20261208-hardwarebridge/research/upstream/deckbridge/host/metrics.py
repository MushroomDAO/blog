"""Read actual Deck inference timing counters; never estimate a GPU speedup."""
import re

def validate(sample, native, expected_request=None):
    if not isinstance(sample,dict) or not isinstance(native,dict):
        raise ValueError("invalid telemetry object")
    for key in ("boot_id","usb_link","build_id","model_index"):
        if key not in sample or sample[key]!=native.get(key):
            raise ValueError("metrics do not belong to the current native Deck reply")
    nonce=sample.get("request_id")
    if not isinstance(nonce,str) or re.fullmatch(r"[0-9a-f]{16}",nonce) is None:
        raise ValueError("invalid metrics request ID")
    if expected_request is not None and nonce!=expected_request:
        raise ValueError("metrics not available for the requested inference")
    keys=("prompt_tokens","generated_tokens","prefill_ns","decode_ns","cores","context_limit")
    if any(type(sample.get(key)) is not int or not 0<=sample[key]<2**64 for key in keys):
        raise ValueError("invalid native performance counter")
    prompt,gen,prefill,decode,cores,ctx=(sample[key] for key in keys)
    if not (0<=prompt<=ctx and 1<=gen<=ctx and prefill>0 and decode>0 and 1<=cores<=8):
        raise ValueError("inconsistent native performance counters")
    if sample.get("q4_f16c_enabled") is not None and type(sample["q4_f16c_enabled"]) is not bool:
        raise ValueError("invalid Q4 scale conversion mode")
    return {**sample,"prefill_tokens_per_second":prompt*1e9/prefill,
            "decode_tokens_per_second":(gen-1)*1e9/decode if gen>1 else None,
            "prefill_ms":prefill/1e6,"decode_ms":decode/1e6,
            "decode_forward_passes":gen-1,
            "scope":"native_timer_ns_not_wall_clock","gpu_acceleration":False,
            "note":"Decode rate uses generated tokens minus the first token; not USB/network or full boot time."}

def read(client,expected_request=None):
    if expected_request is not None and (not isinstance(expected_request,str) or
            re.fullmatch(r"[0-9a-f]{16}",expected_request) is None):
        raise ValueError("expected request ID must be 16 lowercase hex digits")
    if client.status().get("capabilities",{}).get("deck_metrics") is not True:
        raise ValueError("CoreS3 metrics firmware unavailable")
    before=client.usb_reply()
    sample=client.json_request("GET","/v1/usb/metrics")
    result=validate(sample,before,expected_request)
    after=client.usb_reply()
    if any(after.get(k)!=before.get(k) for k in ("boot_id","usb_link","build_id","model_index")):
        raise ValueError("Deck session changed while reading metrics")
    return result
