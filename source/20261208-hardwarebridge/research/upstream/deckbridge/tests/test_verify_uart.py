import unittest
from deckbridge.host.verify_uart import FixtureVerifier

def page(data,start=0,boot="test",dropped=0):
    return dict(boot_id=boot,start=start,next=start+len(data),data_hex=data.hex(),dropped=dropped)

class VerifyTests(unittest.TestCase):
    def test_fragmented_records(self):
        v=FixtureVerifier(1,2)
        a=b"partial\nHBTEST version=1 counter=3 value="
        b=b"16\r\nHBTEST version=1 counter=4 value=19\n"
        self.assertFalse(v.consume(page(a)))
        self.assertTrue(v.consume(page(b,len(a))))
        self.assertEqual([x["counter"] for x in v.records],[3,4])
    def test_wrong_value(self):
        v=FixtureVerifier(1,2)
        with self.assertRaises(ValueError):
            v.consume(page(b"partial\nHBTEST version=1 counter=3 value=15\n"))
    def test_gap_and_reboot(self):
        for second in (page(b"x",2),page(b"x",1,"different"),page(b"x",1,dropped=1)):
            v=FixtureVerifier(1,2)
            v.consume(page(b"x"))
            with self.assertRaises(ValueError):v.consume(second)
    def test_wrong_version_or_skipped_counter(self):
        for line in (b"HBTEST version=2 counter=4 value=19\n",b"HBTEST version=1 counter=5 value=22\n"):
            v=FixtureVerifier(1,2)
            a=b"\nHBTEST version=1 counter=3 value=16\n"
            v.consume(page(a))
            with self.assertRaises(ValueError):v.consume(page(line,len(a)))
