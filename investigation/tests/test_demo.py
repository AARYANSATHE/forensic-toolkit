import unittest
import tempfile
import hashlib
from pathlib import Path
from forensic_engine.demo import create
from forensic_engine.disk import inspect_disk

class DemoTests(unittest.TestCase):
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"demo"; m=create(p)
            for name,info in m["files"].items():
                self.assertEqual(hashlib.sha256((p/name).read_bytes()).hexdigest(),info["sha256"])
            self.assertEqual(inspect_disk(p/"disk.raw")["partitions"][0]["length"],3584)
            self.assertEqual(m["files"]["known.txt"]["sha256"],m["known_text_sha256"])
            with self.assertRaises(FileExistsError):create(p)
