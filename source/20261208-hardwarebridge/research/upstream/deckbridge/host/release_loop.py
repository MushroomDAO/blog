"""Persistent host release controller for the tested direct-USB DeckAI loop.
No raw disks, target filesystem writes, background retries or unapproved images.
"""
import argparse
from contextlib import contextmanager, closing
from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import subprocess
import sys
import tempfile
import uuid

from . import media, ram_media
from .client import BridgeClient
from select_model import read_catalog, select_model

ROOT=media.ROOT

def now():
    return datetime.now(timezone.utc).isoformat()

def inspect(directory,sha):
    """Check actual files in the approved 4 MiB disk, not just its manifest."""
    meta,raw=ram_media.approved(directory,sha)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp).resolve()
        disk=p/"boot.img";disk.write_bytes(raw)
        def extract(name,limit):
            dst=p/Path(name).name
            # Windows mtools interprets drive-letter output paths as DOS drives.
            media.run("mcopy","-i",disk.name+"@@1048576","::/"+name,dst.name,cwd=p)
            data=media.regular_bytes(dst,limit)
            expected=meta["files"][name]
            if expected!={"bytes":len(data),"sha256":media.digest(data)}:
                raise ValueError("capsule file hash/size mismatch")
            return data
        pair=[extract(name,ram_media.SIZE) for name in media.RUNTIME]
        build=hashlib.sha256(b"".join(hashlib.sha256(x).digest() for x in pair)).hexdigest()[:40]
        if meta.get("build_id")!=build:
            raise ValueError("capsule build ID does not match executable pair")
        catalog_bytes=extract("LLM/CATALOG.BIN",4096)
        _,_,catalog,_=read_catalog(p/"CATALOG.BIN")
        index=ram_media.expected_model(meta)
        model_id=ram_media.MODEL_IDS[index-1]
        if catalog["default"]!=index-1 or len(catalog["models"])<index or catalog["models"][index-1]["id"]!=model_id:
            raise ValueError("approved model does not match the actual catalogue default")
        cmd=extract("LLM/"+model_id+"/CMDLINE.TXT",4096)
        tokens=shlex.split(cmd.decode("ascii"))
        for key,expected in (("build_id",build),("deck_reboot","1")):
            if [x for x in tokens if x.startswith(key+"=")]!=[key+"="+expected]:
                raise ValueError("capsule does not opt into versioned idle reboot")
        if any(x!="shutdown=0" for x in tokens if x.startswith("shutdown=")):
            raise ValueError("deployment model must remain at idle console")
        store=meta.get("model_store")
        if store=="deck_microsd_fat":
            marker=extract("LLM/STORE.ID",16)
            if len(marker)!=16 or not any(marker):raise ValueError("invalid model card marker")
            selector=marker
        elif store=="ssd_ext4":
            cfg=extract("LLM/EXT4.CFG",256)
            if len(cfg)!=256 or cfg[:8]!=b"DEXT4V01":raise ValueError("invalid SSD selector")
            selector=cfg
        else:raise ValueError("unsupported model store")
        if "cpu_profile" in meta:
            from .cpu_profile import describe
            if describe(cmd,index,catalog_bytes,selector)!=meta["cpu_profile"]:
                raise ValueError("CPU experiment manifest does not match capsule")
            if meta["cpu_profile"]["q4_f16c"] and meta.get("profile")!="avx2":
                raise ValueError("F16C requires AVX2 runtime")
    return meta,raw

def prepare(*args, **kwargs):
    """Target-specific compiler and QEMU gate live in the target project."""
    raise ValueError("Build and boot-test the compatible target in its own project; use tools/package_runtime.py and ram_media build. No automatic target build is bundled.")

from .device_lease import DeviceBusy, device_lease, serialized_journal


def capsule_summary(meta):
    model_index = ram_media.expected_model(meta)
    model_id = ram_media.MODEL_IDS[model_index - 1]
    selector = "LLM/STORE.ID" if meta["model_store"] == "deck_microsd_fat" else "LLM/EXT4.CFG"
    checked = (*media.RUNTIME, "LLM/CATALOG.BIN", selector, f"LLM/{model_id}/CMDLINE.TXT")
    return {
        "sha256": meta["image_sha256"],
        "build_id": meta["build_id"],
        "source_commit": meta["source_commit"],
        "model_index": model_index,
        "model_store": meta["model_store"],
        "files": {name: meta["files"][name] for name in checked},
    }


