import tempfile
import unittest
import struct
from pathlib import Path
from forensic_engine.disk import inspect_disk
from forensic_engine.audit import chain,verify_chain

class BetaTests(unittest.TestCase):
    def test_mbr(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"disk.raw"; b=bytearray(2048);b[450]=0x83
            struct.pack_into("<II",b,454,1,3);b[510:512]=b"\x55\xaa";p.write_bytes(b)
            self.assertTrue(inspect_disk(p)["partitions"][0]["within_image"])
            p.write_bytes(b[:512]);self.assertFalse(inspect_disk(p)["partitions"][0]["within_image"])
    def test_chain(self):
        record=chain([{"action":"import"},{"action":"verify"}]);head=record["head"]
        self.assertTrue(verify_chain(record,head))
        record["entries"][0]["event"]["action"]="changed"
        self.assertFalse(verify_chain(record,head))
