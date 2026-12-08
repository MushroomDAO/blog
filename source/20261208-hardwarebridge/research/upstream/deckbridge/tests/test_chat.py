import json
import unittest
from unittest.mock import Mock
from deckbridge.host import chat

def idle():
    return dict(boot_id="1"*16,usb_link=19,build_id="2"*40,model_index=2,
        ready_nonce="3"*16,request_id="",state="idle",reply_hex="")
class ChatTests(unittest.TestCase):
    def test_prompt_bounds(self):
        self.assertEqual(chat.encode_prompt("What is 2+2?"),b"What is 2+2?")
        for p in (""," ","x"*39,"你好","a\nb"):
            with self.assertRaises(ValueError):chat.encode_prompt(p)
    def test_status(self):
        s=idle();self.assertEqual(chat.validate_status(s,s["boot_id"]),s)
        for mod in (dict(usb_link=-1),dict(ready_nonce="bad"),dict(reply_hex="ab"),dict(state="done"),dict(state="sent")):
            with self.assertRaises(ValueError):chat.validate_status({**s,**mod},s["boot_id"])
    def test_request_matches_answer_and_does_not_reboot(self):
        c=Mock();s=idle();boot=dict(state="exposed",boot_id=s["boot_id"],build_id=s["build_id"],sha256="4"*64)
        c.boot_status.return_value=boot
        result={**s,"ready_nonce":"5"*16,"request_id":s["ready_nonce"],"state":"done","reply_hex":"34"}
        c.chat_status.side_effect=[s,result]
        c.request.return_value=("application/json",json.dumps(dict(queued=True,request_id=s["ready_nonce"],inference_verified=False)).encode())
        self.assertEqual(chat.ask(c,"2+2?")["reply"],"4")
        c.request.assert_called_once()
        self.assertEqual(c.request.call_args.args[:3],("POST","/v1/chat/ask",b"2+2?"))
        self.assertEqual(c.request.call_args.args[3]["X-Reboot-Nonce"],s["ready_nonce"])
    def test_session_change_and_not_ready(self):
        c=Mock();s=idle();c.boot_status.return_value=dict(state="exposed",boot_id=s["boot_id"],build_id=s["build_id"],sha256="4"*64)
        c.chat_status.return_value={**s,"ready_nonce":""}
        with self.assertRaises(ValueError):chat.ask(c,"hello")
        c.request.assert_not_called()
        c.chat_status.side_effect=[s,{**s,"usb_link":20}]
        c.request.return_value=("application/json",json.dumps(dict(queued=True,request_id=s["ready_nonce"],inference_verified=False)).encode())
        with self.assertRaisesRegex(ValueError,"session changed"):chat.ask(c,"hello")
        c.request.assert_called_once()
