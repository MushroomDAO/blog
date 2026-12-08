#!/usr/bin/env python3
"""View or edit the default model in an already mounted DeckAI USB volume.

Example:
  python3 tools/select_model.py /Volumes/DECKAI/LLM/CATALOG.BIN
  python3 tools/select_model.py /Volumes/DECKAI/LLM/CATALOG.BIN --index 2 --timeout 5

This host utility edits one validated ordinary file. It never opens a block
device, flashes an image, changes partitions, or writes firmware boot settings.
The selected default takes effect the next time the existing USB image boots.
"""
import argparse
import importlib.util
import os
from pathlib import Path
import stat
import struct
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "vendor/llm-asm/scripts/mkuefi_img.py"
_spec = importlib.util.spec_from_file_location("deckai_catalog_format", BUILDER)
_format = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_format)
MAX_CATALOG_BYTES = _format.CATALOG_HEADER_SIZE + _format.MAX_MODELS * _format.CATALOG_ENTRY_SIZE


def checked_catalog_path(path):
    target = Path(path).absolute()
    if target.name != "CATALOG.BIN":
        raise ValueError("path must name the existing CATALOG.BIN file on the mounted volume")
    resolved = target.resolve()
    if resolved == Path("/dev") or Path("/dev") in resolved.parents:
        raise ValueError("refusing a path under /dev; supply a mounted volume file")
    info = target.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("CATALOG.BIN must be a regular file, not a symlink or device")
    return target


def read_catalog(path):
    """Read a bounded ordinary file and validate the same ABI as the image builder."""
    target = checked_catalog_path(path)
    fd = os.open(target, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("CATALOG.BIN changed into a non-regular file")
        if info.st_size > MAX_CATALOG_BYTES:
            raise ValueError("CATALOG.BIN exceeds the eight-model size limit")
        data = stream.read(MAX_CATALOG_BYTES + 1)
    if len(data) != info.st_size:
        raise ValueError("CATALOG.BIN changed while being read")
    parsed = _format.parse_catalog(data)
    return target, data, parsed, info


def select_model(path, index=None, timeout=None):
    """Index is 1-based. Return (parsed catalogue, changed); no flags means read only."""
    target, original, parsed, before = read_catalog(path)
    if index is not None and (type(index) is not int or not 1 <= index <= len(parsed["models"])):
        raise ValueError(f"index must be between 1 and {len(parsed['models'])}")
    if timeout is not None and (type(timeout) is not int or not 1 <= timeout <= 30):
        raise ValueError("timeout must be between 1 and 30 seconds")
    if index is None and timeout is None:
        return parsed, False

    updated = bytearray(original)
    if index is not None:
        struct.pack_into("<I", updated, 16, index - 1)
    if timeout is not None:
        struct.pack_into("<I", updated, 20, timeout)
    updated = bytes(updated)
    parsed_after = _format.parse_catalog(updated)
    if updated == original:
        return parsed_after, False

    fd, temporary = tempfile.mkstemp(prefix=".CATALOG.BIN.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        # Avoid overwriting an edit made while we prepared the replacement.
        _, current, _, now = read_catalog(target)
        if current != original or (now.st_dev, now.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError("CATALOG.BIN changed; no update was written, rerun after reviewing it")
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return parsed_after, True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("catalog", help="existing mounted-volume LLM/CATALOG.BIN path")
    parser.add_argument("--index", type=int, help="1-based model number to boot by default")
    parser.add_argument("--timeout", type=int, help="menu timeout in seconds (1..30)")
    args = parser.parse_args(argv)
    try:
        parsed, changed = select_model(args.catalog, args.index, args.timeout)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")
    for number, model in enumerate(parsed["models"], 1):
        marker = " [default]" if number == parsed["default"] + 1 else ""
        print(f"{number}. {model['label']} ({model['id']}){marker}")
    print(f"Menu timeout: {parsed['timeout_seconds']} seconds")
    if changed:
        print("Saved. Eject the volume normally; this default applies on the next USB boot.")
    elif args.index is not None or args.timeout is not None:
        print("The catalogue already has these settings; no file was changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
