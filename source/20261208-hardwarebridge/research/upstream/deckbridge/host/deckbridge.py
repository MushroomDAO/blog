#!/usr/bin/env python3
"""Provision a CoreS3 over USB and control it with a pinned TLS certificate."""

import argparse
import getpass
import hashlib
import hmac
import http.client
import ipaddress
import json
from pathlib import Path
import re
import ssl
import time
import uuid

if __package__:
    from .device_lease import device_lease
else:
    from device_lease import device_lease


MAX_JPEG = 512 * 1024
KEYS = [*(f"KEY_{n}" for n in range(1, 9)), "UP", "DOWN", "LEFT", "RIGHT", "ENTER", "ESC"]


def serial_command(port, command):
    import serial

    with serial.Serial(port, 115200, timeout=0.25, write_timeout=2) as board:
        time.sleep(0.2)
        board.reset_input_buffer()
        board.write(command + b"\n")
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            reply = board.readline(256).decode("ascii", errors="replace").strip()
            if reply.startswith("deckbridge/") or reply in ("wifi saved", "wifi rejected", "command rejected"):
                return reply
    raise OSError("No DeckBridge response on the USB serial port")


class Bridge:
    def __init__(self, address, pairing_dir):
        self.address = str(ipaddress.IPv4Address(address))
        self.token = (pairing_dir / "token.txt").read_text().strip()
        if not re.fullmatch(r"[0-9a-f]{64}", self.token):
            raise ValueError("Invalid local pairing token")
        cert = ssl.PEM_cert_to_DER_cert((pairing_dir / "cert.pem").read_text())
        self.fingerprint = hashlib.sha256(cert).digest()

    def request(self, method, path, body=None, limit=4096):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.maximum_version = ssl.TLSVersion.TLSv1_2
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE  # Authenticate the pinned leaf before sending any request.
        connection = http.client.HTTPSConnection(self.address, timeout=5, context=context)
        try:
            connection.connect()
            actual = hashlib.sha256(connection.sock.getpeercert(binary_form=True)).digest()
            if not hmac.compare_digest(actual, self.fingerprint):
                raise ssl.SSLError("CoreS3 certificate fingerprint did not match")
            headers = {"Authorization": f"Bearer {self.token}", "Connection": "close"}
            if body is not None:
                headers["Content-Type"] = "text/plain"
            connection.request(method, path, body, headers)
            response = connection.getresponse()
            payload = response.read(limit + 1)
            if len(payload) > limit:
                raise ValueError("CoreS3 response exceeded its size limit")
            if response.status != 200:
                raise OSError(f"CoreS3 returned HTTP {response.status}: {payload.decode(errors='replace')}")
            return payload, response.headers
        finally:
            connection.close()

    def status(self):
        return json.loads(self.request("GET", "/v1/status")[0])

    def snapshot(self, path):
        payload, headers = self.request("GET", "/v1/snapshot", limit=MAX_JPEG)
        sequence = headers.get("X-Frame-Sequence", "")
        if (headers.get_content_type() != "image/jpeg" or not sequence.isdecimal()
                or not payload.startswith(b"\xff\xd8") or not payload.endswith(b"\xff\xd9")):
            raise ValueError("Invalid snapshot response")
        with path.open("xb") as output:
            output.write(payload)
        return {"path": str(path), "sequence": int(sequence), "sha256": hashlib.sha256(payload).hexdigest()}

    def tap(self, key, boot, epoch):
        if key not in KEYS or not re.fullmatch(r"[0-9a-f]{16}", boot) or not re.fullmatch(r"[0-9a-f]{8}", epoch):
            raise ValueError("Invalid key, boot ID or arm epoch")
        body = f"{uuid.uuid4().hex} {boot} {epoch} {key}".encode("ascii")
        with device_lease(self.fingerprint.hex()):
            return json.loads(self.request("POST", "/v1/hid/tap", body)[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--address")
    parser.add_argument("--pairing-dir", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    actions.add_parser("disarm")
    actions.add_parser("usb-status").add_argument("port")
    provision = actions.add_parser("provision")
    provision.add_argument("port")
    provision.add_argument("ssid")
    actions.add_parser("snapshot").add_argument("out", type=Path)
    tap = actions.add_parser("tap")
    tap.add_argument("key", choices=KEYS)
    tap.add_argument("--boot", required=True)
    tap.add_argument("--epoch", required=True)
    args = parser.parse_args()

    if args.action == "usb-status":
        print(serial_command(args.port, b"status"))
        return
    if args.action == "provision":
        ssid = args.ssid.encode("utf-8")
        password = getpass.getpass("CoreS3 Wi-Fi password: ").encode("utf-8")
        if not 1 <= len(ssid) <= 32 or not 8 <= len(password) <= 64:
            parser.error("Invalid Wi-Fi SSID or password length")
        command = f"wifi {ssid.hex()} {password.hex()}".encode("ascii")
        if serial_command(args.port, command) != "wifi saved":
            raise OSError("CoreS3 rejected Wi-Fi settings. Tap SETUP on the board and retry.")
        print("CoreS3 saved Wi-Fi settings")
        return

    if not args.address or not args.pairing_dir:
        parser.error("Network actions require --address and --pairing-dir")
    bridge = Bridge(args.address, args.pairing_dir)
    if args.action == "status":
        result = bridge.status()
    elif args.action == "snapshot":
        result = bridge.snapshot(args.out)
    elif args.action == "tap":
        result = bridge.tap(args.key, args.boot, args.epoch)
    else:
        result = json.loads(bridge.request("POST", "/v1/hid/disarm", b"")[0])
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, http.client.HTTPException) as error:
        raise SystemExit(str(error)) from error
