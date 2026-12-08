"""Create a model-free 64 MiB EFI disk from a runtime ZIP and linked USB config.
No raw devices, mount, partition changes, model copies, or credentials.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from package_runtime import regular_bytes
from select_model import read_catalog
from link_ext4_store import build_config

SIZE = 64 * 1024 * 1024
OFFSET = 1024 * 1024
RUNTIME = ("EFI/BOOT/BOOTX64.EFI", "LLM/KERNEL.ELF")
HEX64 = re.compile(r"[0-9a-f]{64}")
HEX40 = re.compile(r"[0-9a-f]{40}")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def parse_json(data):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError("duplicate JSON key")
            out[k] = v
        return out
    result = json.loads(data, object_pairs_hook=pairs)
    if not isinstance(result, dict):
        raise ValueError("expected JSON object")
    return result

def ordinary_dir(value):
    p = Path(value).absolute()
    if p == Path("/") or Path("/dev") in (p, *p.parents) or ".." in p.parts:
        raise ValueError("ordinary local directory required")
    if any(not stat.S_ISDIR(x.lstat().st_mode) for x in (p, *p.parents)):
        raise ValueError("symlink/non-directory component refused")
    return p

def input_file(base, rel, limit):
    p = base / rel
    ordinary_dir(p.parent)
    return regular_bytes(p, limit)

def runtime_payloads(package):
    archive_data = regular_bytes(package, 32 << 20)
    import io
    with zipfile.ZipFile(io.BytesIO(archive_data)) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or len(names) > 16:
            raise ValueError("duplicate or excessive ZIP members")
        def read(name, limit):
            info = z.getinfo(name)
            if not 0 < info.file_size <= limit:
                raise ValueError("invalid ZIP member size")
            return z.read(info)
        receipt = parse_json(read("RELEASE.json", 65536))
        if (receipt.get("package_kind") != "deckai_runtime_overlay" or
            receipt.get("static_binary_validation") != "passed" or
            receipt.get("model_weights_included") is not False or
            not HEX40.fullmatch(str(receipt.get("source_commit", ""))) or
            receipt.get("profile") not in ("avx2","sse2")):
            raise ValueError("invalid runtime package receipt")
        files = {}
        for name in RUNTIME:
            data = read(name, 16 << 20)
            meta = receipt["files"][name]
            if meta["bytes"] != len(data) or meta["sha256"] != digest(data):
                raise ValueError("runtime hash/length mismatch")
            files[name] = data
        # Preserve redistribution notices. Do not extract any arbitrary member.
        for src, dst in (("LICENSE","LICENSES/DECKAI.TXT"),
                         ("licenses/llm-asm-LICENSE.txt","LICENSES/LLMASM.TXT"),
                         ("THIRD_PARTY.md","LICENSES/SOURCES.TXT")):
            data = read(src, 1 << 20)
            meta = receipt["files"][src]
            if meta["bytes"] != len(data) or meta["sha256"] != digest(data):
                raise ValueError("notice hash/length mismatch")
            files[dst] = data
    return receipt, files

def boot_config(config_root):
    root = ordinary_dir(config_root)
    llm = ordinary_dir(root / "LLM")
    if os.path.lexists(llm / "STORE.ID"):
        raise ValueError("conflicting FAT secondary store selector")
    _, catalog, parsed, _ = read_catalog(llm / "CATALOG.BIN")
    cfg = input_file(root, "LLM/EXT4.CFG", 256)
    if len(cfg) != 256 or cfg[:8] != b"DEXT4V01":
        raise ValueError("first link and validate the real SSD ext4 model directory")
    n = struct.unpack_from("<H", cfg, 40)[0]
    if not 2 <= n <= 191:
        raise ValueError("invalid ext4 path length")
    expected = build_config(uuid.UUID(bytes=cfg[8:24]), cfg[24:40], cfg[64:64+n].decode("ascii"))
    if cfg != expected:
        raise ValueError("noncanonical ext4 config")
    files = {"LLM/CATALOG.BIN": catalog, "LLM/EXT4.CFG": cfg}
    for model in parsed["models"]:
        name = "LLM/" + model["id"] + "/CMDLINE.TXT"
        p = root / name
        ordinary_dir(p.parent)
        # Empty cmdline is a legal explicit file. Other files use bounded reads.
        if p.is_symlink() or not stat.S_ISREG(p.lstat().st_mode):
            raise ValueError("invalid command line file")
        if p.stat().st_size == 0:
            data = b""
        else:
            data = input_file(root, name, 4096)
        if any(c not in (9,10,13) and not 32 <= c <= 126 for c in data):
            raise ValueError("invalid ASCII command line")
        files[name] = data
    return files

def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, timeout=60, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def build(package, config_root, out):
    receipt, payloads = runtime_payloads(package)
    payloads.update(boot_config(config_root))
    if sum(map(len,payloads.values())) > 16 << 20:
        raise ValueError("boot payload too large")
    dest = Path(out).absolute()
    ordinary_dir(dest.parent)
    # Publish in an exclusively created new local directory. Never overwrite.
    dest.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix=".build-", dir=dest) as t:
        t = Path(t)
        fat = t / "partition.img"
        with fat.open("xb") as stream:
            stream.truncate(SIZE-OFFSET)
        run("mkfs.fat", "-F", "32", "-s", "1", "-h", str(OFFSET//512), "-n", "DECKBRIDGE", str(fat))
        dirs = sorted({str(Path(k).parent) for k in payloads} |
                      {str(p) for k in payloads for p in Path(k).parents if str(p)!="."},
                      key=lambda d:(d.count("/"),d))
        for directory in dirs:
            run("mmd","-i",str(fat),"::/"+directory)
        for i,(name,data) in enumerate(payloads.items()):
            src=t/f"in-{i}"
            src.write_bytes(data)
            run("mcopy","-i",str(fat),str(src),"::/"+name)
            check=t/f"out-{i}"
            run("mcopy","-i",str(fat),"::/"+name,str(check))
            if check.read_bytes()!=data:
                raise ValueError("FAT readback differs")
        mbr=bytearray(512)
        struct.pack_into("<B3sB3sII",mbr,446,0,b"\xfe\xff\xff",0xef,
                         b"\xfe\xff\xff",OFFSET//512,(SIZE-OFFSET)//512)
        mbr[510:]=b"\x55\xaa"
        image=t/"boot.img"
        with image.open("xb") as stream:
            stream.write(mbr)
            stream.seek(OFFSET)
            with fat.open("rb") as part:
                shutil.copyfileobj(part,stream,1<<20)
            stream.flush()
            os.fsync(stream.fileno())
        raw=regular_bytes(image,SIZE)
        if len(raw)!=SIZE:
            raise ValueError("unexpected image length")
        manifest={"schema":1,"kind":"deckbridge_model_free_mbr_fat32",
                  "source_commit":receipt["source_commit"],"profile":receipt["profile"],
                  "image_bytes":SIZE,"image_sha256":digest(raw),
                  "files":{k:{"bytes":len(v),"sha256":digest(v)} for k,v in payloads.items()},
                  "boot_tested":False,"model_weights_included":False}
        os.link(image,dest/"boot.img")
        with (dest/"manifest.json").open("x") as stream:
            json.dump(manifest,stream,indent=2)
            stream.write("\n")
    return manifest

def approved_candidate(directory, approved_sha):
    if not HEX64.fullmatch(str(approved_sha)):
        raise ValueError("explicit locally approved image SHA-256 required")
    root=ordinary_dir(directory)
    manifest=parse_json(input_file(root,"manifest.json",65536))
    raw=input_file(root,"boot.img",SIZE)
    if (manifest.get("schema")!=1 or manifest.get("kind")!="deckbridge_model_free_mbr_fat32"
        or manifest.get("model_weights_included") is not False
        or manifest.get("image_bytes")!=SIZE or len(raw)!=SIZE
        or not HEX40.fullmatch(str(manifest.get("source_commit","")))
        or digest(raw)!=approved_sha or manifest.get("image_sha256")!=approved_sha
        or raw[510:512]!=b"\x55\xaa" or raw[450]!=0xef
        or struct.unpack_from("<II",raw,454)!=(OFFSET//512,(SIZE-OFFSET)//512)):
        raise ValueError("image or approval does not match")
    return manifest,raw
