"""DeckBridge CLI. Run from repo root: python3 -m deckbridge.host.cli ..."""
import argparse
import json
import os
from pathlib import Path
from . import ble, media
from .client import BridgeClient, KEYS
from .slots import SlotStore

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("ble-scan")
    b=sub.add_parser("ble-status");b.add_argument("device")
    sub.add_parser("status")
    s=sub.add_parser("snapshot");s.add_argument("--out",required=True,type=Path)
    t=sub.add_parser("tap");t.add_argument("key",choices=sorted(KEYS))
    sub.add_parser("disarm")
    sub.add_parser("boot-status")
    bs=sub.add_parser("boot-stage");bs.add_argument("--candidate",required=True);bs.add_argument("--approve-sha256",required=True)
    bs.add_argument("--automatic",action="store_true",help="use the bridge's enrolled exact-digest bootstrap")
    sub.add_parser("usb-preboot")
    sub.add_parser("usb-reply")
    sub.add_parser("gpu-info")
    perf=sub.add_parser("metrics");perf.add_argument("--request-id")
    sub.add_parser("chat-status")
    chat=sub.add_parser("chat");chat.add_argument("prompt");chat.add_argument("--timeout",type=int,default=120)
    bv=sub.add_parser("boot-verify")
    bv.add_argument("--candidate",required=True,type=Path)
    bv.add_argument("--approve-sha256",required=True)
    bv.add_argument("--after-link",type=int)
    bo=sub.add_parser("boot-observe",help="read-only approved Dev READY; no reboot nonce required")
    bo.add_argument("--candidate",required=True,type=Path)
    bo.add_argument("--approve-sha256",required=True)
    bo.add_argument("--sd-dev-config",required=True)
    bo.add_argument("--after-link",type=int)
    bo.add_argument("--expected-bridge-boot")
    br=sub.add_parser("boot-reboot")
    br.add_argument("--candidate",required=True,type=Path)
    br.add_argument("--approve-sha256",required=True)
    deploy=sub.add_parser("boot-deploy")
    deploy.add_argument("--candidate",required=True,type=Path)
    deploy.add_argument("--approve-sha256",required=True)
    deploy.add_argument("--timeout",type=int,default=360)
    for command in (bs,bv,br,deploy):
        command.add_argument("--sd-dev-config",help="explicit fixed-SD Dev Mode; enrolled test-card config snapshot")
    v=sub.add_parser("verify-uart");v.add_argument("--version",type=int,default=1);v.add_argument("--samples",type=int,default=10);v.add_argument("--timeout",type=int,default=30)
    u=sub.add_parser("uart-read");u.add_argument("--cursor",type=int,default=0);u.add_argument("--limit",type=int,default=512)
    i=sub.add_parser("build-image")
    i.add_argument("--runtime-zip",required=True);i.add_argument("--config-root",required=True);i.add_argument("--out",required=True)
    d=sub.add_parser("stage")
    d.add_argument("--candidate",required=True);d.add_argument("--approve-sha256",required=True)
    for cmd in ("sim-status","sim-stage","sim-activate","sim-confirm","sim-rollback"):
        x=sub.add_parser(cmd);x.add_argument("--state-dir",required=True)
        if cmd=="sim-stage":
            x.add_argument("--candidate",required=True);x.add_argument("--approve-sha256",required=True)
        if cmd in ("sim-activate","sim-rollback"):
            x.add_argument("--sim-detached",action="store_true");x.add_argument("--sim-confirm",action="store_true")
        if cmd=="sim-confirm":
            x.add_argument("--sim-observed",action="store_true")
    a=p.parse_args(argv)
    try:
        c=a.command
        if c=="ble-scan": result=ble.discover()
        elif c=="ble-status": result=ble.status(a.device)
        elif c=="build-image": result=media.build(a.runtime_zip,a.config_root,a.out)
        elif c.startswith("sim-"):
            store=SlotStore(a.state_dir)
            if c=="sim-status": result=store.status()
            elif c=="sim-stage": result=store.stage(a.candidate,a.approve_sha256)
            elif c=="sim-confirm": result=store.confirm_boot(sim_observed=a.sim_observed)
            elif c=="sim-activate": result=store.activate(sim_detached=a.sim_detached,sim_confirm=a.sim_confirm)
            else: result=store.rollback(sim_detached=a.sim_detached,sim_confirm=a.sim_confirm)
        else:
            client=BridgeClient.configured()
            if c=="status": result=client.status()
            elif c=="tap": result=client.tap(a.key)
            elif c=="disarm": result=client.disarm()
            elif c=="boot-status": result=client.boot_status()
            elif c=="boot-stage":
                options={"sd_dev_config":a.sd_dev_config} if a.sd_dev_config else {}
                if a.automatic: options["automatic"]=True
                result=client.boot_stage(a.candidate,a.approve_sha256,**options)
            elif c=="usb-preboot": result=client.usb_preboot()
            elif c=="usb-reply": result=client.usb_reply()
            elif c=="gpu-info": result=client.gpu_info()
            elif c=="metrics": result=client.metrics(a.request_id)
            elif c=="chat-status": result=client.chat_status()
            elif c=="chat": result=client.chat(a.prompt,timeout=a.timeout)
            elif c=="boot-verify":
                result=client.verify_boot_reply(a.candidate,a.approve_sha256,after_link=a.after_link,**({"sd_dev_config":a.sd_dev_config} if a.sd_dev_config else {}))
            elif c=="boot-observe":
                result=client.verify_boot_reply(a.candidate,a.approve_sha256,after_link=a.after_link,
                    expected_bridge_boot=a.expected_bridge_boot,sd_dev_config=a.sd_dev_config,observe_only=True)
            elif c=="boot-reboot":
                result=client.reboot_deck(a.candidate,a.approve_sha256,**({"sd_dev_config":a.sd_dev_config} if a.sd_dev_config else {}))
            elif c=="uart-read": result=client.uart_read(a.cursor,a.limit)
            elif c=="verify-uart":
                from .verify_uart import verify
                result=verify(client,a.version,a.samples,a.timeout)
            elif c=="boot-deploy": result=client.deploy(a.candidate,a.approve_sha256,timeout=a.timeout,**({"sd_dev_config":a.sd_dev_config} if a.sd_dev_config else {}))
            elif c=="stage": result=client.stage(a.candidate,a.approve_sha256)
            else:
                media.ordinary_dir(a.out.absolute().parent)
                data=client.snapshot()
                with a.out.open("xb") as stream: stream.write(data)
                result={"bytes":len(data),"saved":str(a.out)}
        print(json.dumps(result,indent=2))
        return 0
    except Exception as exc:
        # Do not emit server response bodies or credentials. Preserve error type.
        p.exit(2,f"DeckBridge stopped ({type(exc).__name__}): {exc}\n")
if __name__=="__main__":
    raise SystemExit(main())
