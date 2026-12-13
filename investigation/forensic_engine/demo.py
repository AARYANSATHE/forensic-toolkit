"""Generate synthetic fixtures in a new directory; never use real evidence."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from .benchmark import generate

def create(root):
    root=Path(root)
    root.mkdir(parents=True,exist_ok=False)
    truth=generate(root)
    raw=bytearray(4096)
    raw[450]=0x83
    struct.pack_into("<II",raw,454,1,7)
    raw[510:512]=b"\x55\xaa"
    (root/"disk.raw").write_bytes(raw)
    (root/"known.txt").write_bytes(b"abc")
    manifest={"synthetic":True,"ground_truth":truth,"disk":{"start_lba":1,"sectors":7,"offset":512,"length":3584},"known_text_sha256":"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad","files":{p.name:{"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(root.iterdir()) if p.is_file()}}
    (root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest

def main():
    p=argparse.ArgumentParser();p.add_argument("output");a=p.parse_args()
    print(json.dumps(create(a.output),indent=2))

if __name__=="__main__":main()
