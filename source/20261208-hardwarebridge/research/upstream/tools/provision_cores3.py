#!/usr/bin/env python3
"""Generate a private per-device CoreS3 build. Does not flash or read Wi-Fi."""
import argparse
import os
from pathlib import Path
import secrets
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "deckbridge/firmware/DeckBridge"


def prepare(out, ram_boot=False, skip_camera=False):
    out = Path(out).absolute()
    if out.exists() or out.is_symlink() or not out.parent.is_dir():
        raise ValueError("choose a new directory with an existing parent")
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("private credentials must live outside the checkout")
    if not shutil.which("openssl"):
        raise ValueError("OpenSSL required")
    old = os.umask(0o077)
    try:
        out.mkdir(mode=0o700)
        sketch = out / "DeckBridge"
        sketch.mkdir(mode=0o700)
        for path in sorted(SOURCE.iterdir()):
            if path.is_symlink() or not path.is_file() or path.suffix not in (".cpp", ".h", ".ino") or path.name == "local_config.h":
                continue
            shutil.copyfile(path, sketch / path.name)
        if not (sketch / "DeckBridge.ino").is_file():
            raise ValueError("CoreS3 source missing")
        pairing = out / "pairing"
        pairing.mkdir(mode=0o700)
        key = out / "device-key.pem"
        cert = pairing / "cert.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ec",
                        "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
                        "-subj", "/CN=HardwareBridge-Local", "-days", "365",
                        "-keyout", str(key), "-out", str(cert)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        token = secrets.token_hex(32)
        (pairing / "token.txt").write_text(token + "\n", encoding="ascii")
        text = ("#pragma once\n"
                + '#define DECKBRIDGE_TOKEN "' + token + '"\n'
                + "#define HWBRIDGE_RAM_BOOT " + str(int(ram_boot)) + "\n"
                + "#define HWBRIDGE_DEV_SKIP_CAMERA " + str(int(skip_camera)) + "\n"
                + "#define HWBRIDGE_AUTO_BOOT_WAIT_FOR_HOST 0\n"
                + '#define HWBRIDGE_AUTO_BOOT_SHA256 ""\n'
                + "#define HWBRIDGE_BLE 0\n#define HWBRIDGE_PORTC_RX 0\n"
                + 'static const char deckbridgeCertificate[] = R"HWBPEM('
                + cert.read_text(encoding="ascii") + ')HWBPEM";\n'
                + 'static const char deckbridgePrivateKey[] = R"HWBPEM('
                + key.read_text(encoding="ascii") + ')HWBPEM";\n')
        (sketch / "local_config.h").write_text(text, encoding="ascii")
        return sketch, pairing
    finally:
        os.umask(old)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--ram-boot", action="store_true")
    parser.add_argument("--skip-camera", action="store_true")
    args = parser.parse_args()
    prepare(args.out, args.ram_boot, args.skip_camera)
    print("Private sketch and pairing directory created. Do not share credentials or compiled binary.")
    print("No Wi-Fi credentials requested. No board flashed.")


if __name__ == "__main__":
    main()
