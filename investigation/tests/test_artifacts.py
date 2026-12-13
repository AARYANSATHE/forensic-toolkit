import tempfile
import sqlite3
import unittest
from pathlib import Path
from forensic_engine import artifacts

class ArtifactTests(unittest.TestCase):
    def test_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sample";p.write_bytes(bytes(256)+bytes(range(256)))
            rows=artifacts.blocks(p,256)["blocks"]
            self.assertEqual(rows[0]["entropy"],0)
            self.assertAlmostEqual(rows[1]["entropy"],8)
            self.assertTrue(artifacts.blocks(p,256,1)["truncated"])
    def test_carve(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sample";p.write_bytes(b"abc%PDF-1.7\n%%EOF")
            row=artifacts.carve(p)["candidates"][0]
            self.assertEqual(row["offset"],3)
            self.assertEqual(row["type"],"PDF")
    def test_sqlite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sample";db=sqlite3.connect(p)
            db.execute("CREATE TABLE sample(id INTEGER)");db.commit();db.close()
            before=p.read_bytes()
            self.assertEqual(artifacts.sqlite_schema(p)["objects"][0]["name"],"sample")
            self.assertEqual(p.read_bytes(),before)
    def test_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sample";p.write_bytes(b"%PDF-1.7")
            self.assertEqual(artifacts.metadata(p)["version"],"1.7")
    def test_report(self):
        m={"case":{},"evidence":[],"events":[{"at":"2026-01-01T00:00:00+00:00","action":"created"}]}
        self.assertEqual(artifacts.report(m)["timeline"][0]["event"],"created")
