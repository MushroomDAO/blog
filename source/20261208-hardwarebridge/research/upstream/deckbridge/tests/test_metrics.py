import unittest
from unittest.mock import Mock
from deckbridge.host import metrics

def sample():
    return dict(boot_id="1"*16,usb_link=19,build_id="2"*40,model_index=4,
        request_id="3"*16,prompt_tokens=13,generated_tokens=9,prefill_ns=397480000,
        decode_ns=361210000,cores=1,context_limit=512)

class MetricsTests(unittest.TestCase):
    def test_rate_and_identity(self):
        s=sample();p=metrics.validate(s,s,s["request_id"])
        self.assertAlmostEqual(p["decode_tokens_per_second"],8e9/361210000)
        self.assertAlmostEqual(p["prefill_tokens_per_second"],13e9/397480000)
        self.assertEqual(p["decode_forward_passes"],8)
        self.assertIs(metrics.validate({**s,"q4_f16c_enabled":True},s)["q4_f16c_enabled"],True)
        with self.assertRaises(ValueError):metrics.validate({**s,"q4_f16c_enabled":1},s)
        self.assertIsNone(metrics.validate({**s,"generated_tokens":1},s)["decode_tokens_per_second"])
        for changed in ({"model_index":2},{"usb_link":20},{"request_id":"bad"},
                        {"cores":0},{"decode_ns":0},{"prompt_tokens":513},{"generated_tokens":True}):
            with self.assertRaises(ValueError):metrics.validate({**s,**changed},s)
        with self.assertRaises(ValueError):metrics.validate(s,s,"4"*16)
    def test_read_only_and_session_change(self):
        c=Mock();s=sample()
        c.status.return_value={"capabilities":{"deck_metrics":True}}
        c.usb_reply.side_effect=[s,s];c.json_request.return_value=s
        self.assertEqual(metrics.read(c,s["request_id"])["model_index"],4)
        c.json_request.assert_called_once_with("GET","/v1/usb/metrics")
        c.usb_reply.side_effect=[s,{**s,"usb_link":20}]
        with self.assertRaisesRegex(ValueError,"session changed"):metrics.read(c)
