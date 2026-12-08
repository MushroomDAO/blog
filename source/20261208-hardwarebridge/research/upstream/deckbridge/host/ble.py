"""Explicit local BLE discovery and read-only status; no writes or pairing."""
import asyncio

SERVICE = "d3db0001-60bd-4a21-9043-f18a3e710001"
STATUS = "d3db0001-60bd-4a21-9043-f18a3e710002"

async def scan(timeout=5.0):
    from bleak import BleakScanner
    devices = await BleakScanner.discover(timeout=timeout, return_adv=True)
    return [{"device": dev.address, "name": adv.local_name or dev.name,
             "rssi": adv.rssi, "verified_identity": False}
            for dev, adv in devices.values()
            if SERVICE in [s.lower() for s in adv.service_uuids]]

async def read_status(device):
    from bleak import BleakClient
    if not isinstance(device, str) or not 1 <= len(device) <= 128:
        raise ValueError("select a device from ble-scan")
    async with BleakClient(device, timeout=10) as client:
        if client.services.get_service(SERVICE) is None:
            raise ValueError("not a DeckBridge BLE service")
        data = bytes(await client.read_gatt_char(STATUS))
        if not 1 <= len(data) <= 128:
            raise ValueError("invalid status length")
        s = data.decode("ascii")
        return parse_status(s)

def discover():
    return asyncio.run(scan())

def status(device):
    return asyncio.run(read_status(device))


def parse_status(s):
    import re
    match=re.fullmatch(r"(DB[12]);BLE=1;WIFI=([01]);CAM=([01]);HID=([01]);MSC=0;ARM=0",s)
    if not match or (match[1]=="DB1" and any(x!="0" for x in match.groups()[1:])):
        raise ValueError("unknown BLE status")
    return {"protocol":match[1],"ble":True,"wifi":match[2]=="1",
            "camera":match[3]=="1","hid":match[4]=="1","msc":False,"armed":False,
            "verified_identity":False,"transport":"ble_read_only",
            "control_over_ble":False}
