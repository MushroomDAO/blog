import json
import unittest
from unittest.mock import patch
from deckbridge.host.client import BridgeClient
from deckbridge.host.capabilities import normalize
from deckbridge.host.uart import validate_page
from deckbridge.host.ble import parse_status

def lab():
    return dict(firmware_version="0.1-poc",boot_id="1234567890abcdef",
        arm_epoch="00000001",camera_ready=True,camera_enabled=True,
        hid_ready=True,usb_mounted=True,usb_suspended=False,armed=True,
        vbus_output_disabled=True)

class HardwareBridgeTests(unittest.TestCase):
    def test_legacy_status(self):
        s=normalize(lab())
        self.assertTrue(s["capabilities"]["snapshot"])
        self.assertTrue(s["capabilities"]["hid_tap"])
        self.assertFalse(s["capabilities"]["media_stage"])
        with self.assertRaises(ValueError):normalize({"firmware_version":"unknown"})
        with self.assertRaises(ValueError):normalize({**lab(),"camera_enabled":1})
        self.assertFalse(normalize({**lab(),"usb_suspended":True})["capabilities"]["hid_tap"])
        with self.assertRaises(ValueError):normalize({"protocol":"unknown","capabilities":{"hid_tap":True}})
    def test_lab_ascii_tap(self):
        c=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        def request(method,path,body,headers):
            rid,boot,epoch,key=body.decode().split()
            self.assertEqual((method,path,boot,epoch,key),("POST","/v1/hid/tap",
                "1234567890abcdef","00000001","KEY_2"))
            self.assertEqual(len(rid),32)
            self.assertEqual(headers["Content-Type"],"text/plain")
            return "application/json",json.dumps(dict(action_id=rid,report_sent=True,release_sent=True)).encode()
        with patch.object(c,"status",return_value=normalize(lab())),patch.object(c,"request",side_effect=request):
            self.assertFalse(c.tap("KEY_2")["target_effect_verified"])
        with patch.object(c,"status",return_value=normalize({**lab(),"armed":False})),patch.object(c,"request") as r:
            with self.assertRaises(ValueError):c.tap("KEY_2")
            r.assert_not_called()
    def test_new_board_capabilities_fail_closed(self):
        s=normalize({"protocol":"hardwarebridge-cores3-v1","capabilities":{
            "uart_read":True,"media_stage":True,"flash_target":True,"hid_tap":1}})
        self.assertEqual(s["capabilities"],dict(snapshot=False,hid_tap=False,
            uart_read=True,media_stage=False,flash_target=False))
    def test_uart_page(self):
        p=dict(boot_id="boot",oldest=4,start=4,next=6,end=7,dropped=4,data_hex="6869")
        self.assertEqual(validate_page(p,0,2,"boot")["text"],"hi")
        for q in ({**p,"next":7},{**p,"dropped":3},{**p,"data_hex":"zz"},{**p,"boot_id":"other"}):
            with self.assertRaises(ValueError):validate_page(q,0,2,"boot")
    def test_uart_request_and_disabled(self):
        c=BridgeClient("https://192.0.2.2","a"*64,"b"*64)
        with patch.object(c,"status",return_value={"capabilities":{"uart_read":False}}):
            with self.assertRaises(ValueError):c.uart_read()
        with patch.object(c,"status",return_value={"boot_id":"boot","capabilities":{"uart_read":True}}),patch.object(
                c,"json_request",return_value=dict(boot_id="boot",oldest=0,start=0,next=1,end=1,dropped=0,data_hex="41")) as req:
            self.assertEqual(c.uart_read(0,1)["text"],"A")
            req.assert_called_once_with("GET","/v1/uart/log?cursor=0&limit=1")
    def test_ble_read_only(self):
        self.assertFalse(parse_status("DB1;BLE=1;WIFI=0;CAM=0;HID=0;MSC=0;ARM=0")["wifi"])
        s=parse_status("DB2;BLE=1;WIFI=1;CAM=1;HID=0;MSC=0;ARM=0")
        self.assertTrue(s["wifi"]);self.assertFalse(s["control_over_ble"])
        with self.assertRaises(ValueError):parse_status("DB2;BLE=1;WIFI=1;CAM=1;HID=0;MSC=0;ARM=1")
