"""SD-fixed-entry v1: bounded candidate manifest and read-only selection reference.

Host-side only. This module does not install an EFI loader or access a device.
The candidate must already be locally approved by the existing capsule digest
and transported over the enrolled bridge. A manifest is not a signature.
"""
import hashlib
import re
import struct

MANIFEST_PATH = "LLM/NEXT.BIN"
MAGIC = b"DSDNEXT2"
HEADER = struct.Struct("<8sHHI16s20s12s")  # 64 bytes
RECORD = struct.Struct("<64sI32s12s")      # 112 bytes
EFI = "EFI/DECKAI/NEXT.EFI"
KERNEL = "LLM/KERNEL.ELF"
CATALOG = "LLM/CATALOG.BIN"
STORE = "LLM/STORE.ID"
BASE = (EFI, KERNEL, CATALOG, STORE)
MAX_ENTRIES = 12                         # 4 fixed + at most 8 command files
MAX_PAYLOAD = (3 << 20) - 131072          # same bound as 4 MiB FAT capsule
COMMAND = re.compile(r"LLM/[A-Z0-9_]{1,8}/CMDLINE\.TXT", re.ASCII)
LIMITS = {EFI: MAX_PAYLOAD, KERNEL: MAX_PAYLOAD, CATALOG: 4096, STORE: 16}


def digest(data):
    return hashlib.sha256(data).digest()


def _marker(data):
    if not isinstance(data, bytes) or len(data) != 16 or not any(data):
        raise ValueError("invalid model card identity")
    return data


def _validate_names(names):
    if not 5 <= len(names) <= MAX_ENTRIES or tuple(names[:4]) != BASE:
        raise ValueError("manifest missing required boot files")
    cmds = names[4:]
    if list(cmds) != sorted(set(cmds)) or any(not COMMAND.fullmatch(x) for x in cmds):
        raise ValueError("invalid, repeated or unsorted command paths")


def _limit(name):
    return LIMITS.get(name, 1023)


def build_manifest(files):
    """Generate after the final build_id and cmdline flags have been set."""
    if MANIFEST_PATH in files or any(p in files for p in
            ("LLM/LOCAL.ID", "LLM/EXT4.CFG", "LLM/WIFI.BIN", "LLM/CMDLINE.TXT")):
        raise ValueError("ambiguous candidate or unsupported selector")
    cmds = sorted(p for p in files if p.endswith("/CMDLINE.TXT"))
    names = [*BASE, *cmds]
    _validate_names(names)
    if any(p not in files for p in names):
        raise ValueError("candidate lacks required file")
    if any(p not in names and not p.startswith("LICENSES/") for p in files):
        raise ValueError("unexpected candidate file")
    marker = _marker(files[STORE])
    records = []
    for p in names:
        data = files[p]
        if not isinstance(data, bytes) or not 0 < len(data) <= _limit(p):
            raise ValueError("invalid candidate file length: " + p)
        records.append(RECORD.pack(p.encode("ascii"), len(data), digest(data), b"\0"*12))
    if sum(len(files[p]) for p in names) > MAX_PAYLOAD:
        raise ValueError("candidate exceeds bounded payload")
    pair = digest(digest(files[EFI]) + digest(files[KERNEL]))[:20]
    return HEADER.pack(MAGIC, 2, len(names), HEADER.size + len(records)*RECORD.size,
                       marker, pair, b"\0"*12) + b"".join(records)


def parse_manifest(raw):
    if not isinstance(raw, bytes) or not HEADER.size <= len(raw) <= HEADER.size + MAX_ENTRIES*RECORD.size:
        raise ValueError("manifest length invalid")
    magic, version, count, size, marker, pair, reserved = HEADER.unpack_from(raw)
    if (magic != MAGIC or version != 2 or size != len(raw)
            or size != HEADER.size + count*RECORD.size or reserved != b"\0"*12):
        raise ValueError("manifest header invalid")
    _marker(marker)
    rows = []
    for i in range(count):
        path, length, sha, padding = RECORD.unpack_from(raw, HEADER.size + i*RECORD.size)
        name = path.split(b"\0", 1)[0].decode("ascii")
        if path != name.encode("ascii").ljust(64, b"\0") or padding != b"\0"*12:
            raise ValueError("noncanonical manifest record")
        rows.append((name, length, sha))
    _validate_names([r[0] for r in rows])
    for name, length, _ in rows:
        if not 0 < length <= _limit(name):
            raise ValueError("manifest file length invalid")
    if sum(row[1] for row in rows) > MAX_PAYLOAD:
        raise ValueError("manifest payload too large")
    return marker, pair, rows


def verify_manifest(raw, local_id, read_file, catalog_ids):
    """Verify exact candidate bytes and bind all catalogue command files.

    read_file(path, limit) must return bytes, bounded by limit, or raise.
    catalog_ids(catalog_bytes) must validate the actual catalogue and return
    its model IDs. An invalid read is never equivalent to a valid candidate.
    Return a verified in-memory snapshot; consumers must not re-read a mutable
    candidate after validation. The loader implementation is a separate gate.
    """
    marker, pair, rows = parse_manifest(raw)
    if marker != _marker(local_id):
        raise ValueError("candidate belongs to a different model card")
    payload = {}
    for name, length, sha in rows:
        data = read_file(name, length + 1)
        if not isinstance(data, bytes) or len(data) != length or digest(data) != sha:
            raise ValueError("candidate file hash/length mismatch: " + name)
        payload[name] = data
    if payload[STORE] != marker:
        raise ValueError("STORE.ID does not match manifest")
    actual_pair = digest(digest(payload[EFI]) + digest(payload[KERNEL]))[:20]
    if actual_pair != pair:
        raise ValueError("loader/kernel build ID mismatch")
    expected = sorted("LLM/" + x + "/CMDLINE.TXT" for x in catalog_ids(payload[CATALOG]))
    if expected != [r[0] for r in rows[4:]]:
        raise ValueError("manifest must bind every catalogue command")
    return {"build_id": pair.hex(), "files": payload}


def choose(local_id, candidates, catalog_ids):
    """Executable reference for pre-handoff decision only; no launch/reboot.

    candidates are (manifest_bytes, read_file) pairs from independently
    identified eligible volumes. Ambiguity is a fallback, not a first-match.
    This deliberately does not claim to recover a hung kernel.
    """
    _marker(local_id)
    candidates = list(candidates)
    if not candidates:
        return {"decision": "LOCAL_GOOD", "reason": "NO_CANDIDATE"}
    if len(candidates) != 1:
        return {"decision": "LOCAL_GOOD", "reason": "AMBIGUOUS"}
    try:
        verified = verify_manifest(candidates[0][0], local_id, candidates[0][1], catalog_ids)
    except (ValueError, OSError, KeyError, TypeError, struct.error):
        return {"decision": "LOCAL_GOOD", "reason": "INVALID_CANDIDATE"}
    return {"decision": "CANDIDATE", "reason": "VERIFIED", **verified}
