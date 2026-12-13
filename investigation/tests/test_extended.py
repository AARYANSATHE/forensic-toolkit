import unittest
import tempfile
from pathlib import Path
from forensic_engine.benchmark import run,generate
from forensic_engine.extended import browser_history,html_report,recover_images

class ExtendedTests(unittest.TestCase):
    def test_benchmark(self):
        self.assertTrue(run()["pass"])
    def test_authorization(self):
        with tempfile.TemporaryDirectory() as d:
            generate(d)
            with self.assertRaises(ValueError):browser_history(Path(d)/"history.sqlite","chromium")
    def test_html_escape(self):
        m={"case":{"title":"<script>alert(1)</script>"},"events":[],"evidence":[]}
        self.assertNotIn("<script>",html_report(m))
    def test_invalid_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad";p.write_bytes(b"\xff\xd8\xffbad\xff\xd9")
            self.assertEqual(recover_images(p,Path(d)/"out")["recovered"],[])
