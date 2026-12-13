import tempfile
import unittest
from pathlib import Path
try:
    import tkinter as tk
    from forensic_engine.dashboard import Dashboard
except ImportError:
    tk = None

@unittest.skipIf(tk is None,"Tk not installed")
class DashboardTests(unittest.TestCase):
    def test_inventory_and_hex(self):
        try:
            window=tk.Tk()
        except tk.TclError:
            self.skipTest("No graphical display")
        window.withdraw()
        with tempfile.TemporaryDirectory() as tmp:
            app=Dashboard(window,Path(tmp)/"workspace")
            try:
                cid=app.store.create_case("Training","Tester")
                p=Path(tmp)/"sample.bin"; p.write_bytes(b"abc")
                eid=app.store.ingest(cid,p)
                app.refresh()
                app.cases.selection_set(cid)
                app.inventory()
                self.assertTrue(app.items.exists(eid))
                app.items.selection_set(eid)
                app.inspect()
                self.assertIn("61 62 63",app.hextext.get("1.0","end"))
                self.assertIn("sha256",app.details.get("1.0","end"))
                self.assertTrue(app.store.verify(eid)["match"])
            finally:
                app.close()
