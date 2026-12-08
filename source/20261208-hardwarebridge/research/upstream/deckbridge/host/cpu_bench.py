"""Prepare and run an explicitly approved CPU sweep over the existing USB loop.

No raw devices, model copies or unattended retries. Each case boots the same
runtime pair and selected model with its own small approved capsule.
"""
import argparse
import http.client
import json
from pathlib import Path
import re
import time

from . import media,ram_media
from .client import BridgeClient,BridgeRestarted
from .cpu_profile import THREADS
from .release_loop import inspect
from .device_lease import serialized_operation

BOOT_JOB="0"*16

def prepare(package,config,out,index,compare_f16c=False):
    if compare_f16c and index!=4:raise ValueError("F16C comparison is for model 4")
    root=Path(out).absolute();media.ordinary_dir(root.parent);root.mkdir(mode=0o700)
    cases=[]
    for f16c in ((False,True) if compare_f16c else (False,)):
        for threads in THREADS:
            name=f"t{threads}-"+("f16c" if f16c else "software")
            meta=ram_media.build(package,config,root/name,model_index=index,allow_reboot=True,
                allow_metrics=True,cpu_threads=threads,q4_f16c=f16c)
            inspect(root/name,meta["image_sha256"])
            cases.append({"directory":name,"sha256":meta["image_sha256"]})
    plan={"schema":1,"kind":"deckai_cpu_sweep","cases":cases}
    with (root/"plan.json").open("x") as s:json.dump(plan,s,indent=2)
    return plan

def load_cases(directory,approved):
    root=media.ordinary_dir(directory)
    plan=media.parse_json(media.input_file(root,"plan.json",65536))
    cases=plan.get("cases")
    if plan.get("schema")!=1 or plan.get("kind")!="deckai_cpu_sweep" or not isinstance(cases,list) or len(cases) not in (4,8):
        raise ValueError("invalid CPU experiment plan")
    if not isinstance(approved,(list,tuple)) or len(approved)!=len(cases) or len(set(approved))!=len(cases):
        raise ValueError("supply each distinct approved image SHA in plan order")
    result=[];workload=None
    for row,sha in zip(cases,approved):
        name=row.get("directory","")
        if not re.fullmatch(r"t[1248]-(?:software|f16c)",name) or row.get("sha256")!=sha:
            raise ValueError("approval differs from CPU experiment plan")
        path=root/name
        meta,_=inspect(path,sha)
        profile=meta["cpu_profile"]
        expected=f't{profile["threads"]}-'+("f16c" if profile["q4_f16c"] else "software")
        if name!=expected:raise ValueError("experiment directory disagrees with capsule")
        identity=(meta["build_id"],meta["model_index"],meta["source_commit"],meta["profile"],profile["workload_sha256"])
        if workload is None:workload=identity
        if identity!=workload:raise ValueError("CPU experiment changed model, executable pair or workload")
        result.append((path,sha,meta))
    expected=[(n,mode) for mode in ((False,True) if len(result)==8 else (False,)) for n in THREADS]
    if [(m["cpu_profile"]["threads"],m["cpu_profile"]["q4_f16c"]) for _,_,m in result]!=expected:
        raise ValueError("CPU sweep must contain exact 1/2/4/8 cases")
    return result

def wait_boot(client,path,sha,old,timeout):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:return client.verify_boot_reply(path,sha,after_link=old["usb_link"],expected_bridge_boot=old["boot_id"])
        except BridgeRestarted:raise
        except (ValueError,OSError,http.client.HTTPException):time.sleep(1)
    raise TimeoutError("no fresh native boot; inspect bridge before retry")

def read_sample(client,proof,sha,meta,timeout=20):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:sample=client.metrics(BOOT_JOB)
        except (ValueError,OSError,http.client.HTTPException):
            time.sleep(.5);continue
        for key in ("boot_id","usb_link","build_id","model_index"):
            if sample.get(key)!=proof.get(key):
                raise ValueError("performance sample belongs to another boot")
        profile=meta["cpu_profile"]
        if (sample.get("cores")!=profile["threads"] or
            sample.get("q4_f16c_enabled") is not profile["q4_f16c"]):
            raise ValueError("native CPU count or F16C mode differs from requested case")
        state=client.boot_status()
        if state.get("boot_id")!=proof["boot_id"] or state.get("sha256")!=sha or state.get("state")!="exposed":
            raise ValueError("capsule changed during benchmark")
        return {**sample,"capsule_sha256":sha,"reply_sha256":media.digest(proof["reply"].encode("utf-8"))}
    raise TimeoutError("no matching native boot metrics")

@serialized_operation
def run(client,directory,approved,out,timeout=360):
    if type(timeout) is not int or not 10<=timeout<=1800:raise ValueError("invalid timeout")
    cases=load_cases(directory,approved)
    if client.status().get("capabilities",{}).get("deck_cpu_profile") is not True:
        raise ValueError("CPU profile firmware required")
    output=Path(out).absolute();media.ordinary_dir(output.parent)
    if output.suffix!=".json":raise ValueError("output must be a new JSON file")
    # Reserve report before any mutation. Preserve completed cases if a later
    # device operation fails; never replay an uncertain command.
    result={"status":"RUNNING","scope":"physical_device_requested","samples":[]}
    def save(stream):
        stream.seek(0);json.dump(result,stream,indent=2);stream.truncate();stream.flush()
    with output.open("x+",encoding="utf-8") as stream:
        save(stream)
        try:
            for path,sha,meta in cases:
                active=client.boot_status()
                if active.get("sha256")==sha:
                    old=client.verify_boot_reply(path,sha)
                    client.reboot_deck(path,sha)
                    proof=wait_boot(client,path,sha,old,timeout)
                else:
                    proof=client.deploy(path,sha,timeout=timeout,cpu_test=True)
                sample=read_sample(client,proof,sha,meta)
                result["samples"].append(sample);save(stream)
            baseline=result["samples"][0]
            comparable=all(all(s[k]==baseline[k] for k in ("prompt_tokens","generated_tokens","context_limit","reply_sha256")) for s in result["samples"])
            result["comparable_output"]=comparable
            if comparable and baseline["decode_tokens_per_second"]:
                for sample in result["samples"]:
                    sample["decode_speedup_vs_1t_software"]=sample["decode_tokens_per_second"]/baseline["decode_tokens_per_second"]
            result["status"]="PASS"
        except BaseException as exc:
            result.update(status="STOPPED",error_type=type(exc).__name__)
            raise
        finally:save(stream)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("prepare");a.add_argument("--runtime-zip",required=True);a.add_argument("--config-root",required=True)
    a.add_argument("--out",required=True);a.add_argument("--model-index",type=int,choices=range(1,5),required=True)
    a.add_argument("--compare-f16c",action="store_true")
    b=sub.add_parser("run");b.add_argument("--plan-dir",required=True);b.add_argument("--approve-sha256",action="append",required=True)
    b.add_argument("--out",required=True);b.add_argument("--timeout",type=int,default=360)
    x=p.parse_args()
    try:
        result=prepare(x.runtime_zip,x.config_root,x.out,x.model_index,x.compare_f16c) if x.cmd=="prepare" else run(BridgeClient.configured(),x.plan_dir,x.approve_sha256,x.out,x.timeout)
        print(json.dumps(result,indent=2))
    except (ValueError,OSError,RuntimeError,KeyError,http.client.HTTPException) as exc:p.exit(2,f"CPU experiment stopped: {exc}\n")
if __name__=="__main__":main()
