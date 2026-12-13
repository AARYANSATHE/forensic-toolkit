import tempfile, unittest
from pathlib import Path
from forensic_engine.validation import compare, synthetic
class ValidationTests(unittest.TestCase):
    def test_truth(self):
        with tempfile.TemporaryDirectory() as d:
            m=synthetic(d);r=compare(d,m)
            self.assertEqual(r["passed"],r["total"])
            m["files"][0]["expected"]["size"]=1
            self.assertLess(compare(d,m)["agreement"],1)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): compare(d,{"dataset":"empty","files":[]})
    def test_escape(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): compare(d,{"dataset":"bad","files":[{"path":"../outside","expected":{"size":0}}]})
