#!/usr/bin/env python3
"""Link copied model folders on a mounted SteamOS ext4 filesystem to a DeckAI USB.

Example (run from SteamOS Desktop Mode, with both filesystems mounted):
  python3 tools/link_ext4_store.py /run/media/deck/DECKAI /home/deck/DeckAI/LLM

This utility verifies every model before exclusively creating two identity files.
It never partitions, formats, mounts, copies models, or opens a raw block device.
The bare-metal reader uses the ext4 filesystem UUID and an independent STORE.ID;
Linux mount paths are translated to paths relative to the ext4 filesystem root.
"""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import stat
import struct
import subprocess
import sys
import uuid

from link_model_store import regular, verify_model, write_new_marker
from select_model import read_catalog

CONFIG_MAGIC = b"DEXT4V01"
CONFIG_BYTES = 256
MAX_PATH_BYTES = 191


def ordinary_directory(path):
    """Resolve a caller-selected directory without following any symlink component."""
    candidate = Path(path).expanduser()
    if ".." in candidate.parts:
        raise ValueError("directory paths must not contain '..'")
    candidate = candidate.absolute()
    cursor = Path(candidate.anchor)
    for component in candidate.parts[1:]:
        cursor = cursor / component
        if not stat.S_ISDIR(cursor.lstat().st_mode):
            raise ValueError(f"not an ordinary directory (symlinks are refused): {cursor}")
    return candidate


def check_boot_volume(path):
    root = ordinary_directory(path)
    if root == Path("/") or Path("/dev") in (root, *root.parents) or not os.path.ismount(root):
        raise ValueError("boot_volume must be the mounted DeckAI USB root, not / or a raw device")
    ordinary_directory(root / "EFI/BOOT")
    ordinary_directory(root / "LLM")
    regular(root / "EFI/BOOT/BOOTX64.EFI")
    regular(root / "LLM/KERNEL.ELF")
    return root


def ensure_different_filesystems(boot, model_directory):
    if boot.stat().st_dev == model_directory.stat().st_dev:
        raise ValueError("the USB boot volume and ext4 model folder must be on different filesystems")


def checked_source(source):
    """Inspect device metadata only; do not read the block device."""
    if not isinstance(source, str) or not source.startswith("/dev/") or "[" in source:
        raise ValueError("findmnt must identify a plain block-device source")
    path = Path(source)
    if "/dev/mapper" in source or path.name.startswith("dm-"):
        raise ValueError("encrypted/device-mapper filesystems are unsupported by the bare-metal reader")
    resolved = path.resolve(strict=True)
    if resolved.name.startswith("dm-") or Path("/dev") not in resolved.parents:
        raise ValueError("encrypted/device-mapper filesystems are unsupported by the bare-metal reader")
    if not stat.S_ISBLK(resolved.stat().st_mode):
        raise ValueError("findmnt source is not a block device")
    return resolved


def path_bytes(path):
    if not isinstance(path, str):
        raise ValueError("filesystem-relative model path must be text")
    try:
        data = path.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("use an ASCII model folder path, for example /home/deck/DeckAI/LLM") from exc
    if (not 2 <= len(data) <= MAX_PATH_BYTES or not data.startswith(b"/")
            or data.endswith(b"/") or b"\\" in data or any(x < 32 or x > 126 for x in data)
            or len(path[1:].split("/")) > 32
            or any(part in ("", ".", "..") for part in path[1:].split("/"))):
        raise ValueError("model path must be absolute, printable ASCII, 2..191 bytes, at most 32 components, with no backslash, '.' or '..'")
    return data


