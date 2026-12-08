"""Resolve an address against the exact locally configured DeckAI runtime."""
import argparse
import hashlib
import io
import json
import os
import re
from . import media

HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")


def pair_id(loader, kernel):
    # Same formula as ram_media.build and release_loop.inspect.
    return hashlib.sha256(hashlib.sha256(loader).digest() +
                          hashlib.sha256(kernel).digest()).hexdigest()[:40]


def load_pair(package, expected_build):
    if not isinstance(expected_build, str) or not HEX40.fullmatch(expected_build):
        raise ValueError("exact native build ID required")
    receipt, files = media.runtime_payloads(package)
    loader, kernel = (files[name] for name in media.RUNTIME)
    if pair_id(loader, kernel) != expected_build:
        raise ValueError("runtime pair does not match native build ID")
    return receipt, kernel


def elf_file(kernel):
    from elftools.elf.elffile import ELFFile
    elf = ELFFile(io.BytesIO(kernel))
    if (elf.elfclass != 64 or not elf.little_endian or
            elf.header["e_machine"] != "EM_X86_64" or elf.header["e_type"] != "ET_EXEC"):
        raise ValueError("expected fixed-address executable x86-64 ELF")
    return elf


def executable_section(elf, address):
    for index, section in enumerate(elf.iter_sections()):
        start, size = section["sh_addr"], section["sh_size"]
        if section["sh_flags"] & 4 and start <= address < start + size:
            return index
    return None


def labels(elf):
    for table in elf.iter_sections():
        if table["sh_type"] != "SHT_SYMTAB":
            continue
        for s in table.iter_symbols():
            index = s["st_shndx"]
            if (not s.name or s["st_info"]["type"] not in ("STT_FUNC", "STT_NOTYPE")
                    or type(index) is not int or not 0 <= index < elf.num_sections()):
                continue
            sec = elf.get_section(index)
            if sec["sh_flags"] & 4 and sec["sh_addr"] <= s["st_value"] < sec["sh_addr"] + sec["sh_size"]:
                yield s


def executable_bytes(kernel, address, count=16):
    if type(address) is not int or type(count) is not int or not 1 <= count <= 64:
        raise ValueError("invalid executable prefix request")
    for seg in elf_file(kernel).iter_segments():
        base, size = seg["p_vaddr"], seg["p_filesz"]
        if (seg["p_type"] == "PT_LOAD" and seg["p_flags"] & 1
                and base <= address and address + count <= base + size):
            offset = seg["p_offset"] + address - base
            data = kernel[offset:offset+count]
            if len(data) != count:
                raise ValueError("truncated executable segment")
            return data
    raise ValueError("address outside file-backed executable segment")


def symbol_address(kernel, name):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_.$][A-Za-z0-9_.$]{0,127}", name):
        raise ValueError("invalid exact symbol name")
    values = {s["st_value"] for s in labels(elf_file(kernel)) if s.name == name}
    if len(values) != 1:
        raise ValueError("missing or ambiguous executable symbol")
    return values.pop()


def resolve(kernel, address):
    if type(address) is not int or not 0 <= address < 2**64:
        raise ValueError("invalid address")
    elf = elf_file(kernel)
    section = executable_section(elf, address)
    if section is None:
        return {"address": hex(address), "state": "outside_executable_sections"}
    executable_bytes(kernel, address, 1)
    candidates = [s for s in labels(elf)
                  if s["st_shndx"] == section and s["st_value"] <= address]
    if not candidates:
        return {"address": hex(address), "state": "no_symbol"}
    chosen = max(candidates, key=lambda s: (s["st_value"],
                 s["st_info"]["type"] == "STT_FUNC", s["st_size"], s.name))
    offset = address - chosen["st_value"]
    size = chosen["st_size"]
    return {"address": hex(address), "symbol": chosen.name,
            "symbol_address": hex(chosen["st_value"]), "offset": offset,
            "section": elf.get_section(section).name,
            "state": "within_sized_symbol" if size and offset < size else "nearest_label",
            "source_line": None,
            "note": "Fixed-address ELF lookup; nearest label is not a proven call stack."}


def parse_address(value):
    if not isinstance(value, str) or not re.fullmatch(r"0x[0-9a-fA-F]{1,16}", value):
        raise ValueError("address must be 0x followed by 1..16 hex digits")
    return int(value, 16)


def runtime_symbol(package, build_id, address):
    receipt, kernel = load_pair(package, build_id)
    return {"build_id": build_id, "source_commit": receipt["source_commit"],
            "kernel_sha256": hashlib.sha256(kernel).hexdigest(),
            **resolve(kernel, parse_address(address))}


def configured(address, build_id):
    package = os.environ.get("DECKBRIDGE_DEBUG_RUNTIME_ZIP")
    if not package:
        raise ValueError("operator must configure DECKBRIDGE_DEBUG_RUNTIME_ZIP")
    return runtime_symbol(package, build_id, address)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runtime-zip", required=True)
    p.add_argument("--build-id", required=True)
    p.add_argument("--address", required=True)
    a = p.parse_args()
    print(json.dumps(runtime_symbol(a.runtime_zip, a.build_id, a.address), indent=2))
