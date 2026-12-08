import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from deckbridge.host import device_lease as lease
from deckbridge.host.client import BridgeClient

PIN = "a" * 64
OTHER = "b" * 64

def attempt(pin):
    with lease.device_lease(pin):
        return True


class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()
        self.home_patch = patch.object(Path, "home", return_value=self.home)
        self.home_patch.start()
        self.addCleanup(self.home_patch.stop)

    def child(self, pin):
        # The child imports the real module from the same checkout. No mocks
        # of locking and no network. Explicit home override only in the test.
        code = """
import sys
from pathlib import Path
from unittest.mock import patch
from deckbridge.host.device_lease import device_lease, DeviceBusy
with patch.object(Path, 'home', return_value=Path(sys.argv[1])):
    try:
        with device_lease(sys.argv[2]):
            print('ACQUIRED')
    except DeviceBusy:
        print('BUSY')
"""
        return subprocess.run([sys.executable, "-c", code, str(self.home), pin],
                              check=True, capture_output=True, text=True, timeout=10).stdout.strip()

    def test_actual_separate_process_contention_and_release(self):
        with lease.device_lease(PIN):
            self.assertEqual(self.child(PIN), "BUSY")
            self.assertEqual(self.child(OTHER), "ACQUIRED")
        self.assertEqual(self.child(PIN), "ACQUIRED")

    def test_nested_same_thread_and_thread_contention(self):
        with lease.device_lease(PIN), lease.device_lease(PIN), ThreadPoolExecutor(max_workers=1) as pool:
            with self.assertRaises(lease.DeviceBusy):
                pool.submit(attempt, PIN).result(timeout=5)
            self.assertTrue(pool.submit(attempt, OTHER).result(timeout=5))
        self.assertTrue(attempt(PIN))

    def test_release_on_exception(self):
        with self.assertRaises(RuntimeError):
            with lease.device_lease(PIN):
                raise RuntimeError("simulated interruption")
        self.assertEqual(self.child(PIN), "ACQUIRED")

    def test_reject_untrusted_identity(self):
        for pin in ("", "../escape", "A"*64, None):
            with self.assertRaises(ValueError):
                with lease.device_lease(pin):
                    self.fail("invalid identity accepted")

    def test_supported_mutations_refused_before_network_and_stop_allowed(self):
        # Two clients with different URLs but identical certificate pins.
        c = BridgeClient("https://192.0.2.2", PIN, "c"*64)
        with patch.object(c, "request") as request, patch.object(c, "json_request", return_value={"stopped": True}) as js:
            with lease.device_lease(PIN), ThreadPoolExecutor(max_workers=1) as pool:
                for fn,args in [(c.tap,("ENTER",)), (c.chat,("Hello",)),
                                (c.stage,("unused","d"*64)), (c.boot_stage,("unused","d"*64)),
                                (c.queue_reboot,("/v1/boot/reboot",{})),
                                (c.reboot_deck,("unused","d"*64)), (c.deploy,("unused","d"*64))]:
                    with self.assertRaises(lease.DeviceBusy):
                        pool.submit(fn,*args).result(timeout=5)
                request.assert_not_called()
                js.assert_not_called()
                self.assertEqual(pool.submit(c.disarm).result(timeout=5), {"stopped": True})
                js.assert_called_once_with("POST","/v1/hid/disarm",{})

    def test_no_symlink_follow(self):
        if os.name != "posix":
            self.skipTest("symlink fixture requires POSIX")
        root = lease._lease_root()
        target = self.home / "outside"
        target.write_text("untouched")
        (root / (PIN+".sqlite")).symlink_to(target)
        with self.assertRaises(ValueError):
            with lease.device_lease(PIN):
                self.fail("symlink accepted")
        self.assertEqual(target.read_text(), "untouched")


if __name__ == "__main__":
    unittest.main()
