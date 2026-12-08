"""Small boot-only FAT16 capsule for CoreS3 PSRAM. Never writes a raw disk."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import shlex
import struct
import subprocess
import tempfile
from . import media, sd_manifest
from link_model_store import mounted_root, verify_model, write_new_marker
from select_model import read_catalog, _format

SIZE=4<<20
OFFSET=1<<20
KIND="deckbridge_ram_boot_fat16"
MODEL_IDS=("QWEN06","QWEN17","QWEN4","QWEN359")
MODEL_NAMES=("Qwen3-0.6B","Qwen3-1.7B","Qwen3-4B","Qwen3.5-9B")
DEV_READY="DECKAI DEV READY SD\n"
DEV_CMD=b"dev=1 threads=1 shutdown=0"
DEV_IDS=("QWEN06","QWEN17")  # legacy CoreS3 wire slots, NOT models in Dev Mode

def parse_dev_ready(text):
    """Existing READY envelope, optionally followed by bounded hardware evidence."""
    if text == DEV_READY:
        return {"status":"legacy-no-hardware-report"}
    if not isinstance(text,str) or len(text)>900 or not text.startswith(DEV_READY):
        raise ValueError("invalid fixed-SD Dev READY")
    fields=text[len(DEV_READY):].splitlines(keepends=True)
    idle=None
    if fields and re.fullmatch(r"DECKAI_DEV_IDLE=(lapic|poll)\n",fields[-1]):
        idle=fields.pop().partition("=")[2].strip()
    ssd=None
    if fields and fields[-1].startswith("DECKAI_SSD_V1="):
        value=fields.pop().partition("=")[2].rstrip("\n")
        match=re.fullmatch(r"read:(512|4096):([1-9][0-9]{0,19}):(unknown|mbr|gpt_header)",value)
        if value in ("absent","ambiguous","error","not_sampled"):
            ssd={"state":value}
        elif match and 3<=int(match[2]) and int(match[2])*int(match[1])<=0xffffffffffffffff:
            ssd={"state":"read","logical_block_bytes":int(match[1]),"blocks":int(match[2]),
                 "capacity_bytes":int(match[1])*int(match[2]),"layout":match[3]}
        else:
            raise ValueError("invalid preboot SSD receipt")
        ssd.update(backend="uefi_block_io",native_io=False,writable=False)
    wifi=None
    if fields and re.fullmatch(r"DECKAI_WIFI=(?:not_qualified|mmio_ready \(no link\)|mac_power_cycle_ok \(no link\)|mac_power_refused \(active/firmware present\)|mac_power_failed; cold reset before retry|mac_power_off_failed; cold reset before retry|pci_decode_failed|mmio_failed|pci_restore_failed; stop)\n",fields[-1]):
        wifi=fields.pop().partition("=")[2].strip()
    touch=None
    if fields and re.fullmatch(r"DECKAI_TOUCH=(?:board_unavailable|controller_failed|descriptor_failed|layout_unsupported|ready \(tap screen to test\))\n",fields[-1]):
        touch=fields.pop().partition("=")[2].strip()
    patch=None
    if fields and re.fullmatch(r"DECKAI_BT_PATCH=(not_attempted|rom_refused|transfer_failed|version_unverified|verified)\n",fields[-1]):
        patch=fields.pop().partition("=")[2].strip()
    if len(fields) not in (2,3,4,5) or not all(line.endswith("\n") for line in fields):
        raise ValueError("invalid Dev hardware report")
    match=re.fullmatch(r"DEV HW BT_PORT=(0|[1-9][0-9]{0,2})\n",fields[0])
    if not match or int(match[1])>255:
        raise ValueError("invalid Bluetooth root port")
    port=int(match[1])
    if fields[1]=="DEV HW NET=serial-only\n":
        net=None
    else:
        from net_probe_report import parse_frame
        try:
            net=parse_frame(fields[1][:-1].encode("ascii"))
        except (UnicodeError,ValueError) as exc:
            raise ValueError("invalid Dev network inventory") from exc
    bt={"route_mapped":bool(port),"root_port":port or None,"hci_initialized":False}
    if len(fields)>=3:
        match=re.fullmatch(r"DECKAI_BT_HCI_V1=(?:([0-9a-f]{32})(?:,rom=([0-9a-f]{2}))?|err:([0-9a-f]{8}))\n",fields[2])
        if not match:
            raise ValueError("invalid Dev Bluetooth HCI record")
        if match[1]:
            result=bytes.fromhex(match[1])
            vendor,product,bcd,interface,ep,version,rev,lmp,mfr,sub=struct.unpack("<HHHBBBHBHH",result)
            if not port or (vendor,product,interface)!=(0x13d3,0x3553,0) or not 0x81<=ep<=0x8f:
                raise ValueError("invalid Dev Bluetooth controller identity")
            bt.update(hci_initialized=True,vid_pid=f"{vendor:04x}:{product:04x}",bcd_device=bcd,
                      event_endpoint=ep,hci_version=version,hci_revision=rev,lmp_version=lmp,
                      manufacturer=mfr,lmp_subversion=sub,result_hex=match[1])
            if match[2]:
                if (version,rev,lmp,mfr,sub)!=(0x0a,0x000c,0x0a,0x005d,0x8822):
                    raise ValueError("unexpected controller for Realtek ROM result")
                bt["rom_version"]=int(match[2],16)
        else:
            status=struct.unpack(">i",bytes.fromhex(match[3]))[0]
            if status==0 or not -10<=status<=255 or (not port and status!=-7):
                raise ValueError("invalid Dev Bluetooth probe status")
            bt["hci_status"]=status
    if len(fields)>=4:
        match=re.fullmatch(r"DECKAI_BT_CAPS_V1=(skip|[0-9a-f]{16}|err:[0-9a-f]{8}),(skip|[0-9a-f]{16}|err:[0-9a-f]{8})\n",fields[3])
        if not match:
            raise ValueError("invalid Dev Bluetooth capability record")
        def features(value):
            if value=="skip":
                return {"state":"not_queried"}
            if value.startswith("err:"):
                status=struct.unpack(">i",bytes.fromhex(value[4:]))[0]
                if status==0 or not -6<=status<=255:
                    raise ValueError("invalid Bluetooth capability status")
                return {"state":"error","status":status}
            return {"state":"reported","mask_hex":value}
        lmp,le=map(features,match.groups())
        if not bt["hci_initialized"] and (lmp["state"]!="not_queried" or le["state"]!="not_queried"):
            raise ValueError("capabilities require a verified HCI version")
        if lmp["state"]=="reported":
            mask=bytes.fromhex(lmp["mask_hex"])
            # Core Vol 2 Part C: bits 37/38 of the LMP feature page.
            lmp.update(classic_supported=not bool(mask[4]&0x20),
                       le_supported=bool(mask[4]&0x40))
        if le["state"]!="not_queried" and not lmp.get("le_supported",False):
            raise ValueError("LE features require a controller LE support receipt")
        bt["capabilities"]={"lmp":lmp,"le":le}
    if len(fields)==5:
        match=re.fullmatch(r"DECKAI_BT_INQUIRY_V1=(off|skip|err:[0-9a-f]{8}|ok:[0-9a-f]{80})\n",fields[4])
        if not match:
            raise ValueError("invalid Dev Classic inquiry record")
        value=match[1]
        inquiry={"state":"disabled" if value=="off" else "not_queried",
                 "keyboard_candidates":[]}
        if value.startswith(("err:","ok:")):
            if not bt["hci_initialized"] or not bt["capabilities"]["lmp"].get("classic_supported",False):
                raise ValueError("inquiry requires verified Classic controller support")
            if value.startswith("err:"):
                status=struct.unpack(">i",bytes.fromhex(value[4:]))[0]
                if status==0 or not -6<=status<=255:
                    raise ValueError("invalid Classic inquiry status")
                inquiry.update(state="incomplete_or_error",status=status)
            else:
                raw=bytes.fromhex(value[3:])
                responses,count,reserved=struct.unpack_from("<HBB",raw)
                if reserved or count>4 or responses<count or any(raw[4+9*count:]):
                    raise ValueError("invalid inquiry response counts/padding")
                seen=set()
                for i in range(count):
                    record=raw[4+9*i:13+9*i]
                    addr=record[:6]
                    cod=int.from_bytes(record[6:],"little")
                    if not any(addr) or addr in seen or cod&0x1f43!=0x0540:
                        raise ValueError("invalid or duplicate keyboard candidate")
                    seen.add(addr)
                    inquiry["keyboard_candidates"].append({
                        "address":":".join(f"{n:02X}" for n in addr[::-1]),
                        "class_of_device":f"{cod:06x}","paired":False})
                inquiry.update(state="complete",response_count=responses)
        bt["inquiry"]=inquiry
    if patch is not None:
        if patch=="verified" and bt.get("rom_version")!=3:
            raise ValueError("verified Realtek patch requires an observed ROM 03")
        bt["firmware_patch"]=patch
    report={"status":"reported","bluetooth":bt,
            "network":net,"network_serial_only":net is None}
    if idle is not None:
        report["idle_mode"]=idle
    if touch is not None:
        report["touch"]={"state":touch,"input_verified":False}
    if wifi is not None:
        report["wifi"]={"state":wifi,"connected":False,"ip_address":None}
    if ssd is not None:
        report["storage"]=ssd
    return report

def expected_model(meta):
    index=meta.get("model_index",2)
    if type(index) is not int or not 1<=index<=len(MODEL_IDS):
        raise ValueError("unsupported model index")
    if "model_index" in meta and meta.get("model_id")!=MODEL_IDS[index-1]:
        raise ValueError("model index and directory disagree")
    return index

def config_files(root):
    root=media.ordinary_dir(root)
    llm=root/"LLM"
    media.ordinary_dir(llm)
    _, catalog, parsed, _=read_catalog(llm/"CATALOG.BIN")
    files={"LLM/CATALOG.BIN":catalog}
    local=llm/"LOCAL.ID"
    ext4=llm/"EXT4.CFG"
    if os.path.lexists(llm/"STORE.ID") or os.path.lexists(local)==os.path.lexists(ext4):
        raise ValueError("choose exactly one enrolled local FAT store or ext4 config")
    if local.exists():
        marker=media.input_file(root,"LLM/LOCAL.ID",16)
        if len(marker)!=16 or not any(marker):
            raise ValueError("invalid LOCAL.ID")
        files["LLM/STORE.ID"]=marker
        for model in parsed["models"]:
            name="LLM/"+model["id"]+"/CMDLINE.TXT"
            files[name]=media.input_file(root,name,4096)
            if any(c not in (9,10,13) and not 32<=c<=126 for c in files[name]):
                raise ValueError("non-ASCII cmdline")
        return files,"deck_microsd_fat"
    return media.boot_config(root),"ssd_ext4"

def enroll(card,out):
    # Add only a model-source identity file, not a boot selector. Existing
    # standalone loaders ignore LOCAL.ID. Preserve all weights and binaries.
    root=mounted_root(card)
    llm=root/"LLM"
    media.ordinary_dir(llm)
    for name in ("EFI/BOOT/BOOTX64.EFI","LLM/KERNEL.ELF"):
        media.input_file(root,name,16<<20)
    if any(os.path.lexists(llm/name) for name in ("STORE.ID","EXT4.CFG")):
        raise ValueError("use the original standalone four-model card, without external selectors")
    _, catalog, parsed, _=read_catalog(llm/"CATALOG.BIN")
    commands={}
    for model in parsed["models"]:
        verify_model(llm,llm,model)
        name="LLM/"+model["id"]+"/CMDLINE.TXT"
        commands[name]=media.input_file(root,name,4096)
    dest=Path(out).absolute()
    media.ordinary_dir(dest.parent)
    if root==dest or root in dest.parents:
        raise ValueError("snapshot must be outside the model card")
    dest.mkdir(mode=0o700)
    marker_path=llm/"LOCAL.ID"
    if os.path.lexists(marker_path):
        marker=media.input_file(root,"LLM/LOCAL.ID",16)
        if len(marker)!=16 or not any(marker):raise ValueError("invalid existing LOCAL.ID")
    else:
        marker=secrets.token_bytes(16)
        while not any(marker):marker=secrets.token_bytes(16)
        write_new_marker(marker_path,marker)
    for name,data in {"LLM/LOCAL.ID":marker,"LLM/CATALOG.BIN":catalog,**commands}.items():
        p=dest/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb") as stream:stream.write(data)
    return {"models":len(parsed["models"]),"config_snapshot":str(dest),
            "card_boot_files_changed":False,"model_weights_changed":False}

def write_image(payloads,dest):
    # Used only for new local files; FAT16 at 512-byte clusters, MBR ESP.
    if sum(map(len,payloads.values()))> (SIZE-OFFSET)-131072:
        raise ValueError("boot payload cannot fit in 4 MiB capsule")
    dest=Path(dest).absolute()
    media.ordinary_dir(dest.parent)
    with tempfile.TemporaryDirectory(prefix=".capsule-",dir=dest.parent) as td:
        t=Path(td);fat=t/"fat.img"
        with fat.open("xb") as s:s.truncate(SIZE-OFFSET)
        media.run("mkfs.fat","-F","16","-s","1","-h",str(OFFSET//512),"-n","DECKBOOT",str(fat))
        directories=sorted({p.as_posix() for name in payloads for p in Path(name).parents if p.as_posix()!="."},
                           key=lambda d:(d.count("/"),d))
        for name in directories:media.run("mmd","-i",str(fat),"::/"+name)
        for i,(name,data) in enumerate(payloads.items()):
            src=t/f"in-{i}";src.write_bytes(data)
            media.run("mcopy","-i",str(fat),str(src),"::/"+name)
            back=t/f"out-{i}"
            media.run("mcopy","-i",str(fat),"::/"+name,str(back))
            if back.read_bytes()!=data:raise ValueError("FAT16 readback mismatch")
        mbr=bytearray(512)
        struct.pack_into("<B3sB3sII",mbr,446,0,b"\xfe\xff\xff",0xef,
                         b"\xfe\xff\xff",OFFSET//512,(SIZE-OFFSET)//512)
        mbr[510:]=b"\x55\xaa"
        image=t/"boot.img"
        with image.open("xb") as s:
            s.write(mbr);s.seek(OFFSET)
            with fat.open("rb") as part:shutil.copyfileobj(part,s)
            s.flush();os.fsync(s.fileno())
        raw=media.regular_bytes(image,SIZE)
        if len(raw)!=SIZE:raise ValueError("bad capsule length")
        os.link(image,dest)
    return media.digest(raw)

def build(package,config_root,out,*,allow_reboot=False,allow_chat=False,model_index=None,allow_metrics=False,cpu_threads=None,q4_f16c=False,probe_gpu=False,probe_gpu_regs=False,prepare_gpu_memory=False,probe_gpu_dma=False,probe_iommu=False,cycle_usb=False,sd_selector=False,dev_mode=False,bt_inquiry=False,bt_peer=None,wifi_init=False):
    if wifi_init and not dev_mode:
        raise ValueError('WLAN MAC trial requires explicit fixed-SD Dev Mode')
    if bt_peer is not None:
        if not isinstance(bt_peer,str) or not re.fullmatch(r'[0-9a-fA-F]{12}',bt_peer) or bt_peer.lower() in ('000000000000','ffffffffffff'):
            raise ValueError('Bluetooth peer must be an explicit 12-hex-digit keyboard address')
        if not dev_mode or not bt_inquiry:
            raise ValueError('Bluetooth pairing requires explicitly enabled Dev inquiry')
        bt_peer=bt_peer.lower()
    if bt_inquiry and not dev_mode:
        raise ValueError("Classic keyboard inquiry requires explicit fixed-SD Dev Mode")
    if dev_mode:
        if not sd_selector or model_index not in (None,2) or any((allow_chat,allow_metrics,cpu_threads is not None,q4_f16c,cycle_usb)):
            raise ValueError("Dev Mode requires fixed SD, wire slot 2, no model chat/metrics")
        model_index=2
        allow_reboot=True
    if cycle_usb and not (allow_reboot and allow_chat):raise ValueError("cyclic USB experiment requires reboot and chat")
    if probe_iommu:probe_gpu=True
    if probe_gpu_dma:probe_gpu_regs=True
    if probe_gpu_regs or prepare_gpu_memory:probe_gpu=True
    if cpu_threads is None and q4_f16c:raise ValueError('F16C requires a CPU experiment')
    if cpu_threads is not None and not (allow_reboot and allow_metrics):raise ValueError('CPU experiment requires reboot and metrics')
    if allow_chat and not allow_reboot:raise ValueError("chat requires the existing idle reboot transport")
    receipt,files=media.runtime_payloads(package)
    cfg,store=config_files(config_root)
    if dev_mode:
        if store!="deck_microsd_fat":
            raise ValueError("Dev Mode uses fixed SD identity")
        if b"DECKAI_SD_SNAPSHOT_ABI_V1\0" not in files[media.RUNTIME[0]]:
            raise ValueError("runtime loader does not declare fixed SD snapshot ABI")
        # No model configuration or weight file is needed. Two entries retain
        # wire slot 2 compatibility with the existing CoreS3 firmware.
        cfg={"LLM/STORE.ID":cfg["LLM/STORE.ID"],
             "LLM/CATALOG.BIN":_format.encode_catalog(
                 [{"id":mid,"label":"Dev Mode (no model)"} for mid in DEV_IDS],1,1),
             **{"LLM/"+mid+"/CMDLINE.TXT":DEV_CMD+(b" deck_bt_inquiry=1" if bt_inquiry else b"")+(b" deck_bt_peer="+bt_peer.encode("ascii") if bt_peer is not None else b"")+(b" deck_wifi_init=1" if wifi_init else b"") for mid in DEV_IDS}}
    files.update(cfg)
    catalogue=_format.parse_catalog(files["LLM/CATALOG.BIN"])
    if model_index is not None:
        if type(model_index) is not int or not 1<=model_index<=len(MODEL_IDS) or model_index>len(catalogue["models"]) or catalogue["models"][model_index-1]["id"]!=MODEL_IDS[model_index-1]:
            raise ValueError("model index does not match standard catalogue")
        data=bytearray(files["LLM/CATALOG.BIN"]);struct.pack_into("<I",data,16,model_index-1)
        files["LLM/CATALOG.BIN"]=bytes(data);catalogue=_format.parse_catalog(bytes(data))
    selected=catalogue["default"]+1
    known=1<=selected<=len(MODEL_IDS) and catalogue["models"][selected-1]["id"]==MODEL_IDS[selected-1]
    if cycle_usb and not known:raise ValueError("cyclic USB experiment requires a standard model")
    if cpu_threads is not None:
        if not known:raise ValueError("CPU experiment requires a standard model")
        if q4_f16c and receipt["profile"]!="avx2":raise ValueError("F16C requires AVX2 runtime")
        from .cpu_profile import configure
        name="LLM/"+MODEL_IDS[selected-1]+"/CMDLINE.TXT"
        files[name]=configure(files[name],cpu_threads,q4_f16c,selected)
    # Bind the native reply to the exact EFI/kernel pair, including local
    # builds tested before their source changes are committed.
    source=receipt["source_commit"]
    build_id=hashlib.sha256(b"".join(hashlib.sha256(files[name]).digest() for name in media.RUNTIME)).hexdigest()[:40]
    for name in list(files):
        if name.endswith("/CMDLINE.TXT"):
            if re.search(rb"(?:^|\s)build_id=",files[name]):
                raise ValueError("remove pre-existing build_id from source config")
            files[name]=files[name].rstrip()+b" build_id="+build_id.encode("ascii")
            if re.search(rb"(?:^|\s)deck_reboot=",files[name]):
                raise ValueError("remove pre-existing deck_reboot from source config")
            if re.search(rb"(?:^|\s)deck_chat=",files[name]):
                raise ValueError("remove pre-existing deck_chat from source config")
            if allow_reboot:
                files[name]+=b" deck_reboot=1"
            if allow_chat and name in {"LLM/"+mid+"/CMDLINE.TXT" for mid in MODEL_IDS}:
                files[name]+=b" deck_chat=1"
            if re.search(rb"(?:^|\s)deck_usb_cycle=",files[name]):
                raise ValueError("remove pre-existing deck_usb_cycle from source config")
            if cycle_usb and name in {"LLM/"+mid+"/CMDLINE.TXT" for mid in MODEL_IDS}:
                files[name]+=b" deck_usb_cycle=1"
            if re.search(rb"(?:^|\s)deck_metrics=",files[name]):
                raise ValueError("remove pre-existing deck_metrics from source config")
            if allow_metrics:
                files[name]+=b" deck_metrics=1"
            if re.search(rb"(?:^|\s)deck_gpu=",files[name]):
                raise ValueError("remove pre-existing deck_gpu from source config")
            if re.search(rb"(?:^|\s)deck_gpu_regs=",files[name]):
                raise ValueError("remove pre-existing deck_gpu_regs from source config")
            if probe_gpu:
                files[name]+=b" deck_gpu=1"
            if probe_gpu_regs:
                files[name]+=b" deck_gpu_regs=1"
            if re.search(rb"(?:^|\s)deck_gpu_mem=",files[name]):
                raise ValueError("remove pre-existing deck_gpu_mem from source config")
            if prepare_gpu_memory:
                files[name]+=b" deck_gpu_mem=1"
            if re.search(rb"(?:^|\s)deck_gpu_dma=",files[name]):
                raise ValueError("remove pre-existing deck_gpu_dma from source config")
            if probe_gpu_dma:
                files[name]+=b" deck_gpu_dma=1"
            if re.search(rb"(?:^|\s)deck_iommu=",files[name]):
                raise ValueError("remove pre-existing deck_iommu from source config")
            if probe_iommu:
                files[name]+=b" deck_iommu=1"
            if len(files[name])>1023:raise ValueError("cmdline exceeds native 1023-byte bound")
    cpu_test=None
    if cpu_threads is not None:
        from .cpu_profile import describe
        cpu_test=describe(files["LLM/"+MODEL_IDS[selected-1]+"/CMDLINE.TXT"],selected,files["LLM/CATALOG.BIN"],files["LLM/STORE.ID" if store=="deck_microsd_fat" else "LLM/EXT4.CFG"])
    if sd_selector:
        if store != "deck_microsd_fat":
            raise ValueError("SD selector requires the enrolled physical FAT model card")
        # Selector-only candidate: no removable-media default EFI path.
        files[sd_manifest.EFI]=files.pop(media.RUNTIME[0])
        embedded=sd_manifest.build_manifest(files)
        sd_manifest.verify_manifest(embedded,files["LLM/STORE.ID"],
            lambda name,limit: files[name],
            lambda data: [m["id"] for m in _format.parse_catalog(data)["models"]])
        files[sd_manifest.MANIFEST_PATH]=embedded
    dest=Path(out).absolute();media.ordinary_dir(dest.parent);dest.mkdir(mode=0o700)
    sha=write_image(files,dest/"boot.img")
    manifest={"schema":1,"kind":KIND,"image_bytes":SIZE,"image_sha256":sha,
        "source_commit":source,"build_id":build_id,"profile":receipt["profile"],"model_store":store,
        "model_weights_included":False,"boot_tested":False,
        "files":{k:{"bytes":len(v),"sha256":media.digest(v)} for k,v in files.items()}}
    if sd_selector:
        manifest["sd_selector_manifest"]="DSDNEXT2"
        manifest["sd_selector_native_verified"]=False
    if known:
        manifest.update(model_index=selected,model_id=MODEL_IDS[selected-1])
    if dev_mode:manifest["runtime_mode"]="dev"
    if bt_inquiry:manifest["bt_inquiry"]=True
    if bt_peer is not None:manifest["bt_peer"]=bt_peer
    if wifi_init:manifest["wifi_init"]=True
    if cpu_test is not None:manifest["cpu_profile"]=cpu_test
    if receipt.get("source_state") == "local_working_tree":
        manifest["source_state"] = "local_working_tree"
    with (dest/"manifest.json").open("x") as stream:json.dump(manifest,stream,indent=2)
    return manifest

def upload_body(raw, sparse_supported):
    if not sparse_supported:
        return raw, {}
    page_bytes = 4096
    records = bytearray()
    zero_page = bytes(page_bytes)
    for index, offset in enumerate(range(0, len(raw), page_bytes)):
        page = raw[offset:offset + page_bytes]
        if page != zero_page:
            records.extend(struct.pack("<H", index))
            records.extend(page)
    if len(records) >= len(raw):
        return raw, {}
    return bytes(records), {"X-Image-Format": "sparse-pages-v1"}


def approved(directory,expected,*,allow_sd_preview=False):
    if not media.HEX64.fullmatch(str(expected)):raise ValueError("approved SHA-256 required")
    root=media.ordinary_dir(directory)
    meta=media.parse_json(media.input_file(root,"manifest.json",65536))
    if ("sd_selector_manifest" in meta or "sd_selector_native_verified" in meta) and not allow_sd_preview:
        raise ValueError("experimental SD selector capsule is not authorized for direct USB deployment")
    raw=media.input_file(root,"boot.img",SIZE)
    if (meta.get("kind")!=KIND or meta.get("schema")!=1 or meta.get("image_bytes")!=SIZE
        or meta.get("model_weights_included") is not False or len(raw)!=SIZE
        or meta.get("image_sha256")!=expected or media.digest(raw)!=expected
        or not media.HEX40.fullmatch(str(meta.get("source_commit","")))
        or not media.HEX40.fullmatch(str(meta.get("build_id",meta.get("source_commit",""))))
        or raw[510:512]!=b"\x55\xaa" or raw[450]!=0xef
        or struct.unpack_from("<II",raw,454)!=(OFFSET//512,(SIZE-OFFSET)//512)
        or raw[OFFSET+510:OFFSET+512]!=b"\x55\xaa"):
        raise ValueError("capsule verification failed")
    expected_model(meta)
    return meta,raw

def verify_sd_candidate(directory,expected,config_root):
    """Check actual FAT image bytes against both manifests and the enrolled card snapshot.

    No mounted target, USB operation, upload, install or reboot is performed.
    """
    meta,raw=approved(directory,expected,allow_sd_preview=True)
    if (meta.get("sd_selector_manifest")!="DSDNEXT2"
            or meta.get("sd_selector_native_verified") is not False
            or meta.get("model_store")!="deck_microsd_fat"):
        raise ValueError("not an experimental SD selector candidate")
    cfg,store=config_files(config_root)
    if store!="deck_microsd_fat":
        raise ValueError("requires enrolled FAT model card snapshot")
    with tempfile.TemporaryDirectory() as td:
        work=Path(td).resolve()
        image=work/"candidate.img";image.write_bytes(raw)
        # The image must not expose the generic USB fallback executable.
        # Distinguish a missing file from an unexpected FAT read failure.
        try:
            media.run("mcopy","-i",str(image)+"@@"+str(OFFSET),
                      "::/EFI/BOOT/BOOTX64.EFI",str(work/"forbidden.efi"))
        except subprocess.CalledProcessError as exc:
            if b"not found" not in (exc.stderr or b"").lower():
                raise ValueError("could not prove absence of USB default EFI") from exc
        else:
            raise ValueError("candidate contains forbidden USB default EFI")
        counter=0
        def extract(name,limit):
            nonlocal counter
            counter+=1
            target=work/("file-"+str(counter))
            media.run("mcopy","-i",str(image)+"@@"+str(OFFSET),"::/"+name,str(target))
            data=media.regular_bytes(target,limit)
            if meta["files"].get(name)!={"bytes":len(data),"sha256":media.digest(data)}:
                raise ValueError("outer capsule manifest mismatch: "+name)
            return data
        embedded=extract(sd_manifest.MANIFEST_PATH,
                         sd_manifest.HEADER.size+sd_manifest.MAX_ENTRIES*sd_manifest.RECORD.size)
        verified=sd_manifest.verify_manifest(embedded,cfg["LLM/STORE.ID"],extract,
            lambda data: [m["id"] for m in _format.parse_catalog(data)["models"]])
    if verified["build_id"]!=meta.get("build_id"):
        raise ValueError("outer and embedded build IDs disagree")
    catalog=_format.parse_catalog(verified["files"][sd_manifest.CATALOG])
    selected=catalog["default"]+1
    model_id=catalog["models"][selected-1]["id"]
    if "model_index" in meta and (meta["model_index"]!=selected or meta["model_id"]!=model_id):
        raise ValueError("outer and embedded model selection disagree")
    for name,data in verified["files"].items():
        if name.endswith("/CMDLINE.TXT"):
            tokens=shlex.split(data.decode("ascii"))
            if [t for t in tokens if t.startswith("build_id=")]!=["build_id="+verified["build_id"]]:
                raise ValueError("command line build ID mismatch")
    inquiry=meta.get("bt_inquiry",False)
    wifi_init=meta.get("wifi_init",False)
    if type(wifi_init) is not bool or (wifi_init and meta.get("runtime_mode")!="dev"):
        raise ValueError("invalid WLAN MAC trial approval")
    peer=meta.get("bt_peer")
    if peer is not None and (not isinstance(peer,str) or not re.fullmatch(r"[0-9a-f]{12}",peer) or peer in ("000000000000","ffffffffffff") or not inquiry or meta.get("runtime_mode")!="dev"):
        raise ValueError("invalid explicit Bluetooth peer approval")
    if type(inquiry) is not bool or (inquiry and meta.get("runtime_mode")!="dev"):
        raise ValueError("invalid Bluetooth inquiry approval")
    if meta.get("runtime_mode")=="dev":
        if selected!=2 or [m["id"] for m in catalog["models"]]!=list(DEV_IDS):
            raise ValueError("invalid Dev Mode wire catalogue")
        for name,data in verified["files"].items():
            if name.endswith("/CMDLINE.TXT"):
                tokens=shlex.split(data.decode("ascii"))
                if not data.startswith(DEV_CMD+b" ") or [t for t in tokens if t.startswith("dev=")]!=["dev=1"] or [t for t in tokens if t.startswith("deck_reboot=")]!=["deck_reboot=1"] or any(t.startswith("deck_chat=") for t in tokens):
                    raise ValueError("candidate must be model-free and reboot-enabled")
                if [t for t in tokens if t.startswith("deck_bt_inquiry=")]!=(["deck_bt_inquiry=1"] if inquiry else []):
                    raise ValueError("candidate Classic inquiry must match explicit approval")
                if [t for t in tokens if t.startswith("deck_bt_peer=")]!=(["deck_bt_peer="+peer] if peer is not None else []):
                    raise ValueError("candidate Bluetooth peer must match explicit approval")
                if [t for t in tokens if t.startswith("deck_wifi_init=")]!=(["deck_wifi_init=1"] if wifi_init else []):
                    raise ValueError("candidate WLAN MAC trial must match explicit approval")
    elif any(data.startswith(b"dev=1 ") for name,data in verified["files"].items() if name.endswith("/CMDLINE.TXT")):
        raise ValueError("undeclared Dev Mode")
    if any(p not in verified["files"] and p!=sd_manifest.MANIFEST_PATH
            and not p.startswith("LICENSES/") for p in meta["files"]):
        raise ValueError("outer manifest has unexpected runtime files")
    return {"status":"HOST_VERIFIED","image_sha256":expected,
        "build_id":verified["build_id"],"model_index":selected,"model_id":model_id,
        "verified_runtime_files":len(verified["files"]),
        "model_weights_included":False,"runtime_mode":meta.get("runtime_mode","model"),"bt_inquiry":inquiry,"bt_peer":peer,"wifi_init":wifi_init,"native_selector_verified":False,
        "physical_deck_tested":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    e=sub.add_parser("enroll-card");e.add_argument("--card",required=True);e.add_argument("--out",required=True)
    v=sub.add_parser("verify-sd");v.add_argument("--candidate",required=True);v.add_argument("--approve-sha256",required=True);v.add_argument("--config-root",required=True)
    b=sub.add_parser("build");b.add_argument("--runtime-zip",required=True);b.add_argument("--config-root",required=True);b.add_argument("--out",required=True)
    b.add_argument("--sd-selector",action="store_true",help="include experimental SD selector manifest; does not install or activate a selector")
    b.add_argument("--dev-mode",action="store_true",help="model-free fixed SD candidate, existing wire slot 2")
    b.add_argument("--bt-inquiry",action="store_true",help="opt-in one finite Classic keyboard inquiry on the isolated Deck controller")
    b.add_argument("--bt-peer",help="explicit owner keyboard address, 12 hex digits; requires Dev inquiry and firmware-enabled runtime")
    b.add_argument("--wifi-init",action="store_true",help="explicit cold WLAN MAC on/off trial; no transmit, no DMA, no association")
    b.add_argument("--allow-reboot",action="store_true")
    b.add_argument("--allow-chat",action="store_true")
    b.add_argument("--cycle-usb",action="store_true",help="experimental reusable xHCI rings; requires reboot and chat")
    b.add_argument("--model-index",type=int,choices=range(1,5))
    b.add_argument("--allow-metrics",action="store_true")
    b.add_argument("--threads",type=int,choices=(1,2,4,8))
    b.add_argument("--q4-f16c",action="store_true")
    b.add_argument("--probe-gpu",action="store_true")
    b.add_argument("--probe-gpu-regs",action="store_true",help="explicit preboot read-only GRBM sampling")
    b.add_argument("--prepare-gpu-memory",action="store_true",help="CPU-only VM workspace self-test, no GPU installation")
    b.add_argument("--probe-gpu-dma",action="store_true",help="temporary UEFI common buffer map/unmap; no device execution")
    b.add_argument("--probe-iommu",action="store_true",help="native read-only IVRS, PCI and qualified IOMMU status")
    x=p.parse_args()
    try:
        if x.cmd=="verify-sd":
            result=verify_sd_candidate(x.candidate,x.approve_sha256,x.config_root)
        else:
            result=enroll(x.card,x.out) if x.cmd=="enroll-card" else build(x.runtime_zip,x.config_root,x.out,allow_reboot=x.allow_reboot,allow_chat=x.allow_chat,model_index=x.model_index,allow_metrics=x.allow_metrics,cpu_threads=x.threads,q4_f16c=x.q4_f16c,probe_gpu=x.probe_gpu,probe_gpu_regs=x.probe_gpu_regs,prepare_gpu_memory=x.prepare_gpu_memory,probe_gpu_dma=x.probe_gpu_dma,probe_iommu=x.probe_iommu,cycle_usb=x.cycle_usb,sd_selector=x.sd_selector,dev_mode=x.dev_mode,bt_inquiry=x.bt_inquiry,bt_peer=x.bt_peer,wifi_init=x.wifi_init)
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as exc:p.exit(2,f"Capsule stopped: {exc}\n")
if __name__=="__main__":main()
