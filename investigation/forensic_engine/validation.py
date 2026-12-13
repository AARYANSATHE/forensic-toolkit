"""Explicit ground truth and independent GNU coreutils comparison."""
import argparse, json, math, subprocess, tempfile, time, platform
from pathlib import Path
from .analysis import analyze, hex_view

def compare(root, manifest, independent=False):
    root=Path(root).resolve()
    checks=[]
    def check(case, field, expected, actual):
        ok=math.isclose(expected,actual,abs_tol=1e-10,rel_tol=0) if field=="entropy" else expected==actual
        checks.append(dict(case=case,field=field,expected=expected,actual=actual,passed=ok))
    start=time.perf_counter()
    for item in manifest["files"]:
        p=(root/item["path"]).resolve()
        if not p.is_relative_to(root) or not p.is_file(): raise ValueError("Invalid fixture path")
        actual=analyze(p)
        for field,expected in item["expected"].items():
            if field not in ("size","hashes","signature","entropy","header_hex"): raise ValueError("Unsupported field")
            check(item["path"],field,expected,actual[field])
        if independent:
            for alg in ("md5","sha1","sha256","sha512"):
                result=subprocess.run([alg+"sum","--",str(p)],capture_output=True,text=True,check=True,timeout=120)
                check(item["path"],"coreutils:"+alg,result.stdout.split()[0],actual["hashes"][alg])
    if not checks: raise ValueError("No validation checks")
    passed=sum(c["passed"] for c in checks)
    return dict(dataset=manifest["dataset"],checks=checks,passed=passed,total=len(checks),agreement=passed/len(checks),elapsed_seconds=time.perf_counter()-start,python=platform.python_version(),platform=platform.platform(),independent=independent)

def synthetic(root):
    root=Path(root)
    fixtures=[("empty.bin",b"",0.0),("abc.bin",b"abc",math.log2(3)),("uniform.bin",bytes(range(256))*16,8.0),("zero.bin",bytes(4096),0.0)]
    rows=[]
    for name,data,entropy in fixtures:
        (root/name).write_bytes(data)
        expected=dict(size=len(data),entropy=entropy,signature="Unknown",header_hex=data[:32].hex())
        if name=="abc.bin": expected["hashes"]={"md5":"900150983cd24fb0d6963f7d28e17f72","sha1":"a9993e364706816aba3e25717850c26c9cd0d89d","sha256":"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad","sha512":"ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"}
        rows.append(dict(path=name,expected=expected))
    return dict(dataset="synthetic-v1",files=rows)

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path);p.add_argument("--manifest",type=Path);p.add_argument("--coreutils",action="store_true");a=p.parse_args()
    if bool(a.root)!=bool(a.manifest): p.error("Supply both root and manifest")
    if a.root: result=compare(a.root,json.loads(a.manifest.read_text()),a.coreutils)
    else:
        with tempfile.TemporaryDirectory() as d: result=compare(d,synthetic(d),a.coreutils)
    print(json.dumps(result,indent=2));return 0 if result["passed"]==result["total"] else 1
if __name__=="__main__":raise SystemExit(main())
