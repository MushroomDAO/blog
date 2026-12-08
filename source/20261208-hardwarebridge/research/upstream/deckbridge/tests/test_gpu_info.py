import unittest
from unittest.mock import Mock
from deckbridge.host import gpu_info

def report(state=1,count=1,bdf=0x0400,header=None):
    if header is None:
        header=[0]*16
        if state==1:
            header[:4]=[0x163f1002,0x00100006,0x030000ae,0x00800000]
            header[4:10]=[0x8000000c,0x10,0x9000000c,0,0xa001,0xf0000000]
    return "".join(f"{x:08x}" for x in [state,count,bdf,0,*header])

class GpuInfoTests(unittest.TestCase):
    def test_exact_bar_pairing(self):
        s=gpu_info.parse(report())
        self.assertEqual(s["pci_address"],"0000:04:00.0")
        self.assertEqual(s["expected_isa"],"gfx1033")
        self.assertEqual([x["index"] for x in s["bars"]],[0,2,4,5])
        self.assertEqual(s["bars"][0]["base"],"0x1080000000")
        self.assertEqual(s["bars"][3]["base"],"0xf0000000")
        self.assertTrue(s["memory_decode_enabled"])
        self.assertFalse(s["compute_ready"])
        self.assertTrue(all(x["size_bytes"] is None for x in s["bars"]))
    def test_negative_and_malformed(self):
        for state,count,name in [(0,0,"absent"),(2,2,"ambiguous"),(3,1,"inconsistent")]:
            self.assertEqual(gpu_info.parse(report(state,count,0xffffffff))["discovery"],name)
        for raw in (report()[:-1],report(0,1,0xffffffff),report(1,2),report().replace("163f1002","14351002")):
            with self.assertRaises(ValueError):gpu_info.parse(raw)
    def test_read_bound_to_live_session(self):
        c=Mock();native=dict(boot_id="1"*16,usb_link=4,build_id="2"*40,model_index=4)
        c.status.return_value={"capabilities":{"deck_gpu_probe":True}}
        c.usb_reply.return_value=native
        c.json_request.return_value={**native,"gpu_hex":report(),"compute_ready":False}
        self.assertEqual(gpu_info.read(c)["discovery"],"found")
        c.usb_reply.side_effect=[native,{**native,"usb_link":5}]
        with self.assertRaisesRegex(ValueError,"session changed"):gpu_info.read(c)

    def test_preboot_status_and_bar_size(self):
        raw=report()+"".join(f"{x:08x}" for x in [1,0x400,0xf0000000,0,0x80000,0,0xf0000000,0x1234,0x5678,0,0,0])
        s=gpu_info.parse(raw)
        self.assertEqual(s["preboot_registers"]["grbm_status"],"0x00001234")
        self.assertEqual(s["bars"][-1]["size_bytes"],0x80000)
        self.assertFalse(s["preboot_registers"]["native_mmio_read_performed"])
        self.assertFalse(s["compute_ready"])
        with self.assertRaises(ValueError):gpu_info.parse(raw[:160]+raw[160:].replace("00080000","00001000"))
        for state in (0,2,3,4):
            self.assertNotEqual(gpu_info.parse(report()+f"{state:08x}"+"0"*88)["preboot_registers"]["state"],"sampled")

    def test_cpu_workspace_is_not_gpu_execution(self):
        old=report(0,0,0xffffffff)+"00000002"+"0"*88
        good=old+"".join(f"{x:08x}" for x in (1,49152,4,6,2,22,44,1))
        parsed=gpu_info.parse(good)
        self.assertEqual(parsed["discovery"],"absent")
        self.assertEqual(parsed["workspace"]["state"],"cpu_prepared_and_checked")
        self.assertEqual(parsed["workspace"]["usable_bytes"],49152)
        self.assertFalse(parsed["compute_ready"])
        self.assertFalse(parsed["workspace"]["gpu_vm_installed"])
        self.assertFalse(parsed["workspace"]["gpu_dma_mapping_established"])
        self.assertFalse(parsed["workspace"]["gpu_dispatch_performed"])
        self.assertEqual(gpu_info.parse(old)["workspace"]["state"],"not_reported")
        for state in (2,3):
            failed=old+f"{state:08x}"+"0"*56
            self.assertIn(gpu_info.parse(failed)["workspace"]["state"],("allocation_failed","validation_failed"))
        with self.assertRaises(ValueError):gpu_info.parse(good[:-8]+"00000000")

    def test_released_dma_address_is_not_active_mapping(self):
        base=report()+"".join(f"{x:08x}" for x in [1,0x400,0xf0000000,0,0x80000,0,0xf0000000,0x1234,0x5678,0,0,0])
        dma=(1,0x400,0x12345000,2,49152,4,1,0)
        encode=lambda values:"".join(f"{x:08x}" for x in values)
        sample=gpu_info.parse(base+"0"*64+encode(dma))
        self.assertEqual(sample["workspace"]["state"],"not_requested")
        trial=sample["preboot_dma_trial"]
        self.assertEqual(trial["historical_device_address"],"0x212345000")
        self.assertTrue(trial["unmap_and_free_completed"])
        self.assertFalse(trial["mapping_active"])
        self.assertFalse(trial["post_ebs_mapping_verified"])
        self.assertFalse(sample["compute_ready"])
        for i,val in [(1,0x401),(2,1),(3,65536),(4,4096),(5,3),(6,0),(7,2)]:
            bad=list(dma);bad[i]=val
            with self.assertRaises(ValueError):gpu_info.parse(base+"0"*64+encode(bad))
        absent=report(0,0,0xffffffff)+"00000002"+"0"*88+"0"*64
        self.assertEqual(gpu_info.parse(absent+encode([2]+[0]*7))["preboot_dma_trial"]["state"],"refused")
        with self.assertRaises(ValueError):gpu_info.parse(absent+encode(dma))

    def test_native_iommu_no_dma_authority(self):
        base=report()+"0"*224
        encode=lambda xs:"".join(f"{x:08x}" for x in xs)
        i=[1,0x400,0x400,2,0x11,0x40,0xfed90000,0,0x000b000f,0xfed90001,0,1,1,0,0,0]
        s=gpu_info.parse(base+encode(i))["native_iommu"]
        self.assertEqual(s["iommu_bdf"],"0000:00:00.2")
        self.assertTrue(s["register_window_enabled"])
        self.assertTrue(s["iommu_enable_bit"])
        self.assertFalse(s["dma_mapping_authorized"])
        j=i.copy();j[11]=2;j[12]=0
        s=gpu_info.parse(base+encode(j))["native_iommu"]
        self.assertTrue(s["register_window_enabled"])
        self.assertIsNone(s["iommu_enable_bit"])
        for offset,value in [(1,0x401),(2,65536),(4,0x12),(5,0x41),(6,0),(8,0x0f),(9,0xfed90000),(11,2)]:
            bad=i.copy();bad[offset]=value
            with self.assertRaises(ValueError):gpu_info.parse(base+encode(bad))
        self.assertEqual(gpu_info.parse(base+encode([3]+[0]*15))["native_iommu"]["state"],"invalid_or_inaccessible_acpi")
