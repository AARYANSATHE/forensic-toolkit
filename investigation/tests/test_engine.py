import hashlib
import tempfile
import unittest
from pathlib import Path
from forensic_engine.analysis import analyze, hex_view
from forensic_engine.store import Store

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.store=Store(self.root/"casework")
        self.case=self.store.create_case("Synthetic case","Test investigator")
    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()
    def sample(self,data=b"abc"):
        p=self.root/"sample.bin"; p.write_bytes(data); return p
    def test_ingestion_and_verification(self):
        p=self.sample()
        eid=self.store.ingest(self.case,p)
        self.assertEqual(p.read_bytes(),b"abc")
        self.assertEqual(self.store.evidence(eid)["metadata"]["hashes"]["sha256"],hashlib.sha256(b"abc").hexdigest())
        self.assertTrue(self.store.verify(eid)["match"])
        self.assertEqual(len(self.store.manifest(self.case)["events"]),3)
    def test_tamper_detection(self):
        eid=self.store.ingest(self.case,self.sample())
        p=self.store.vault/eid; p.chmod(0o600); p.write_bytes(b"changed")
        self.assertFalse(self.store.verify(eid)["match"])
    def test_empty_file(self):
        a=analyze(self.sample(b""))
        self.assertEqual(a["entropy"],0)
        self.assertEqual(a["hashes"]["sha256"],hashlib.sha256(b"").hexdigest())
    def test_signature_entropy_hex(self):
        self.assertEqual(analyze(self.sample(b"%PDF-1.7"))["signature"],"PDF")
        p=self.sample(bytes(range(256)))
        self.assertAlmostEqual(analyze(p)["entropy"],8)
        self.assertEqual(hex_view(p,16,2)[0]["hex"],"10 11")
        with self.assertRaises(ValueError): hex_view(p,0,65537)
    def test_invalid_case(self):
        with self.assertRaises(ValueError): self.store.ingest("missing",self.sample())
    def test_directory_rejected(self):
        with self.assertRaises(ValueError): self.store.ingest(self.case,self.root)
    def test_persistence(self):
        eid=self.store.ingest(self.case,self.sample())
        self.store.close()
        self.store=Store(self.root/"casework")
        self.assertEqual(self.store.evidence(eid)["case_id"],self.case)
        self.assertTrue(self.store.verify(eid)["match"])

if __name__=="__main__": unittest.main()
