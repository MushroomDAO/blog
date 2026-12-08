"""Read-only, session-bound Deck evidence; missing observations are unknown."""
import hashlib
import http.client
import re
from datetime import datetime, timezone

SESSION = ("boot_id", "usb_link", "build_id", "model_index")
BRIDGE = ("boot_id", "firmware_version", "protocol", "capabilities",
          "usb_mounted", "usb_suspended", "camera_ready", "armed")
BOOT = ("boot_id", "state", "sha256", "source_commit", "build_id",
        "image_bytes", "volatile", "sparse_upload", "physical_activation_required")
METRICS = SESSION + ("request_id", "prompt_tokens", "generated_tokens",
    "prefill_ns", "decode_ns", "cores", "context_limit", "q4_f16c_enabled",
    "prefill_tokens_per_second", "decode_tokens_per_second", "scope")


def pick(data, keys):
    return {k: data[k] for k in keys if k in data}


def identity(data):
    return tuple(data.get(k) for k in SESSION)


def observe(report, name, fn, transform=lambda x: x):
    try:
        data = fn()
        if not isinstance(data, dict):
            raise ValueError("expected an object")
        report[name] = {"state": "observed", "value": transform(data)}
        return data
    except (ValueError, KeyError, OSError, http.client.HTTPException) as exc:
        # Do not propagate potentially private endpoint/error text.
        report[name] = {"state": "unknown", "error_type": type(exc).__name__}
        return None


def snapshot(client):
    before = client.status()
    boot = before.get("boot_id")
    if not isinstance(boot, str) or not re.fullmatch(r"[0-9a-f]{16}", boot):
        raise ValueError("bridge boot identity unavailable")
    result = {"schema": 1, "observed_at": datetime.now(timezone.utc).isoformat(),
              "bridge": pick(before, BRIDGE), "session_scope": "bridge_only",
              "target_identity_verified": False, "observations": {}}
    observations = result["observations"]
    observe(observations, "virtual_boot", client.boot_status, lambda x: pick(x, BOOT))
    observe(observations, "preboot", client.usb_preboot,
            lambda x: pick(x, ("boot_id", "phase", "event", "model_index")))

    def public_reply(data):
        reply = data["reply"]
        return {**pick(data, SESSION), "reply": reply,
                "reply_sha256": hashlib.sha256(reply.encode("utf-8")).hexdigest()}

    native = observe(observations, "native_reply", client.usb_reply, public_reply)
    if native is not None and (native.get("boot_id") != boot or
            not re.fullmatch(r"[0-9a-f]{40}", str(native.get("build_id", ""))) or
            type(native.get("usb_link")) is not int):
        observations["native_reply"] = {"state": "unknown",
                                       "error_type": "UnboundNativeReply"}
        native = None
    if native is not None:
        def bound(fn):
            data = fn()
            if identity(data) != identity(native):
                raise ValueError("diagnostic frame is from a different session")
            return data

        observe(observations, "metrics", lambda: bound(client.metrics),
                lambda x: pick(x, METRICS))
        # gpu_info() returns a parsed, validated report rather than raw JSON.
        observe(observations, "gpu", lambda: bound(client.gpu_info))
        after_native = client.usb_reply()
        if identity(after_native) != identity(native):
            raise ValueError("native session changed during snapshot")
        result["session_scope"] = "native_reply_bound"
        result["native_session"] = pick(native, SESSION)
    after = client.status()
    if after.get("boot_id") != boot:
        raise ValueError("bridge rebooted during snapshot")
    for name in ("virtual_boot", "preboot"):
        record = observations[name]
        if record["state"] == "observed" and record["value"].get("boot_id") != boot:
            raise ValueError("bridge session changed during snapshot")
    return result


if __name__ == "__main__":
    import json
    from .client import BridgeClient
    print(json.dumps(snapshot(BridgeClient.configured()), indent=2))
