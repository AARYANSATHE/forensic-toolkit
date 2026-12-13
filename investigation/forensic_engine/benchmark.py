"""Deterministic synthetic fixtures and measured local benchmark."""
import io
import json
import hashlib
import sqlite3
import tempfile
import time
from pathlib import Path
from PIL import Image
from .extended import recover_images,browser_history,exif
from .artifacts import blocks

def generate(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    image=io.BytesIO(); tags=Image.Exif();tags[271]="Synthetic camera"
    Image.new("RGB",(16,16),"blue").save(image,format="PNG",exif=tags)
    blob=image.getvalue()
    (root/"embedded.bin").write_bytes(b"\x00"*4096+blob+bytes(range(256))*16)
    (root/"image.png").write_bytes(blob)
    db=sqlite3.connect(root/"history.sqlite")
    try:
        db.execute("CREATE TABLE urls(url TEXT,title TEXT,last_visit_time INTEGER)")
        db.execute("INSERT INTO urls VALUES(?,?,?)",("https://example.invalid/","Synthetic",11644473600000000))
        db.commit()
    finally:db.close()
    return {"offset":4096,"sha256":hashlib.sha256(blob).hexdigest(),"history_count":1}

def run():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);truth=generate(p);start=time.perf_counter()
        found=recover_images(p/"embedded.bin",p/"recovered")["recovered"]
        history=browser_history(p/"history.sqlite","chromium",authorized=True)["history"]
        entropy=blocks(p/"embedded.bin")
        tags=exif(p/"image.png")
        return {"ground_truth":truth,"recovered":found,"history_count":len(history),"entropy_blocks":len(entropy["blocks"]),"exif":tags,"elapsed_seconds":time.perf_counter()-start,"pass":len(found)==1 and found[0]["offset"]==truth["offset"] and found[0]["sha256"]==truth["sha256"] and len(history)==1}
if __name__=="__main__":
    result=run();print(json.dumps(result,indent=2));raise SystemExit(0 if result["pass"] else 1)
