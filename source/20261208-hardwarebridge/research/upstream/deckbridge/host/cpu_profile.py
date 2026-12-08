"""Small, deterministic CPU experiment configuration (host only).

Preserve raw kernel key=value tokens. Reject ambiguous quoting/duplicates
rather than relying on shell semantics that the NASM parser does not share.
"""
import hashlib
import json
import re

THREADS=(1,2,4,8)
TOKEN=re.compile(rb"""([a-zA-Z_][a-zA-Z_0-9]*)=(?:"([^"\\\r\n]*)"|'([^'\\\r\n]*)'|([^ \t\r\n"'\\]+))""")

def parse(raw):
    if not isinstance(raw,bytes) or any(ch<32 and ch not in (9,10,13) or ch>126 for ch in raw):
        raise ValueError("CPU test requires printable ASCII configuration")
    data=raw.strip();pos=0;out={}
    while pos<len(data):
        m=TOKEN.match(data,pos)
        if not m or (m.end()<len(data) and data[m.end()] not in (32,9)):
            raise ValueError("ambiguous kernel command line")
        key=m[1].decode("ascii")
        if key in out:raise ValueError("duplicate kernel option: "+key)
        out[key]=(m[0],next(v for v in m.groups()[1:] if v is not None))
        pos=m.end()
        while pos<len(data) and data[pos] in (32,9):pos+=1
    return out

def check_options(opts):
    if not opts.get("prompt",(None,b""))[1].strip():
        raise ValueError("CPU test requires one fixed nonempty prompt")
    if opts.get("shutdown",(None,b"0"))[1]!=b"0":
        raise ValueError("CPU test requires shutdown=0")
    if opts.get("temp",(None,b"0"))[1] not in (b"0",b"0.0"):
        raise ValueError("CPU test requires greedy sampling")
    for key in ("max_tokens","ctx"):
        val=opts.get(key,(None,b""))[1]
        if not re.fullmatch(rb"[1-9][0-9]{0,5}",val):
            raise ValueError("CPU test requires explicit positive "+key)
    if int(opts["max_tokens"][1])>int(opts["ctx"][1]):
        raise ValueError("max_tokens exceeds context limit")

def requested(threads,f16c,index):
    if type(threads) is not int or threads not in THREADS or type(f16c) is not bool:
        raise ValueError("CPU test requires 1/2/4/8 threads and a boolean F16C mode")
    if f16c and index!=4:raise ValueError("Q4 F16C experiment requires model 4")

def configure(raw,threads,f16c,index):
    requested(threads,f16c,index)
    opts=parse(raw);check_options(opts)
    tokens=[v[0] for k,v in opts.items() if k not in ("threads","q4_f16c")]
    tokens.extend((f"threads={threads}".encode("ascii"),f"q4_f16c={int(f16c)}".encode("ascii")))
    return b" ".join(tokens)

def describe(raw,index,catalog,selector):
    if len(raw)>1023:raise ValueError("CPU test exceeds native cmdline buffer")
    opts=parse(raw);check_options(opts)
    v=lambda k:opts.get(k,(None,None))[1]
    if v("threads") not in (b"1",b"2",b"4",b"8") or v("q4_f16c") not in (b"0",b"1"):
        raise ValueError("missing CPU test options")
    threads=int(v("threads"));f16c=v("q4_f16c")==b"1"
    requested(threads,f16c,index)
    if v("deck_metrics")!=b"1" or v("deck_reboot")!=b"1":
        raise ValueError("CPU test requires metrics and idle reboot")
    # Include the actual selected catalogue, store identity and all remaining
    # command options in the workload fingerprint, not just prompt text.
    fixed={k:val[1].decode("ascii") for k,val in opts.items() if k not in ("threads","q4_f16c")}
    payload={"model_index":index,"catalog_sha256":hashlib.sha256(catalog).hexdigest(),
             "store_sha256":hashlib.sha256(selector).hexdigest(),"options":fixed}
    fingerprint=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return {"threads":threads,"q4_f16c":f16c,"workload_sha256":fingerprint}