def discover_ext4_mount(model_directory):
    command = ["findmnt", "--json", "--first-only", "--target", str(model_directory),
               "--output", "TARGET,SOURCE,FSTYPE,UUID,FSROOT"]
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=10)
    except FileNotFoundError as exc:
        raise ValueError("findmnt is required; run this utility from SteamOS/Linux with util-linux installed") from exc
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise ValueError("findmnt could not identify the mounted model filesystem") from exc
    try:
        mounts = json.loads(result.stdout)["filesystems"]
        if not isinstance(mounts, list) or len(mounts) != 1:
            raise ValueError("expected exactly one mount")
        mount = mounts[0]
        if mount["fstype"] != "ext4" or mount["fsroot"] != "/":
            raise ValueError("use the original ext4 mount, not NTFS, Btrfs, or a bind/subdirectory mount")
        root = ordinary_directory(mount["target"])
        source = checked_source(mount["source"])
        identity = uuid.UUID(mount["uuid"])
        if identity.int == 0:
            raise ValueError("ext4 filesystem has no nonzero UUID")
        relative = "/" + str(model_directory.relative_to(root))
        path_bytes(relative)
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise ValueError(f"unsupported model filesystem: {exc}") from exc
    return {"mountpoint": root, "source": source, "uuid": identity, "path": relative}


def build_config(filesystem_uuid, marker, model_path):
    identity = uuid.UUID(str(filesystem_uuid))
    encoded = path_bytes(model_path)
    if identity.int == 0 or not isinstance(marker, bytes) or len(marker) != 16 or not any(marker):
        raise ValueError("filesystem UUID and 16-byte model-store marker must be nonzero")
    data = bytearray(CONFIG_BYTES)
    data[:8] = CONFIG_MAGIC
    data[8:24] = identity.bytes  # ext4 superblock stores these raw bytes, not bytes_le.
    data[24:40] = marker
    struct.pack_into("<H", data, 40, len(encoded))
    data[64:64 + len(encoded)] = encoded
    return bytes(data)


def absent(path):
    if os.path.lexists(path):
        raise ValueError(f"existing {path}; review and remove it deliberately before relinking")


def link_store(boot_volume, model_directory, report=print):
    boot = check_boot_volume(boot_volume)
    target = ordinary_directory(model_directory)
    ensure_different_filesystems(boot, target)
    mount = discover_ext4_mount(target)
    boot_llm = boot / "LLM"
    config_path = boot_llm / "EXT4.CFG"
    marker_path = target / "STORE.ID"
    for path in (boot_llm / "STORE.ID", config_path, marker_path):
        absent(path)
    _, _, catalog, _ = read_catalog(boot_llm / "CATALOG.BIN")
    identity_paths = (boot, boot_llm, target)
    identities = [(p.stat().st_dev, p.stat().st_ino) for p in identity_paths]
    total = 0
    for model in catalog["models"]:
        # FAT lookup is case-insensitive, but the ext4 reader is deliberately exact.
        folder = ordinary_directory(target / model["id"])
        for child in folder.iterdir():
            if re.fullmatch(r"MODEL\.[0-9]{3}", child.name, re.I) and child.name != child.name.upper():
                raise ValueError(f"ext4 requires uppercase MODEL.NNN filenames: {child}")
        count = verify_model(boot_llm, target, model)
        total += count
        report(f"{model['id']}: verified {count:,} bytes")
    for path, original in zip(identity_paths, identities):
        current = ordinary_directory(path).stat()
        if (current.st_dev, current.st_ino) != original:
            raise ValueError("a selected volume changed during verification; no link was written")
    for path in (boot_llm / "STORE.ID", config_path, marker_path):
        absent(path)
    marker = secrets.token_bytes(16)
    while not any(marker):
        marker = secrets.token_bytes(16)
    config = build_config(mount["uuid"], marker, mount["path"])
    # Destination first: a partial failure cannot redirect boot to an unmarked store.
    # Exclusive writes also refuse a concurrent creator or a dangling symlink.
    write_new_marker(marker_path, marker)
    try:
        write_new_marker(config_path, config)
    except OSError as exc:
        raise OSError(f"USB config write failed; inspect {config_path} and {marker_path}, "
                      "then remove these new identity files deliberately before retrying") from exc
    report(f"Linked {len(catalog['models'])} models ({total:,} bytes) from {mount['path']}.")
    report("Eject the USB and shut SteamOS down normally before booting DeckAI. "
           "Remove USB LLM/EXT4.CFG deliberately to return to USB models.")
    return config


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("boot_volume", type=Path, help="mounted DeckAI USB filesystem root")
    parser.add_argument("model_directory", type=Path, help="already copied LLM directory on mounted ext4")
    args = parser.parse_args(argv)
    try:
        link_store(args.boot_volume, args.model_directory)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"Link stopped: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