def acceptance_capsule(meta):
    if ram_media.expected_model(meta) != 2 or meta["model_store"] != "deck_microsd_fat":
        raise ValueError("warm acceptance requires default model 2 on the existing microSD store")


def plan_acceptance(directory, sha):
    meta, _ = inspect(directory, sha)
    acceptance_capsule(meta)
    return {"status": "PLANNED", "candidate": capsule_summary(meta), "hardware_mutated": False}


def probe(client):
    """Observe the paired bridge and available native evidence using GET only."""
    result = {"status": "UNKNOWN", "observed_at": now(), "device_pin": client.pin,
              "bridge": None, "capsule": None, "native": None, "unavailable": []}
    try:
        status = client.status()
    except (ValueError, OSError, http.client.HTTPException) as exc:
        result["unavailable"].append({"source": "bridge", "error_type": type(exc).__name__})
        return result
    result["bridge"] = {key: status.get(key) for key in
                        ("firmware_version", "protocol", "boot_id", "usb_mounted", "usb_suspended")}
    try:
        capsule = client.boot_status()
        if capsule["boot_id"] != status.get("boot_id"):
            raise ValueError("bridge restarted during probe")
        result["capsule"] = {key: capsule.get(key) for key in
                             ("state", "sha256", "build_id", "source_commit", "volatile")}
    except (ValueError, OSError, http.client.HTTPException) as exc:
        result["unavailable"].append({"source": "capsule", "error_type": type(exc).__name__})
        return result
    if capsule["state"] != "exposed":
        result["unavailable"].append({"source": "native", "reason": "CAPSULE_NOT_EXPOSED"})
        return result
    try:
        build = capsule.get("build_id")
        if not isinstance(build, str) or not media.HEX40.fullmatch(build):
            raise ValueError("no build ID for the exposed capsule")
        reply = client.usb_reply(expected_build_id=build)
        if (reply["boot_id"] != capsule["boot_id"] or type(reply.get("usb_link")) is not int
                or not reply["reply"].strip() or client.boot_status() != capsule):
            raise ValueError("bridge or capsule changed during probe")
        result["native"] = {key: reply[key] for key in ("build_id", "usb_link", "model_index")}
        result["status"] = "OBSERVED"
    except (ValueError, OSError, http.client.HTTPException) as exc:
        result["unavailable"].append({"source": "native", "error_type": type(exc).__name__})
    return result


