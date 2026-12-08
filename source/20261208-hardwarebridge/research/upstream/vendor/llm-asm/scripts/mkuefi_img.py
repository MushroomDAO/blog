# Catalogue ABI subset of the llm.asm-derived image builder.
# MIT; see ../LICENSE and root THIRD_PARTY.md.
import re
import struct

CATALOG_MAGIC = b"DAICAT01"
CATALOG_HEADER_SIZE = 32
CATALOG_ENTRY_SIZE = 96
MAX_MODELS = 8

def _integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")
    return value

def _ascii(value, name, limit, empty=False):
    if not isinstance(value, str) or (not value and not empty):
        raise ValueError(f"{name} must be a {'possibly empty ' if empty else 'non-empty '}string")
    if len(value) > limit or any(ord(c) < 32 or ord(c) > 126 for c in value):
        raise ValueError(f"{name} must contain at most {limit} printable ASCII characters")
    return value

def encode_catalog(models, default_index, timeout_seconds):
    _integer(len(models), "model count", 1, MAX_MODELS)
    _integer(default_index, "default", 0, len(models) - 1)
    _integer(timeout_seconds, "timeout_seconds", 1, 30)
    result = bytearray(struct.pack("<8s6I", CATALOG_MAGIC, 1, len(models), default_index,
                                   timeout_seconds, CATALOG_ENTRY_SIZE, 0))
    seen = set()
    for model in models:
        identifier = model["id"]
        if not isinstance(identifier, str) or not re.fullmatch(r"[A-Z0-9_]{1,8}", identifier):
            raise ValueError("invalid catalog model id")
        label = _ascii(model["label"], "catalog label", 63)
        if identifier in seen:
            raise ValueError("catalog ids must be unique")
        seen.add(identifier)
        result.extend(struct.pack("<16s64s16s", identifier.encode(), label.encode(), bytes(16)))
    return bytes(result)

def parse_catalog(data):
    """Strict shared ABI parser, also usable by host-side default selection tools."""
    if len(data) < CATALOG_HEADER_SIZE:
        raise ValueError("catalog header is truncated")
    magic, version, count, default, timeout, entry_size, reserved = struct.unpack_from("<8s6I", data)
    if magic != CATALOG_MAGIC or version != 1 or entry_size != CATALOG_ENTRY_SIZE or reserved:
        raise ValueError("invalid catalog header")
    _integer(count, "model count", 1, MAX_MODELS)
    _integer(default, "default", 0, count - 1)
    _integer(timeout, "timeout_seconds", 1, 30)
    if len(data) != CATALOG_HEADER_SIZE + count * CATALOG_ENTRY_SIZE:
        raise ValueError("catalog length does not match count")
    models = []
    for i in range(count):
        identifier, label, tail = struct.unpack_from("<16s64s16s", data, CATALOG_HEADER_SIZE + i * CATALOG_ENTRY_SIZE)
        def field(raw):
            if b"\0" not in raw:
                raise ValueError("catalog string lacks NUL terminator")
            content, padding = raw.split(b"\0", 1)
            if any(padding):
                raise ValueError("catalog string has nonzero padding")
            try:
                return content.decode("ascii")
            except UnicodeDecodeError as exc:
                raise ValueError("catalog string is not ASCII") from exc
        if any(tail):
            raise ValueError("catalog record has nonzero reserved bytes")
        models.append({"id": field(identifier), "label": field(label)})
    if encode_catalog(models, default, timeout) != data:
        raise ValueError("catalog is not canonical")
    return {"schema_version": 1, "default": default, "timeout_seconds": timeout, "models": models}

