"""Persistent local-only A/B deployment rehearsal. Never touches a USB device."""
import json
import os
from pathlib import Path
import sqlite3

from .media import approved_candidate, ordinary_dir, digest, SIZE

class SlotStore:
    def __init__(self, directory):
        self.root=ordinary_dir(directory)
        self.db=self.root/"simulation.sqlite"
        if self.db.is_symlink():
            raise ValueError("simulation database symlink refused")
        if self.db.exists() and not self.db.is_file():
            raise ValueError("invalid simulation database")
        with self.connect() as c:
            c.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL)")
            c.execute("INSERT OR IGNORE INTO state VALUES(1,?)",(json.dumps({
                "active":None,"slots":{"A":None,"B":None},"staged":None,
                "previous":None,"pending_boot":False}),))
    def connect(self):
        return sqlite3.connect(self.db, timeout=5)
    def state(self,c):
        return json.loads(c.execute("SELECT value FROM state WHERE id=1").fetchone()[0])
    def save(self,c,s):
        c.execute("UPDATE state SET value=? WHERE id=1",(json.dumps(s),))
    def status(self):
        with self.connect() as c:
            return {"mode":"SIMULATION_ONLY",**self.state(c)}
    def verify(self,entry):
        if not entry:
            raise ValueError("no verified slot")
        sha=entry["image_sha256"]
        from .media import input_file, HEX64
        if not HEX64.fullmatch(sha):
            raise ValueError("invalid slot digest")
        raw=input_file(self.root,sha+".img",SIZE)
        if len(raw)!=SIZE or digest(raw)!=sha:
            raise ValueError("slot bytes corrupt or missing")
    def stage(self,directory,approved_sha):
        manifest,raw=approved_candidate(directory,approved_sha)
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            s=self.state(c)
            if s["pending_boot"]:
                raise ValueError("confirm or roll back pending simulated boot first")
            slot="B" if s["active"]=="A" else "A"
            path=self.root/(approved_sha+".img")
            if not path.exists():
                import tempfile
                fd,tmp=tempfile.mkstemp(dir=self.root,prefix=".stage-")
                try:
                    with os.fdopen(fd,"wb") as stream:
                        stream.write(raw);stream.flush();os.fsync(stream.fileno())
                    os.link(tmp,path)
                finally:
                    Path(tmp).unlink(missing_ok=True)
            entry={"image_sha256":approved_sha,"source_commit":manifest["source_commit"]}
            self.verify(entry)
            s["slots"][slot]=entry
            s["staged"]=slot
            if s["previous"]==slot:
                s["previous"]=None
            self.save(c,s)
        return self.status()
    def activate(self,*,sim_detached=False,sim_confirm=False):
        if not sim_detached or not sim_confirm:
            raise ValueError("simulation requires explicit detached and local confirmation")
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            s=self.state(c)
            if s["pending_boot"] or s["staged"] not in ("A","B") or s["staged"]==s["active"]:
                raise ValueError("no activatable staged slot")
            self.verify(s["slots"][s["staged"]])
            s["previous"]=s["active"]
            s["active"]=s["staged"];s["staged"]=None;s["pending_boot"]=True
            self.save(c,s)
        return self.status()
    def confirm_boot(self,*,sim_observed=False):
        if not sim_observed:
            raise ValueError("explicit simulated observation required")
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            s=self.state(c)
            if not s["pending_boot"]:
                raise ValueError("no pending boot")
            self.verify(s["slots"][s["active"]])
            s["pending_boot"]=False;self.save(c,s)
        return self.status()
    def rollback(self,*,sim_detached=False,sim_confirm=False):
        if not sim_detached or not sim_confirm:
            raise ValueError("simulation requires explicit detached and local confirmation")
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            s=self.state(c)
            if s["previous"] not in ("A","B") or s["previous"]==s["active"]:
                raise ValueError("no previous verified slot")
            self.verify(s["slots"][s["previous"]])
            s["active"]=s["previous"];s["previous"]=None
            s["pending_boot"]=True;s["staged"]=None;self.save(c,s)
        return self.status()
