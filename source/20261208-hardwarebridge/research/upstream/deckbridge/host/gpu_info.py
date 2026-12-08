"""Decode observed native PCI type-0 header, not a GPU driver."""
import re

def parse(raw):
    if not isinstance(raw,str) or re.fullmatch(r"(?:[0-9a-f]{160}|[0-9a-f]{256}|[0-9a-f]{320}|[0-9a-f]{384}|[0-9a-f]{512})",raw) is None:
        raise ValueError("invalid native GPU frame")
    words=[int(raw[i:i+8],16) for i in range(0,len(raw),8)]
    state,count,bdf,reserved=words[:4];h=words[4:20]
    registers=preboot_registers(words)
    if reserved or count>65536 or state>3:
        raise ValueError("invalid GPU discovery state")
    result={"discovery":("absent","found","ambiguous","inconsistent")[state],
            "candidate_count":count,"compute_ready":False,
            "scope":"native_pci_config_read_only_segment_0",
            "preboot_registers":registers,"workspace":workspace(words),
            "preboot_dma_trial":dma_trial(words),"native_iommu":iommu(words)}
    if state!=1:
        if bdf!=0xffffffff or any(h) or (state==0 and count!=0) or (state==2 and count<2) or (state==3 and count!=1):
            raise ValueError("inconsistent GPU discovery frame")
        return result
    if count!=1 or bdf>65535 or h[0]!=0x163f1002 or h[2]>>8!=0x030000 or h[3]&0x007f0000:
        raise ValueError("unexpected GPU identity")
    bars=[]
    i=0
    while i<6:
        slot=i;v=h[4+i];i+=1
        item={"index":slot,"raw":f"0x{v:08x}","size_bytes":None}
        if v==0 or v==0xffffffff:
            item.update(kind="unassigned_or_unimplemented",base=None)
        elif v&1:
            item.update(kind="io",base=f"0x{v&~3:x}")
        else:
            kind=(v>>1)&3
            base=v&~15
            if kind==2:
                if i==6:raise ValueError("truncated 64-bit BAR")
                base|=h[4+i]<<32
                item["raw_high"]=f"0x{h[4+i]:08x}";i+=1
            if kind in (0,2):
                item.update(kind="mem64" if kind==2 else "mem32",base=f"0x{base:x}" if base else None,prefetchable=bool(v&8))
            else:item.update(kind="unsupported_memory_type",base=None)
        bars.append(item)
    if registers["state"]=="sampled":
        for bar in bars:
            if bar["index"]==5:bar["size_bytes"]=registers["bar5_bytes"]
    command=h[1]&0xffff
    return {**result,"pci_address":f"0000:{bdf>>8:02x}:{(bdf>>3)&31:02x}.{bdf&7}",
            "vendor_id":"1002","device_id":"163f","revision":h[2]&255,
            "class_code":"030000","expected_isa":"gfx1033",
            "pci_command":f"0x{command:04x}","memory_decode_enabled":bool(command&2),
            "bus_master_enabled":bool(command&4),"subsystem_vendor_id":f"{h[11]&0xffff:04x}",
            "subsystem_device_id":f"{h[11]>>16:04x}","bars":bars,
            "raw_header_dwords":[f"0x{x:08x}" for x in h],
            "note":"BAR5 length and GRBM values, if sampled, are preboot firmware observations; no current power-state or GPU queue readiness claim."}

def preboot_registers(words):
    if len(words)==20:return {"state":"not_reported"}
    r=words[20:32];state=r[0]
    if state>4:raise ValueError("unknown preboot register state")
    if state!=1:
        if any(r[1:]):raise ValueError("invalid refused register frame")
        return {"state":("disabled","sampled","refused","read_error","native_mismatch")[state]}
    _,bdf,base,base_high,size,size_high,bar,s1,s2,*reserved=r
    if (words[0]!=1 or bdf!=words[2] or base!=words[13] or bar!=base or
        base_high or size_high or not base or base&15 or (words[12]&7)==4 or
        not words[5]&2 or not 0x8014<=size<=0x1000000 or size&(size-1) or
        base&(size-1) or base+size>2**32 or 0xffffffff in (s1,s2) or any(reserved)):
        raise ValueError("register sample does not match native PCI identity or BAR")
    return {"state":"sampled","source":"uefi_pci_io_pre_exit_boot_services",
            "bar5_base":f"0x{base:x}","bar5_bytes":size,
            "d0_at_sampling":True,
            "grbm_status":f"0x{s1:08x}","grbm_status2":f"0x{s2:08x}",
            "native_mmio_read_performed":False}

def workspace(words):
    base={"gpu_vm_installed":False,"gpu_dma_mapping_established":False,"gpu_dispatch_performed":False}
    if len(words)<40:return {"state":"not_reported",**base}
    m=words[32:40]
    if m[0]==0 and len(words)>=48 and not any(m):return {"state":"not_requested",**base}
    if m[0] not in (1,2,3):raise ValueError("invalid GPU workspace state")
    if m[0]!=1:
        if any(m[1:]):raise ValueError("invalid failed GPU workspace frame")
        return {"state":"allocation_failed" if m[0]==2 else "validation_failed",**base}
    if m[1:]!=[49152,4,6,2,22,44,1]:
        raise ValueError("unexpected GPU workspace layout")
    return {"state":"cpu_prepared_and_checked",**base,
            "usable_bytes":m[1],"page_table_pages":m[2],"payload_pages":m[3],
            "cpu_guard_pages":m[4],"pm4_fragment_dwords":m[5],"shader_bytes":m[6],
            "bus_address_mode":"synthetic_fixture_only","output_buffer":"untouched_sentinel",
            "note":"CPU allocated and verified page-table and payload bytes; no GPU memory translation or execution has occurred."}

