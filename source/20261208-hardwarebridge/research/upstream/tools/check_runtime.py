#!/usr/bin/env python3
"""Verify static x86-64 kernel and native PE32+ EFI application headers."""
import argparse
from pathlib import Path
import struct
import subprocess


def check(kernel, loader):
    raw = Path(kernel).read_bytes()
    if raw[:6] != b"\x7fELF\x02\x01":
        raise ValueError("kernel must be little-endian ELF64")
    if struct.unpack_from("<H", raw, 18)[0] != 62:
        raise ValueError("kernel must target AMD64")
    program = subprocess.check_output(["readelf", "-lW", str(kernel)], text=True)
    if "INTERP" in program or "DYNAMIC" in program:
        raise ValueError("kernel has a host interpreter or dynamic runtime")
    efi = Path(loader).read_bytes()
    if efi[:2] != b"MZ":
        raise ValueError("EFI loader is missing its DOS/PE header")
    pe = struct.unpack_from("<I", efi, 0x3c)[0]
    if efi[pe:pe+4] != b"PE\0\0" or struct.unpack_from("<H", efi, pe+4)[0] != 0x8664:
        raise ValueError("EFI loader is not AMD64 PE")
    optional = pe + 24
    if struct.unpack_from("<H", efi, optional)[0] != 0x20b:
        raise ValueError("EFI loader must be PE32+")
    if struct.unpack_from("<H", efi, optional+68)[0] != 10:
        raise ValueError("PE subsystem must be EFI Application")
    print(f"PASS: static AMD64 kernel ({len(raw)} bytes), PE32+ EFI loader ({len(efi)} bytes)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernel", required=True)
    ap.add_argument("--loader", required=True)
    a = ap.parse_args()
    try:
        check(a.kernel, a.loader)
    except (ValueError, OSError, struct.error, subprocess.CalledProcessError) as e:
        ap.exit(1, f"runtime check failed: {e}\n")
