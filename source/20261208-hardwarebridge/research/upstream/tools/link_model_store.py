#!/usr/bin/env python3
"""Link an already-mounted dedicated model volume to a DeckAI boot volume.
No partitioning, raw-device access, firmware changes, or model copying.
Verify the target's concatenated MODEL chunks against boot-volume INFO.JSN
for every catalogue entry before writing the same random 16-byte STORE.ID.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys

from select_model import read_catalog

def mounted_root(path):
    root = Path(path).resolve(strict=True)
    if root == Path("/") or not os.path.ismount(root) or Path("/dev") in (root, *root.parents):
        raise ValueError("select a mounted volume root, not a raw device or system root")
    llm = root / "LLM"
    if llm.is_symlink() or not llm.is_dir():
        raise ValueError("missing regular LLM directory")
    return root

def regular(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"not a regular file: {path}")
    return path

def verify_model(boot_llm, store_llm, model):
    ident = model["id"]
    if not re.fullmatch(r"[A-Z0-9_]{1,8}", ident):
        raise ValueError("invalid model ID")
    src = boot_llm / ident
    dst = store_llm / ident
    for folder in (src, dst):
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"missing regular model folder: {folder}")
    info = regular(src / "INFO.JSN")
    if info.stat().st_size > 1048576:
        raise ValueError("oversized model metadata")
    metadata = json.loads(info.read_text(encoding="utf-8"))
    expected = metadata["sha256"]
    size = metadata["bytes"]
    if not isinstance(expected,str) or not re.fullmatch(r"[0-9a-fA-F]{64}",expected) or type(size) is not int or size <= 0:
        raise ValueError("invalid metadata")
    chunks = sorted(p for p in dst.iterdir() if re.fullmatch(r"MODEL\.[0-9]{3}",p.name,re.I))
    if not 1 <= len(chunks) <= 64:
        raise ValueError(f"{ident}: invalid chunk count")
    sha=hashlib.sha256()
    count=0
    for index,path in enumerate(chunks):
        if path.name.upper() != f"MODEL.{index:03d}":
            raise ValueError(f"{ident}: missing chunk")
        regular(path)
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024*1024), b""):
                count+=len(block)
                if count>size:
                    raise ValueError(f"{ident}: size mismatch")
                sha.update(block)
    if count!=size or sha.hexdigest()!=expected.lower():
        raise ValueError(f"{ident}: SHA-256 or size mismatch")
    return count

def write_new_marker(path, marker):
    # Exclusive creation: refuse all existing files and symlinks. If writing
    # fails, a partial marker is rejected by the loader, not silently accepted.
    with path.open("xb") as stream:
        stream.write(marker)
        stream.flush()
        os.fsync(stream.fileno())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("boot_volume", type=Path)
    ap.add_argument("store_volume", type=Path)
    args=ap.parse_args()
    try:
        boot=mounted_root(args.boot_volume)
        store=mounted_root(args.store_volume)
        if boot==store or boot.stat().st_dev==store.stat().st_dev:
            raise ValueError("boot and model-store volumes must be different")
        for item in ("Windows","Program Files","System","Applications","Users"):
            if (store/item).exists():
                raise ValueError("use a dedicated data volume, not an operating system volume")
        if (store/"EFI").exists():
            raise ValueError("use a dedicated data volume, not an EFI system partition")
        regular(boot/"EFI/BOOT/BOOTX64.EFI")
        regular(boot/"LLM/KERNEL.ELF")
        _,_,catalog,_=read_catalog(boot/"LLM/CATALOG.BIN")
        a=boot/"LLM/STORE.ID"
        b=store/"LLM/STORE.ID"
        if os.path.lexists(boot/"LLM/EXT4.CFG"):
            raise ValueError("USB EXT4.CFG already selects an ext4 store; remove it deliberately before relinking")
        if a.exists() or a.is_symlink() or b.exists() or b.is_symlink():
            raise ValueError("existing STORE.ID; remove it deliberately before relinking")
        for model in catalog["models"]:
            count=verify_model(boot/"LLM",store/"LLM",model)
            print(f"{model['id']}: verified {count:,} bytes")
        marker=secrets.token_bytes(16)
        while not any(marker):
            marker=secrets.token_bytes(16)
        write_new_marker(b,marker)
        write_new_marker(a,marker)
        print("Linked. Eject both volumes normally. Remove USB LLM/STORE.ID to revert.")
    except (OSError,ValueError,KeyError) as exc:
        print(f"Link stopped: {exc}",file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
