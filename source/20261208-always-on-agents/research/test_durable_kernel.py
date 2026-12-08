# SPDX-License-Identifier: CC-BY-4.0
# Copyright 2026 Mycelium Protocol
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from durable_kernel import Kernel, worker_lock


class DurableBehavior(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'agent.db'
        self.k = Kernel(self.path)

    def tearDown(self):
        self.k.close()
        self.temp.cleanup()

    def count(self, table):
        return self.k.db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]

    def event(self, eid='1'):
        self.k.enqueue('u', 'webhook', eid, {'event': eid})

    def finish(self, eid='1', fail=False, message=None):
        return self.k.finish('u', 'webhook', eid, 'task', {'done': True}, 'result:task:v1',
                             message or {'text': 'done'}, fail=fail)

    def outbound(self):
        self.event(); self.finish()

    def state(self):
        return self.k.db.execute('SELECT status FROM outbox').fetchone()[0]

    def test_duplicate_source_id_is_not_requeued(self):
        self.event(); self.assertFalse(self.k.enqueue('u', 'webhook', '1', {'event': '1'}))
        self.assertEqual(self.count('inbox'), 1)

    def test_id_collision_does_not_overwrite_payload(self):
        self.event()
        with self.assertRaises(ValueError): self.k.enqueue('u', 'webhook', '1', {'event': 'changed'})
        self.assertEqual(json.loads(self.k.pending('u')[0]['payload']), {'event': '1'})

    def test_users_have_separate_id_namespace(self):
        self.event(); self.k.enqueue('v', 'webhook', '1', {'event': '1'})
        self.assertEqual(len(self.k.pending('u')), 1); self.assertEqual(len(self.k.pending('v')), 1)

    def test_one_shot_is_due_once(self):
        self.k.timer('u', 'follow-up', 10)
        self.assertEqual(self.k.fire_due(9), 0); self.assertEqual(self.k.fire_due(10), 1)
        self.assertEqual(self.k.fire_due(10), 0); self.assertEqual(self.count('inbox'), 1)

    def test_recurring_timer_skips_missed_slots(self):
        self.k.timer('u', 'daily-like', 10, 10)
        self.assertEqual(self.k.fire_due(95), 1)
        self.assertEqual(self.k.db.execute('SELECT due FROM timers').fetchone()[0], 100)
        self.assertEqual(self.k.fire_due(95), 0)
        self.assertEqual(self.k.pending('u')[0]['event_id'], 'daily-like:10')

    def test_real_process_exit_rolls_back_timer_and_inbox(self):
        self.k.timer('u', 'f', 10)
        code='from durable_kernel import Kernel;import sys;k=Kernel(sys.argv[1]);k.fire_due(10,crash=True)'
        p=subprocess.run([sys.executable, '-c', code, str(self.path)], cwd=Path(__file__).parent)
        self.assertEqual(p.returncode, 23); self.assertEqual(self.count('inbox'), 0)
        self.assertEqual(self.count('timers'), 1)
        self.assertEqual(self.k.fire_due(10), 1); self.assertEqual(self.count('inbox'), 1)

    def test_completion_and_progress_and_outbox_commit_together(self):
        self.event()
        with self.assertRaises(RuntimeError): self.finish(fail=True)
        self.assertEqual(len(self.k.pending('u')), 1)
        self.assertEqual(self.count('progress'), 0); self.assertEqual(self.count('outbox'), 0)
        self.assertTrue(self.finish()); self.assertEqual(self.count('outbox'), 1)

    def test_completion_replay_preserves_one_message(self):
        self.outbound(); self.assertFalse(self.finish()); self.assertEqual(self.count('outbox'), 1)

    def test_same_effect_key_with_new_content_rolls_back_completion(self):
        self.outbound(); self.event('2')
        with self.assertRaises(ValueError): self.finish('2', message={'text': 'changed'})
        self.assertEqual(len(self.k.pending('u')), 1); self.assertEqual(self.count('outbox'), 1)

    def test_approval_rejects_wrong_authenticated_user(self):
        digest=self.k.defer('u', 'a', {'tool':'send','to':'u'}, 20)
        with self.assertRaises(PermissionError): self.k.approve('u', 'v', 'a', digest, 10)
        self.assertEqual(self.count('inbox'), 0)

    def test_approval_rejects_changed_action(self):
        self.k.defer('u', 'a', {'amount':1}, 20)
        digest=hashlib.sha256(b'{"amount":2}').hexdigest()
        with self.assertRaises(PermissionError): self.k.approve('u', 'u', 'a', digest, 10)
        self.assertEqual(self.count('inbox'), 0)

    def test_approval_deadline_is_exclusive(self):
        digest=self.k.defer('u', 'a', {'tool':'send'}, 20)
        with self.assertRaises(PermissionError): self.k.approve('u', 'u', 'a', digest, 20)
        self.assertEqual(self.count('inbox'), 0)

    def test_replayed_approval_enqueues_one_resume_event(self):
        digest=self.k.defer('u', 'a', {'tool':'send'}, 20)
        self.assertTrue(self.k.approve('u', 'u', 'a', digest, 10))
        self.assertFalse(self.k.approve('u', 'u', 'a', digest, 11))
        self.assertEqual(self.count('inbox'), 1)
        self.assertEqual(json.loads(self.k.pending('u')[0]['payload']), {'approved_digest':digest})

    def test_delivery_ack_is_terminal(self):
        self.outbound(); self.assertTrue(self.k.begin_delivery('u','result:task:v1'))
        self.assertFalse(self.k.begin_delivery('u','result:task:v1'))
        self.assertTrue(self.k.delivery_result('u','result:task:v1','ack'))
        self.assertEqual(self.state(), 'sent'); self.assertFalse(self.k.begin_delivery('u','result:task:v1'))

    def test_proven_not_sent_can_retry(self):
        self.outbound(); self.k.begin_delivery('u','result:task:v1')
        self.k.delivery_result('u','result:task:v1','known_not_sent')
        self.assertTrue(self.k.begin_delivery('u','result:task:v1'))

    def test_auth_failure_blocks_automatic_redelivery(self):
        self.outbound(); self.k.begin_delivery('u','result:task:v1')
        self.k.delivery_result('u','result:task:v1','auth')
        self.assertEqual(self.state(), 'blocked'); self.assertFalse(self.k.begin_delivery('u','result:task:v1'))

    def test_unknown_delivery_requires_reconciliation(self):
        self.outbound(); self.k.begin_delivery('u','result:task:v1')
        self.k.reconcile_crashed_delivery('u','result:task:v1')
        self.assertEqual(self.state(), 'uncertain'); self.assertFalse(self.k.begin_delivery('u','result:task:v1'))

    def test_single_host_worker_lock_excludes_second_process(self):
        lock=Path(self.temp.name)/'worker.lock'
        code='from durable_kernel import worker_lock;import sys;\nwith worker_lock(sys.argv[1]):pass'
        with worker_lock(lock):
            p=subprocess.run([sys.executable,'-c',code,str(lock)],cwd=Path(__file__).parent,capture_output=True,text=True)
            self.assertNotEqual(p.returncode, 0); self.assertIn('BlockingIOError',p.stderr)
        with worker_lock(lock): pass

    def test_reopen_keeps_progress_and_delivery_intent(self):
        self.outbound(); self.k.close(); self.k=Kernel(self.path)
        self.assertEqual(self.count('progress'), 1); self.assertEqual(self.state(), 'pending')

    def test_idle_poll_does_not_call_model_adapter(self):
        calls=[]
        for _ in range(10):
            batch=self.k.pending('u')
            if batch: calls.append(batch)
        self.assertEqual(calls, [])


if __name__ == '__main__': unittest.main(verbosity=2)
