import unittest
from unittest.mock import Mock
from deckbridge.host import cpu_profile,cpu_bench

class CpuProfileTests(unittest.TestCase):
    def test_same_workload_and_real_options(self):
        raw=b'prompt="Hello threads=2" max_tokens=16 ctx=512 threads=1 think=0 shutdown=0'
        cases=[]
        for mode in (False,True):
            for n in (1,2,4,8):
                cmd=cpu_profile.configure(raw,n,mode,4)+b" build_id=abc deck_metrics=1 deck_reboot=1"
                p=cpu_profile.describe(cmd,4,b"catalogue",b"store")
                self.assertEqual((p["threads"],p["q4_f16c"]),(n,mode))
                self.assertEqual(cpu_profile.parse(cmd)["prompt"][1],b"Hello threads=2")
                cases.append(p["workload_sha256"])
        self.assertEqual(len(set(cases)),1)
        for bad in (raw+b" threads=8",raw.replace(b'max_tokens=16',b'max_tokens=0'),
                    raw.replace(b'shutdown=0',b'shutdown=1'),raw+b" temp=0.5"):
            with self.assertRaises(ValueError):cpu_profile.configure(bad,4,False,4)
        with self.assertRaises(ValueError):cpu_profile.configure(raw,4,True,2)
    def test_native_sample_requires_actual_cores_and_f16c(self):
        c=Mock();proof={"boot_id":"1"*16,"usb_link":7,"build_id":"2"*40,"model_index":4,"reply":"Hi"}
        meta={"cpu_profile":{"threads":4,"q4_f16c":True}}
        c.metrics.return_value={**proof,"cores":4,"q4_f16c_enabled":True}
        c.boot_status.return_value={"state":"exposed","sha256":"3"*64,"boot_id":proof["boot_id"]}
        self.assertEqual(cpu_bench.read_sample(c,proof,"3"*64,meta)["cores"],4)
        for key,val in (("cores",2),("q4_f16c_enabled",False),("q4_f16c_enabled",None),("usb_link",8)):
            c.metrics.return_value={**proof,"cores":4,"q4_f16c_enabled":True,key:val}
            with self.assertRaises(ValueError):cpu_bench.read_sample(c,proof,"3"*64,meta)
