"""Shared local operation lease for the supported host control paths.

SQLite BEGIN IMMEDIATE provides an OS-backed interprocess writer lock, even
when two clients use different worktrees, journal directories or device IPs.
This is not a distributed lock or persistent mutation intent. The existing
release journal remains responsible for ambiguous outcomes.
"""
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
import os
import re
import sqlite3
import threading

_LOCAL = threading.local()


class DeviceBusy(ValueError):
    """Another local process/thread controls this paired bridge."""


def _lease_root():
    home = Path.home().resolve(strict=True)
    root = home / ".deckbridge-control"
    for directory in (root, root / "leases"):
        directory.mkdir(mode=0o700, exist_ok=True)
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError("unsafe local device lease directory")
        if os.name == "posix":
            info = directory.stat()
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError("device lease directory must be private and owned by the operator")
    return root / "leases"


@contextmanager
def device_lease(pin):
    if not isinstance(pin, str) or not re.fullmatch(r"[0-9a-f]{64}", pin):
        raise ValueError("exact paired bridge certificate fingerprint required")
    # Nested calls from the same synchronous call stack may reuse the lock.
    # A forked process must not mistake inherited thread state for ownership.
    pid = os.getpid()
    if getattr(_LOCAL, "pid", None) != pid:
        _LOCAL.pid = pid
        _LOCAL.held = set()
    held = _LOCAL.held
    if pin in held:
        yield
        return
    path = _lease_root() / (pin + ".sqlite")
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("unsafe device lease file")
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    if path.is_symlink() or not path.is_file():
        raise ValueError("unsafe device lease file")
    db = sqlite3.connect(path, timeout=0, isolation_level=None)
    try:
        try:
            db.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as exc:
            if (getattr(exc, "sqlite_errorcode", 0) & 0xff) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise DeviceBusy("paired bridge busy; wait for active operation or use STOP") from None
            raise
        held.add(pin)
        try:
            yield
        finally:
            held.remove(pin)
            db.rollback()
    finally:
        db.close()


def serialized_method(method):
    """Lock a BridgeClient's complete public mutation, not just an HTTP POST."""
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        with device_lease(self.pin):
            return method(self, *args, **kwargs)
    return wrapped


def serialized_journal(method):
    """Acquire before creating durable INTENT and hold through verification."""
    @wraps(method)
    def wrapped(self, client, *args, **kwargs):
        with device_lease(client.pin):
            return method(self, client, *args, **kwargs)
    return wrapped


def serialized_operation(function):
    """Cover a whole multi-step physical test rather than individual packets."""
    @wraps(function)
    def wrapped(client, *args, **kwargs):
        with device_lease(client.pin):
            return function(client, *args, **kwargs)
    return wrapped