class Journal:
    """Single local operator journal; SQLite commits intent before network mutation.
    Images are retained as exact blobs so recovery never depends on a mutable path.
    """
    def __init__(self,directory):
        self.root=media.ordinary_dir(directory)
        self.path=self.root/"releases.sqlite"
        if self.path.is_symlink() or (self.path.exists() and not self.path.is_file()):
            raise ValueError("unsafe release database path")
        with self.tx() as db:
            db.execute("CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS images(sha TEXT PRIMARY KEY, meta TEXT NOT NULL, data BLOB NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, at TEXT NOT NULL, event TEXT NOT NULL, data TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS acceptance_jobs(id TEXT PRIMARY KEY, receipt TEXT NOT NULL)")
            db.execute("INSERT OR IGNORE INTO state VALUES(1,?)",(json.dumps(
                {"current":None,"previous":None,"pending":None,"device_pin":None}),))
    @contextmanager
    def tx(self):
        with closing(sqlite3.connect(self.path,timeout=5)) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            try:
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise
    @staticmethod
    def load(db):
        return json.loads(db.execute("SELECT value FROM state WHERE id=1").fetchone()[0])
    @staticmethod
    def save(db,s):
        db.execute("UPDATE state SET value=? WHERE id=1",(json.dumps(s),))
    @staticmethod
    def event(db,name,data):
        db.execute("INSERT INTO events(at,event,data) VALUES(?,?,?)",(now(),name,json.dumps(data)))
    def status(self):
        with self.tx() as db:
            return {"mode":"HOST_RELEASE_JOURNAL",**self.load(db),
                    "retained_images":db.execute("SELECT count(*) FROM images").fetchone()[0],
                    "events": [{"at":r[0],"event":r[1],"data":json.loads(r[2])} for r in
                        db.execute("SELECT at,event,data FROM events ORDER BY seq DESC LIMIT 20")]}
    @staticmethod
    def archive(db,meta,raw):
        sha=meta["image_sha256"]
        old=db.execute("SELECT meta,data FROM images WHERE sha=?",(sha,)).fetchone()
        if old:
            if json.loads(old[0])!=meta or old[1]!=raw:raise ValueError("conflicting archived image")
        else:db.execute("INSERT INTO images VALUES(?,?,?)",(sha,json.dumps(meta),raw))
    @contextmanager
    def candidate(self,sha):
        with self.tx() as db:
            row=db.execute("SELECT meta,data FROM images WHERE sha=?",(sha,)).fetchone()
        if not row:raise ValueError("approved image not retained locally")
        meta,raw=json.loads(row[0]),row[1]
        if len(raw)!=ram_media.SIZE or media.digest(raw)!=sha:raise ValueError("archived capsule corrupt")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp).resolve()
            (p/"manifest.json").write_text(json.dumps(meta))
            (p/"boot.img").write_bytes(raw)
            yield p
    @staticmethod
    def proof(reply,sha,meta):
        link=reply.get("usb_link");boot=reply.get("boot_id");text=reply.get("reply")
        if (reply.get("deck_boot_verified") is not True or reply.get("capsule_sha256")!=sha or
            reply.get("build_id")!=meta["build_id"] or not isinstance(boot,str) or
            not re.fullmatch(r"[0-9a-f]{16}",boot) or type(link) is not int or not 0<=link<2**32 or
            reply.get("model_index")!=ram_media.expected_model(meta) or not isinstance(text,str) or not text.strip()):
            raise ValueError("no complete version-matched native reply")
        return {"sha256":sha,"build_id":meta["build_id"],"source_commit":meta["source_commit"],
                "boot_id":boot,"usb_link":link,"model_index":reply["model_index"],
                "reply_sha256":media.digest(text.encode("utf-8")),"observed_at":now()}
    @staticmethod
    def baseline(proof):
        return {k:proof[k] for k in ("sha256","build_id","boot_id","usb_link")}
    @staticmethod
    def pin(s,client):
        if s["device_pin"]!=client.pin:raise ValueError("configured bridge differs from enrolled device")
    @serialized_journal
    def adopt(self,client,directory,sha,*,recovery=False):
        """Initial enrollment; after power loss explicitly re-enroll a verified capsule."""
        meta,raw=inspect(directory,sha)
        with self.tx() as db:
            s=self.load(db)
            if s["current"] and not recovery:raise ValueError("journal already enrolled")
            if s["device_pin"] is not None:self.pin(s,client)
            reply=client.verify_boot_reply(directory,sha)
            proof=self.proof(reply,sha,meta)
            if not s["current"] and recovery:raise ValueError("no prior session to recover")
            if s["current"] and recovery:
                if proof["boot_id"]==s["current"]["boot_id"]:
                    raise ValueError("same bridge boot: reconcile first; do not clear an ambiguous activation")
                allowed={s["current"]["sha256"]}
                if s["previous"]:allowed.add(s["previous"]["sha256"])
                if s["pending"]:allowed.add(s["pending"]["sha256"])
                if sha not in allowed:raise ValueError("recover only an enrolled or pending approved image")
                job_id = (s["pending"] or {}).get("job_id")
                if job_id:
                    receipt = self._receipt(db, job_id)
                    receipt.update(next_action="NEEDS_OPERATOR",
                                   reason="explicit recovery superseded the unverified intent")
                    db.execute("UPDATE acceptance_jobs SET receipt=? WHERE id=?",
                               (json.dumps(receipt), job_id))
            self.archive(db,meta,raw)
            if s["current"] and sha!=s["current"]["sha256"]:s["previous"]=s["current"]
            s.update(current=proof,pending=None,device_pin=client.pin)
            self.save(db,s);self.event(db,"RECOVERY_ADOPT" if recovery else "ADOPT",proof)
        return self.status()
    @serialized_journal
    def refresh(self,client):
        """Renew the baseline for a normal reboot of the already verified build."""
        with self.tx() as db:
            s=self.load(db);self.pin(s,client)
            if not s["current"] or s["pending"]:raise ValueError("no settled release to refresh")
            old=s["current"]
        with self.candidate(old["sha256"]) as p:
            meta,_=ram_media.approved(p,old["sha256"])
            reply=client.verify_boot_reply(p,old["sha256"],expected_bridge_boot=old["boot_id"])
        proof=self.proof(reply,old["sha256"],meta)
        delta=(proof["usb_link"]-old["usb_link"])%2**32
        if proof["boot_id"]!=old["boot_id"] or delta>=2**31:
            raise ValueError("unexpected boot or stale link; recover explicitly")
        with self.tx() as db:
            s=self.load(db);self.pin(s,client)
            if s["pending"] or s["current"]!=old:raise ValueError("journal changed during refresh")
            s["current"]=proof;self.save(db,s);self.event(db,"REFRESH",proof)
        return self.status()
    def export(self,sha,out):
        """Recover exact retained bytes into a new operator-selected directory."""
        if not media.HEX64.fullmatch(str(sha)):raise ValueError("exact archived SHA required")
        dest=Path(out).absolute()
        media.ordinary_dir(dest.parent)
        with self.candidate(sha) as p:
            meta,raw=inspect(p,sha)
            dest.mkdir(mode=0o700)
            (dest/"boot.img").write_bytes(raw)
            with (dest/"manifest.json").open("x") as stream:json.dump(meta,stream,indent=2)
        return {"sha256":sha,"candidate":str(dest),"hardware_mutated":False}
    def verify_archive(self, sha=None):
        state = self.status()
        current = state["current"]
        if sha is None:
            if not current:
                raise ValueError("no enrolled baseline; supply an exact retained SHA")
            sha = current["sha256"]
        with self.candidate(sha) as directory:
            meta, _ = inspect(directory, sha)
        return {"status": "ARCHIVE_VERIFIED", "capsule": capsule_summary(meta),
                "device_pin": state["device_pin"],
                "recorded_current": current, "recorded_previous": state["previous"],
                "pending": state["pending"]}

    @staticmethod
    def _acceptance_id(job_id):
        if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", job_id):
            raise ValueError("invalid acceptance job ID")

    @staticmethod
    def _receipt(db, job_id):
        row = db.execute("SELECT receipt FROM acceptance_jobs WHERE id=?", (job_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def acceptance_result(self, job_id):
        self._acceptance_id(job_id)
        with self.tx() as db:
            return self._receipt(db, job_id)

    def accept(self, client, job_id, sha, directory=None, *, timeout=360, allow_warm_reboot=False):
        """Run one locally approved trial, or return the existing receipt for that job ID."""
        self._acceptance_id(job_id)
        rollback = directory is None
        request = {"device_pin": client.pin, "sha256": sha, "timeout": timeout,
                   "operation": "rollback" if rollback else "deploy"}
        receipt = {"job_id": job_id, "request": request}
        try:
            if not isinstance(sha, str) or not media.HEX64.fullmatch(sha):
                raise ValueError("exact approved capsule SHA-256 required")
            if type(timeout) is not int or not 10 <= timeout <= 1800:
                raise ValueError("invalid verification timeout")
            with device_lease(client.pin):
                try:
                    return self._accept_locked(client, receipt, directory, allow_warm_reboot)
                except Exception:
                    stored = self.acceptance_result(job_id)
                    if stored and stored["request"] == request:
                        return stored
                    raise
        except DeviceBusy:
            return {**receipt, "status": "UNKNOWN", "next_action": "DEVICE_BUSY"}
        except (ValueError, OSError) as exc:
            return {**receipt, "status": "FAIL", "reason": str(exc)}

    def _accept_locked(self, client, receipt, directory, allow_warm_reboot):
        request = receipt["request"]
        sha = request["sha256"]
        rollback = request["operation"] == "rollback"
        with self.tx() as db:
            state = self.load(db)
            existing = self._receipt(db, receipt["job_id"])
        if existing:
            if existing["request"] != request:
                raise ValueError("job ID is already bound to a different request")
            return existing
        if allow_warm_reboot is not True:
            return {**receipt, "status": "UNKNOWN", "next_action": "NEEDS_OPERATOR",
                    "reason": "local warm reboot approval required"}
        if state["pending"] or not state["current"]:
            return {**receipt, "status": "UNKNOWN", "next_action": "NEEDS_OPERATOR",
                    "reason": "settled enrolled baseline required"}
        self.pin(state, client)
        old = state["current"]
        if rollback:
            if not state["previous"] or state["previous"]["sha256"] != sha:
                raise ValueError("rollback requires the exact previous verified capsule")
            with self.candidate(sha) as previous:
                meta, raw = inspect(previous, sha)
        else:
            meta, raw = inspect(directory, sha)
        acceptance_capsule(meta)
        if meta["build_id"] == old["build_id"]:
            raise ValueError("acceptance requires a distinct executable pair")
        with self.candidate(old["sha256"]) as baseline:
            baseline_meta, _ = inspect(baseline, old["sha256"])
            acceptance_capsule(baseline_meta)
            if meta["files"]["LLM/STORE.ID"] != baseline_meta["files"]["LLM/STORE.ID"]:
                raise ValueError("candidate must use the enrolled microSD model-store marker")
            try:
                reply = client.verify_boot_reply(baseline, old["sha256"],
                                                 expected_bridge_boot=old["boot_id"])
                proof = self.proof(reply, old["sha256"], baseline_meta)
                if self.baseline(proof) != self.baseline(old):
                    raise ValueError("baseline link changed; verify and refresh")
                BridgeClient.reboot_headers(reply, old["sha256"])
            except (ValueError, OSError, http.client.HTTPException) as exc:
                return {**receipt, "status": "UNKNOWN", "next_action": "NEEDS_OPERATOR",
                        "reason": "baseline or responsive reboot unavailable",
                        "error_type": type(exc).__name__}
        self._deploy(client, meta, raw, timeout=request["timeout"], rollback=rollback,
                     acceptance=receipt)
        return self.acceptance_result(receipt["job_id"])

    def _complete(self,txid,proof):
        with self.tx() as db:
            s=self.load(db);pending=s["pending"]
            if not pending or pending["id"]!=txid:
                # Another read-only observer may have settled the exact intent.
                prior=db.execute("SELECT data FROM events WHERE event='VERIFIED' ORDER BY seq DESC LIMIT 1").fetchone()
                if not prior or json.loads(prior[0]).get("intent_id")!=txid:
                    raise ValueError("journal intent changed")
                recorded=json.loads(prior[0])
                if any(recorded.get(k)!=proof.get(k) for k in ("sha256","build_id","boot_id","usb_link","reply_sha256")):
                    raise ValueError("concurrent verification disagrees")
                return {"mode":"HOST_RELEASE_JOURNAL",**s,"concurrently_verified":True}
            old=s["current"]
            if (proof["sha256"]!=pending["sha256"] or proof["boot_id"]!=old["boot_id"] or
                    not 0<(proof["usb_link"]-old["usb_link"])%2**32<2**31):
                raise ValueError("fresh reply does not match deployment intent")
            s.update(current=proof,previous=old,pending=None)
            self.save(db,s);self.event(db,"VERIFIED",{**proof,"intent_id":txid})
            if job_id := pending.get("job_id"):
                receipt = self._receipt(db, job_id)
                receipt.update(status="PASS", evidence=proof, completed_at=now())
                receipt.pop("next_action", None)
                receipt.pop("error_type", None)
                db.execute("UPDATE acceptance_jobs SET receipt=? WHERE id=?", (json.dumps(receipt), job_id))
        return self.status()
    @serialized_journal
    def deploy(self,client,directory,sha,*,timeout=360,rollback=False):
        if type(timeout) is not int or not 10<=timeout<=1800:raise ValueError("invalid timeout")
        meta,raw=inspect(directory,sha)
        return self._deploy(client, meta, raw, timeout=timeout, rollback=rollback)

    def _deploy(self, client, meta, raw, *, timeout, rollback, acceptance=None):
        sha = meta["image_sha256"]
        with self.tx() as db:
            s=self.load(db)
            if not s["current"] or s["pending"]:raise ValueError("enroll current release or reconcile pending intent first")
            self.pin(s,client)
            old=s["current"]
            if sha==old["sha256"] or (meta["build_id"]==old["build_id"] and
                    ram_media.expected_model(meta)==old["model_index"]):
                raise ValueError("requires a distinct executable pair or model")
            if rollback and (not s["previous"] or s["previous"]["sha256"]!=sha):
                raise ValueError("rollback must target recorded previous verified image")
            self.archive(db,meta,raw)
            txid=uuid.uuid4().hex
            s["pending"]={"id":txid,"sha256":sha,"build_id":meta["build_id"],
                "source_commit":meta["source_commit"],"started_at":now(),"rollback":rollback}
            if acceptance:
                job_id = acceptance["job_id"]
                s["pending"]["job_id"] = job_id
                receipt = {**acceptance, "status": "UNKNOWN", "next_action": "RECONCILE_READ_ONLY",
                           "intent_id": txid, "started_at": s["pending"]["started_at"],
                           "baseline": old, "candidate": capsule_summary(meta)}
                db.execute("INSERT INTO acceptance_jobs VALUES(?,?)", (job_id, json.dumps(receipt)))
            self.save(db,s);self.event(db,"INTENT",s["pending"])
        # From here any exception is ambiguous. Never clear or replay automatically.
        try:
            with self.candidate(sha) as staged:
                reply=client.deploy(staged,sha,timeout=timeout,expected_active=self.baseline(old))
            return self._complete(txid,self.proof(reply,sha,meta))
        except Exception as exc:
            with self.tx() as db:self.event(db,"STOPPED",{"id":txid,"error_type":type(exc).__name__})
            raise
    def reconcile(self,client,*,job_id=None):
        with self.tx() as db:
            s=self.load(db);self.pin(s,client)
            if job_id is not None:
                self._acceptance_id(job_id)
                receipt = self._receipt(db, job_id)
                if receipt is None:
                    raise ValueError("no durable intent for this job ID")
                if receipt["status"] == "PASS" or (s["pending"] or {}).get("job_id") != job_id:
                    return receipt
        if not s["pending"]:raise ValueError("no pending deployment")
        pending=s["pending"];old=s["current"];sha=pending["sha256"]
        try:
            with self.candidate(sha) as p:
                meta,_=ram_media.approved(p,sha)
                reply=client.verify_boot_reply(p,sha,after_link=old["usb_link"],
                                               expected_bridge_boot=old["boot_id"])
            result = self._complete(pending["id"],self.proof(reply,sha,meta))
        except (ValueError, OSError, http.client.HTTPException) as exc:
            if job_id is None:
                raise
            with self.tx() as db:
                receipt = self._receipt(db, job_id)
                if receipt["status"] != "PASS":
                    receipt.update(next_action="NEEDS_OPERATOR", error_type=type(exc).__name__)
                    db.execute("UPDATE acceptance_jobs SET receipt=? WHERE id=?",
                               (json.dumps(receipt), job_id))
            return receipt
        return result if job_id is None else self.acceptance_result(job_id)
    @serialized_journal
    def rollback(self,client,approved_sha,*,timeout=360):
        s=self.status()
        if not s["previous"] or s["previous"]["sha256"]!=approved_sha or s["pending"]:
            raise ValueError("no explicitly approved previous verified release")
        with self.candidate(approved_sha) as p:
            return self.deploy(client,p,approved_sha,timeout=timeout,rollback=True)

def configured_journal():
    value=os.environ.get("DECKBRIDGE_RELEASE_DIR")
    if not value:raise ValueError("set DECKBRIDGE_RELEASE_DIR to the private local journal")
    return Journal(value)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("prepare");a.add_argument("--out",required=True)
    a.add_argument("--profile",choices=("avx2","sse2"),default="avx2")
    a.add_argument("--model-index",type=int,choices=range(1,5),default=2)
    a.add_argument("--allow-chat",action="store_true")
    a.add_argument("--allow-metrics",action="store_true")
    g=a.add_mutually_exclusive_group(required=True);g.add_argument("--config-root");g.add_argument("--fixture-only",action="store_true")
    sub.add_parser("probe", help="observe the paired device using GET only")
    plan=sub.add_parser("accept-plan", help="inspect a model-2 candidate offline")
    plan.add_argument("--candidate", required=True)
    plan.add_argument("--approve-sha256", required=True)
    baseline=sub.add_parser("baseline", help="verify a capsule in the host archive")
    baseline.add_argument("--state-dir", required=True)
    baseline.add_argument("--sha256")
    result_parser=sub.add_parser("accept-result", help="read a durable acceptance receipt offline")
    result_parser.add_argument("--state-dir", required=True)
    result_parser.add_argument("--job-id", required=True)
    accept=sub.add_parser("accept", help="run one locally approved warm deployment or rollback")
    accept.add_argument("--state-dir", required=True)
    accept.add_argument("--job-id", required=True)
    accept.add_argument("--approve-sha256", required=True)
    operation=accept.add_mutually_exclusive_group(required=True)
    operation.add_argument("--candidate")
    operation.add_argument("--rollback", action="store_true")
    accept.add_argument("--timeout", type=int, default=360)
    accept.add_argument("--allow-warm-reboot", action="store_true")
    for name in ("status","adopt","deploy","reconcile","rollback","recover","refresh","export"):
        a=sub.add_parser(name);a.add_argument("--state-dir",required=True)
        if name in ("adopt","deploy","recover"):a.add_argument("--candidate",required=True)
        if name in ("adopt","deploy","rollback","recover","export"):a.add_argument("--approve-sha256",required=True)
        if name=="export":a.add_argument("--out",required=True)
        if name in ("deploy","rollback"):a.add_argument("--timeout",type=int,default=360)
        if name == "reconcile":a.add_argument("--job-id")
    a=p.parse_args(argv)
    try:
        if a.command=="prepare":result=prepare(a.out,a.profile,a.config_root,a.fixture_only,a.model_index,a.allow_chat,a.allow_metrics)
        elif a.command == "accept-plan":
            result = plan_acceptance(a.candidate, a.approve_sha256)
        elif a.command == "probe":
            try:
                result = probe(BridgeClient.configured())
            except (ValueError, OSError) as exc:
                result = {"status": "UNKNOWN", "next_action": "NEEDS_OPERATOR",
                          "reason": "paired bridge configuration unavailable", "error_type": type(exc).__name__}
        else:
            j=Journal(a.state_dir)
            if a.command=="status":result=j.status()
            elif a.command=="export":result=j.export(a.approve_sha256,a.out)
            elif a.command=="baseline":result=j.verify_archive(a.sha256)
            elif a.command=="accept-result":
                result = j.acceptance_result(a.job_id) or {
                    "job_id": a.job_id, "status": "UNKNOWN", "reason": "no durable intent for this job ID"}
            elif a.command=="accept":
                try:
                    c = BridgeClient.configured()
                except (ValueError, OSError) as exc:
                    result = {"job_id": a.job_id, "status": "UNKNOWN", "next_action": "NEEDS_OPERATOR",
                              "reason": "paired bridge configuration unavailable", "error_type": type(exc).__name__}
                else:
                    result = j.accept(c,a.job_id,a.approve_sha256,a.candidate,
                                      timeout=a.timeout,allow_warm_reboot=a.allow_warm_reboot)
            else:
                c=BridgeClient.configured()
                if a.command in ("adopt","recover"):result=j.adopt(c,a.candidate,a.approve_sha256,recovery=a.command=="recover")
                elif a.command=="deploy":result=j.deploy(c,a.candidate,a.approve_sha256,timeout=a.timeout)
                elif a.command=="rollback":result=j.rollback(c,a.approve_sha256,timeout=a.timeout)
                elif a.command=="refresh":result=j.refresh(c)
                else:result=j.reconcile(c,job_id=a.job_id)
        print(json.dumps(result,indent=2))
        return {"FAIL": 2, "UNKNOWN": 3}.get(result.get("status"), 0)
    except Exception as exc:
        p.exit(2,f"Release stopped ({type(exc).__name__}); inspect journal/status before retrying: {exc}\n")

if __name__=="__main__":sys.exit(main())
