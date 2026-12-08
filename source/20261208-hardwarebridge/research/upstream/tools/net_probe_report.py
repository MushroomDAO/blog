#!/usr/bin/env python3
"""Decode DeckAI post-EBS PCI network observation; not network connectivity."""
import argparse
import json
import re
from pathlib import Path

MARKER = b"DECKAI: native UEFI kernel; boot services exited"
LINE = re.compile(rb"(?m)^DLOG net-pci:([0-9a-f]+)\r?$")

def parse_log(raw):
    matches = list(LINE.finditer(raw))
    marker = raw.find(MARKER)
    if marker < 0 or len(matches) != 1 or matches[0].start() < marker:
        raise ValueError("exactly one native post-handoff PCI report required")
    return parse_frame(matches[0].group(0))

def parse_frame(frame):
    """Validate the PCI frame itself, without claiming a serial log source."""
    match = LINE.fullmatch(frame)
    if match is None:
        raise ValueError("invalid native PCI frame")
    body = match.group(1)
    if not 32 <= len(body) <= 148*8 or len(body) % 8:
        raise ValueError("invalid report length")
    words = [int(body[i:i+8],16) for i in range(0,len(body),8)]
    version, observed, stored, inconsistent = words[:4]
    if (version != 1 or stored > 8 or observed > 65536
            or observed < stored + inconsistent or len(words) != 4+18*stored):
        raise ValueError("invalid report counters")
    devices = []
    seen = set()
    for pos in range(4,len(words),18):
        bdf, profile, *h = words[pos:pos+18]
        vendor, device = h[0]&65535, h[0]>>16
        cls = h[2]>>8
        expected = int(vendor == 0x10ec and device in (0xc822,0xc82f) and cls == 0x028000)
        if (bdf > 65535 or bdf in seen or vendor in (0,65535)
                or cls>>16 != 2 or (h[3]>>16)&0x7f or profile != expected):
            raise ValueError("invalid PCI record")
        seen.add(bdf)
        devices.append({"bdf":f"0000:{bdf>>8:02x}:{(bdf>>3)&31:02x}.{bdf&7}",
                        "vendor":f"{vendor:04x}","device":f"{device:04x}","class":f"{cls:06x}",
                        "revision":h[2]&255,
                        "subsystem_vendor":f"{h[11]&65535:04x}",
                        "subsystem_device":f"{h[11]>>16:04x}",
                        "command":f"0x{h[1]&65535:04x}",
                        "bars_raw":[f"0x{x:08x}" for x in h[4:10]],
                        "candidate":"rtw8822ce" if profile else "unknown",
                        "driver_initialized":False})
    return {"scope":"native_segment0_type0_pci_metadata_only","observed":observed,
            "stored":stored,"inconsistent":inconsistent,
            "truncated":observed>stored+inconsistent,"devices":devices,
            "wifi_connected":False,"ip_address":None}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("serial_log",type=Path)
    a=ap.parse_args()
    print(json.dumps(parse_log(a.serial_log.read_bytes()),indent=2))

if __name__=="__main__":
    main()