def dma_trial(words):
    base={"mapping_active":False,"post_ebs_mapping_verified":False,
          "gpu_vm_installed":False,"gpu_dispatch_performed":False}
    if len(words)<48:return {"state":"not_reported",**base}
    state,bdf,low,high,size,tables,released,identity=words[40:48]
    if state==0 and len(words)==64 and not any(words[40:48]):return {"state":"not_requested",**base}
    if state not in range(1,7):raise ValueError("invalid DMA trial state")
    if state!=1:
        if any(words[41:48]):raise ValueError("unexpected data in failed DMA trial")
        return {"state":("","mapped_checked_released","refused","allocation_failed",
                         "map_failed","invalid_mapping_or_tables","native_mismatch")[state],**base}
    addr=low|(high<<32)
    if (words[0]!=1 or words[20]!=1 or bdf!=words[2] or not addr or addr&4095 or
        addr+49152>1<<48 or size!=49152 or tables!=4 or released!=1 or identity not in (0,1)):
        raise ValueError("invalid released DMA trial evidence")
    return {"state":"mapped_checked_released",**base,
            "source":"uefi_pci_io_common_buffer_pre_exit_boot_services",
            "historical_device_address":f"0x{addr:x}","mapped_bytes":size,
            "page_table_pages_checked":tables,"cpu_device_address_equal":bool(identity),
            "unmap_and_free_completed":True,
            "note":"Firmware mapping was temporary; address must never be reused after unmap."}

def iommu(words):
    base={"dma_mapping_authorized":False,"gpu_vm_installed":False,
          "iommu_modified":False,"gpu_dispatch_performed":False}
    if len(words)<64:return {"state":"not_reported",**base}
    i=words[48:64];state=i[0]
    if not 1<=state<=7:raise ValueError("invalid IOMMU observation state")
    if state!=1:
        if any(i[1:]):raise ValueError("invalid refused IOMMU observation")
        return {"state":("","matched","ivrs_absent","invalid_or_inaccessible_acpi",
                         "gpu_not_covered","unsupported_topology","pci_mismatch","gpu_not_unique")[state],**base}
    gpu,rid,unit,typ,cap,lo,hi,header,caplo,caphi,mmio,cl,ch,sl,sh=i[1:]
    address=lo|(hi<<32)
    if (words[0]!=1 or gpu!=words[2] or rid>65535 or unit>65535 or typ not in (0x10,0x11,0x40) or
        not 0x40<=cap<=0xf0 or cap&3 or not address or address&0x3fff or address>=1<<52 or
        address!=((caplo&0xffffc000)|(caphi<<32)) or header&0x700ff!=0x3000f or mmio not in (1,2,3)):
        raise ValueError("IOMMU topology and live PCI capability disagree")
    control=cl|(ch<<32);status=sl|(sh<<32)
    if mmio==1:
        if not caplo&1 or not 0xfe000000<=address<=0xffffc000 or (1<<64)-1 in (control,status):
            raise ValueError("invalid native MMIO sample")
    elif control or status:raise ValueError("unavailable IOMMU sample must be empty")
    fmt=lambda x:f"0000:{x>>8:02x}:{(x>>3)&31:02x}.{x&7}"
    return {"state":"matched",**base,"gpu_bdf":fmt(gpu),"requester_id":fmt(rid),
            "iommu_bdf":fmt(unit),"ivhd_type":f"0x{typ:02x}","pci_capability_offset":f"0x{cap:02x}",
            "mmio_base":f"0x{address:x}","capability_header":f"0x{header:08x}",
            "register_window_enabled":bool(caplo&1),
            "native_mmio_state":("","sampled","refused","read_error")[mmio],
            "control":f"0x{control:016x}" if mmio==1 else None,
            "status":f"0x{status:016x}" if mmio==1 else None,
            "iommu_enable_bit":bool(control&1) if mmio==1 else None,
            "note":"IVRS coverage and window decode do not prove translation, DTE contents, DMA permission, or native GPU ownership."}

def read(client):
    if client.status().get("capabilities",{}).get("deck_gpu_probe") is not True:
        raise ValueError("GPU probe firmware unavailable")
    before=client.usb_reply()
    response=client.json_request("GET","/v1/usb/gpu")
    keys=("boot_id","usb_link","build_id","model_index")
    if not isinstance(response,dict) or response.get("compute_ready") is not False or any(response.get(k)!=before.get(k) or k not in before for k in keys):
        raise ValueError("GPU report not bound to current native reply")
    parsed=parse(response.get("gpu_hex"))
    after=client.usb_reply()
    if any(after.get(k)!=before.get(k) for k in keys):
        raise ValueError("Deck session changed")
    return {**parsed,**{k:before[k] for k in keys}}
