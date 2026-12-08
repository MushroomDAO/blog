#!/usr/bin/env python3
"""Build a model-free runtime overlay ZIP; never write or flash a boot volume.

The two binaries are snapshotted, checked with check_runtime.check, and hashed
from the same bytes placed in the archive. Publishing uses an exclusive hard
link from a completed temporary ZIP, so an existing package is never replaced.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import tempfile
import zipfile

from check_runtime import check

ROOT = Path(__file__).resolve().parents[1]

RUNTIME_FILES = ("EFI/BOOT/BOOTX64.EFI", "LLM/KERNEL.ELF")
MAX_RUNTIME_BYTES = 16 << 20


def regular_bytes(value, maximum=MAX_RUNTIME_BYTES):
    """Bounded reads from regular files only, with no final-symlink following."""
    path = Path(value).absolute()
    resolved = path.resolve(strict=True)
    if resolved == Path("/dev") or Path("/dev") in resolved.parents:
        raise ValueError(f"device paths are not inputs: {path}")
    if path.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"input must be a regular file, not a symlink: {path}")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as source:
        before = os.fstat(source.fileno())
        if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= maximum:
            raise ValueError(f"input must contain 1..{maximum} bytes: {path}")
        data = source.read(maximum + 1)
        after = os.fstat(source.fileno())
        if (len(data) != before.st_size or len(data) > maximum or
                (before.st_size, before.st_mtime_ns, before.st_ctime_ns) !=
                (after.st_size, after.st_mtime_ns, after.st_ctime_ns)):
            raise ValueError(f"input changed while reading: {path}")
    return data


def checked_output_path(value):
    path = Path(value).absolute()
    if path.suffix.lower() != ".zip":
        raise ValueError("output must be a new .zip regular file")
    if path == Path("/dev") or Path("/dev") in path.parents:
        raise ValueError("output cannot be under /dev")
    # Reject existing files, broken symlinks, devices and symlinked parents.
    # This is a package builder, never an updater for a mounted device path.
    if os.path.lexists(path):
        raise ValueError(f"refusing to overwrite existing output: {path}")
    for component in path.parents:
        if component.is_symlink():
            raise ValueError(f"output parent cannot be a symlink: {component}")
    parent = path.parent.resolve(strict=True)
    if not parent.is_dir() or parent == Path("/dev") or Path("/dev") in parent.parents:
        raise ValueError("output parent must be an existing regular directory outside /dev")
    return parent / path.name


def update_readme(commit, profile, working_tree=False):
    return (f"Compatible target runtime overlay; source commit declaration: {commit}\n"
            f"Profile: {profile}; working tree: {working_tree}\n"
            "This is an EFI loader and ELF runtime, not a complete boot disk.\n"
            "Verify matching target, provenance, tests and boot ABI before deployment.\n"
            "Do not overwrite a recovery card or internal system disk.\n").encode("utf-8")

def package_runtime(loader, kernel, source_commit, out, profile="avx2", *, working_tree=False):
    if not re.fullmatch(r"[0-9a-fA-F]{40}", source_commit):
        raise ValueError("--source-commit must be the exact 40-hex-digit source commit")
    if profile not in ("avx2", "sse2"):
        raise ValueError("--profile must be avx2 or sse2")
    commit = source_commit.lower()
    target = checked_output_path(out)
    loader_data, kernel_data = regular_bytes(loader), regular_bytes(kernel)

    # Check snapshots, not mutable original paths, so verified bytes, hashes
    # and archived bytes cannot diverge if another build updates the inputs.
    with tempfile.TemporaryDirectory(prefix="deckai-runtime-check-") as temporary:
        folder = Path(temporary)
        loader_copy, kernel_copy = folder / "BOOTX64.EFI", folder / "KERNEL.ELF"
        loader_copy.write_bytes(loader_data)
        kernel_copy.write_bytes(kernel_data)
        check(kernel_copy, loader_copy)

    members = {
        RUNTIME_FILES[0]: loader_data,
        RUNTIME_FILES[1]: kernel_data,
        "LICENSE": regular_bytes(ROOT / "LICENSE", 1 << 20),
        "licenses/llm-asm-LICENSE.txt": regular_bytes(ROOT / "vendor/llm-asm/LICENSE", 1 << 20),
        "THIRD_PARTY.md": regular_bytes(ROOT / "THIRD_PARTY.md", 1 << 20),
        "README_UPDATE_zh-CN.txt": update_readme(commit, profile, working_tree),
    }
    manifest = {
        "schema_version": 1,
        "package_kind": "deckai_runtime_overlay",
        "source_commit": commit,
        "profile": profile,
        "provenance_note": "Source commit and profile are caller declarations; static headers do not verify them.",
        "static_binary_validation": "passed",
        "model_weights_included": False,
        "replaces": list(RUNTIME_FILES),
        "files": {name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                  for name, data in members.items()},
    }
    if working_tree:
        manifest["source_state"] = "local_working_tree"
        manifest["provenance_note"] = "Source commit denotes the working-tree base, not the exact source of these binaries."
    members["RELEASE.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    descriptor, temporary = tempfile.mkstemp(prefix=".deckai-runtime-", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(descriptor, "w+b") as stream:
            with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
                for name, data in members.items():
                    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    info.compress_type = zipfile.ZIP_DEFLATED
                    archive.writestr(info, data, compresslevel=9)
            stream.flush()
            os.fsync(stream.fileno())
            os.fchmod(stream.fileno(), 0o644)
        # Same-directory publication is atomic and fails if any destination
        # entry appears, including a symlink. Never replace an existing ZIP.
        os.link(temporary, target, follow_symlinks=False)
    finally:
        Path(temporary).unlink(missing_ok=True)
    print(f"Created {target} ({target.stat().st_size} bytes); no model weights included")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--loader", type=Path, required=True)
    parser.add_argument("--kernel", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--profile", choices=("avx2", "sse2"), default="avx2")
    parser.add_argument("--working-tree", action="store_true",
                        help="Record the source commit as the base of a local pre-commit build")
    args = parser.parse_args()
    try:
        package_runtime(args.loader, args.kernel, args.source_commit, args.out, args.profile,
                        working_tree=args.working_tree)
    except (ValueError, OSError, struct.error, subprocess.CalledProcessError) as error:
        parser.exit(1, f"runtime packaging failed: {error}\n")


if __name__ == "__main__":
    main()
