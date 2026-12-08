# SPDX-License-Identifier: CC-BY-4.0
# Copyright 2026 Mycelium Protocol
"""Educational single-host SQLite kernel; no model, web server or real delivery.

The caller must authenticate tenant/actor, validate webhooks and hold worker_lock
across claim-to-finish. All clocks below are UTC integer seconds. Ordinary queue
retry is safe only when every external effect has its own stable receipt/key.
"""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


@contextmanager
def worker_lock(path):
    with open(path, 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


class Kernel:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS inbox (
          tenant TEXT, source TEXT, event_id TEXT, payload TEXT,
          status TEXT NOT NULL DEFAULT 'pending',
          PRIMARY KEY(tenant, source, event_id));
        CREATE TABLE IF NOT EXISTS timers (
          tenant TEXT, timer_id TEXT, due INTEGER, period INTEGER,
          PRIMARY KEY(tenant, timer_id), CHECK(period IS NULL OR period>0));
        CREATE TABLE IF NOT EXISTS progress (
          tenant TEXT, task TEXT, value TEXT,
          PRIMARY KEY(tenant, task));
        CREATE TABLE IF NOT EXISTS approvals (
          tenant TEXT, action_id TEXT, digest TEXT, expires INTEGER,
          status TEXT NOT NULL DEFAULT 'pending',
          PRIMARY KEY(tenant, action_id));
        CREATE TABLE IF NOT EXISTS outbox (
          tenant TEXT, effect_key TEXT, payload TEXT,
          status TEXT NOT NULL DEFAULT 'pending', error TEXT,
          PRIMARY KEY(tenant, effect_key));
        ''')

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def _enqueue(self, tenant, source, event_id, value):
        payload = canonical(value)
        row = self.db.execute('SELECT payload FROM inbox WHERE tenant=? AND source=? AND event_id=?',
                              (tenant, source, event_id)).fetchone()
        if row:
            if row['payload'] != payload:
                raise ValueError('source ID reused with different payload')
            return False
        self.db.execute('INSERT INTO inbox(tenant,source,event_id,payload) VALUES(?,?,?,?)',
                        (tenant, source, event_id, payload))
        return True

    def enqueue(self, tenant, source, event_id, value):
        with self.transaction():
            return self._enqueue(tenant, source, event_id, value)

    def timer(self, tenant, timer_id, due, period=None):
        with self.transaction():
            self.db.execute('INSERT INTO timers VALUES(?,?,?,?)', (tenant, timer_id, due, period))

    def fire_due(self, now, crash=False):
        count = 0
        with self.transaction():
            for t in self.db.execute('SELECT * FROM timers WHERE due<=?', (now,)).fetchall():
                self._enqueue(t['tenant'], 'timer', f"{t['timer_id']}:{t['due']}", {'scheduled_at': t['due']})
                if crash:
                    os._exit(23)  # intentional test-only process crash before COMMIT
                if t['period'] is None:
                    self.db.execute('DELETE FROM timers WHERE tenant=? AND timer_id=?', (t['tenant'], t['timer_id']))
                else:
                    # Skip missed periods; do not enqueue a catch-up storm.
                    next_due = t['due'] + ((now - t['due']) // t['period'] + 1) * t['period']
                    self.db.execute('UPDATE timers SET due=? WHERE tenant=? AND timer_id=?',
                                    (next_due, t['tenant'], t['timer_id']))
                count += 1
        return count

    def pending(self, tenant, limit=16):
        return self.db.execute("SELECT * FROM inbox WHERE tenant=? AND status='pending' ORDER BY rowid LIMIT ?",
                               (tenant, limit)).fetchall()

    def finish(self, tenant, source, event_id, task, progress, effect_key, message, fail=False):
        # One transaction for local completion + progress + durable delivery intent.
        with self.transaction():
            n = self.db.execute("UPDATE inbox SET status='done' WHERE tenant=? AND source=? AND event_id=? AND status='pending'",
                                (tenant, source, event_id)).rowcount
            if not n:
                return False
            self.db.execute('INSERT INTO progress VALUES(?,?,?) ON CONFLICT(tenant,task) DO UPDATE SET value=excluded.value',
                            (tenant, task, canonical(progress)))
            payload = canonical(message)
            prior = self.db.execute('SELECT payload FROM outbox WHERE tenant=? AND effect_key=?', (tenant, effect_key)).fetchone()
            if prior and prior['payload'] != payload:
                raise ValueError('effect key reused with different content')
            self.db.execute('INSERT OR IGNORE INTO outbox(tenant,effect_key,payload) VALUES(?,?,?)',
                            (tenant, effect_key, payload))
            if fail:
                raise RuntimeError('injected failure before commit')
        return True

    def defer(self, tenant, action_id, action, expires):
        digest = hashlib.sha256(canonical(action).encode()).hexdigest()
        with self.transaction():
            self.db.execute('INSERT INTO approvals(tenant,action_id,digest,expires) VALUES(?,?,?,?)',
                            (tenant, action_id, digest, expires))
        return digest

    def approve(self, tenant, actor, action_id, digest, now):
        # actor must come from an authenticated transport, never model text.
        if tenant != actor:
            raise PermissionError('wrong user')
        with self.transaction():
            row = self.db.execute('SELECT * FROM approvals WHERE tenant=? AND action_id=?', (tenant, action_id)).fetchone()
            if not row or row['digest'] != digest or row['expires'] <= now:
                raise PermissionError('missing, changed or expired approval')
            if row['status'] != 'pending':
                return False
            self.db.execute("UPDATE approvals SET status='approved' WHERE tenant=? AND action_id=?", (tenant, action_id))
            self._enqueue(tenant, 'approval', action_id, {'approved_digest': digest})
        return True

    def begin_delivery(self, tenant, key):
        with self.transaction():
            return self.db.execute("UPDATE outbox SET status='sending' WHERE tenant=? AND effect_key=? AND status='pending'",
                                   (tenant, key)).rowcount == 1

    def delivery_result(self, tenant, key, result):
        states = {'ack': 'sent', 'known_not_sent': 'pending', 'auth': 'blocked', 'unknown': 'uncertain'}
        state = states[result]
        with self.transaction():
            return self.db.execute("UPDATE outbox SET status=?,error=? WHERE tenant=? AND effect_key=? AND status='sending'",
                                   (state, result, tenant, key)).rowcount == 1

    def reconcile_crashed_delivery(self, tenant, key):
        # Call only after proving the previous single-host dispatcher has exited.
        return self.delivery_result(tenant, key, 'unknown')

    def close(self):
        self.db.close()
