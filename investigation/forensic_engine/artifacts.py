"""Read-only analysis of authorized local evidence copies."""
import math
import sqlite3
import hashlib
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

LIMIT = 64 * 1024 * 1024

def metadata(path):
    p=Path(path); s=p.stat()
    with p.open("rb") as f: h=f.read(32)
    out={"stored_size":s.st_size,"stored_mtime_utc":datetime.fromtimestamp(s.st_mtime,timezone.utc).isoformat()}
    if h.startswith(b"\x89PNG\r\n\x1a\n") and len(h)>=24 and h[12:16]==b"IHDR":
        out.update(format="PNG",width=int.from_bytes(h[16:20],"big"),height=int.from_bytes(h[20:24],"big"))
    elif h.startswith(b"SQLite format 3\x00"):
        out.update(format="SQLite",page_size=int.from_bytes(h[16:18],"big") or None)
        if out["page_size"]==1: out["page_size"]=65536
    elif h.startswith(b"%PDF-"): out.update(format="PDF",version=h[5:8].decode("ascii","replace"))
    return out

def blocks(path, block_size=4096, max_blocks=4096):
    if not 256<=block_size<=1048576 or not 1<=max_blocks<=4096: raise ValueError("Invalid block limits")
    rows=[]
    with open(path,"rb") as f:
        for i in range(max_blocks):
            b=f.read(block_size)
            if not b: break
            rows.append({"offset":i*block_size,"size":len(b),"entropy":-sum((n/len(b))*math.log2(n/len(b)) for n in Counter(b).values())})
        truncated=bool(f.read(1))
    return {"blocks":rows,"truncated":truncated}

def carve(path):
    """Candidate offsets only; no claim of valid or recovered files."""
    with open(path,"rb") as f: data=f.read(LIMIT+1)
    truncated=len(data)>LIMIT; data=data[:LIMIT]; rows=[]
    for kind,start,end in [("JPEG",b"\xff\xd8\xff",b"\xff\xd9"),("PDF",b"%PDF-",b"%%EOF")]:
        pos=0
        while len(rows)<100:
            a=data.find(start,pos)
            if a<0: break
            b=data.find(end,a+len(start))
            if b<0: break
            b+=len(end)
            rows.append({"type":kind,"offset":a,"length":b-a,"sha256":hashlib.sha256(data[a:b]).hexdigest()})
            pos=b
    return {"candidates":sorted(rows,key=lambda x:x["offset"]),"scan_truncated":truncated,"candidate_limit_reached":len(rows)>=100}

def sqlite_schema(path):
    """Schema inventory only, no arbitrary SQL or virtual table execution."""
    p=Path(path).resolve()
    with p.open("rb") as f:
        if f.read(16)!=b"SQLite format 3\x00": raise ValueError("Not a SQLite database")
    db=sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        db.set_progress_handler(lambda:1,1000000)
        rows=db.execute("SELECT type,name,tbl_name FROM sqlite_schema LIMIT 501").fetchall()
        return {"objects":[dict(zip(("type","name","table"),r)) for r in rows[:500]],"truncated":len(rows)>500,"wal_included":False}
    finally: db.close()

def timeline(manifest):
    rows=[{"time":e["at"],"event":e["action"],"source":"workspace activity"} for e in manifest["events"]]
    for e in manifest["evidence"]:
        ns=e["metadata"].get("source_mtime_ns")
        if ns is not None:
            rows.append({"time":datetime.fromtimestamp(ns/1e9,timezone.utc).isoformat(),"event":"Recorded source modification: "+e["name"],"source":"source filesystem metadata"})
    return sorted(rows,key=lambda r:r["time"])

def report(manifest):
    return {"schema_version":1,"warning":"Educational report; timestamps and hashes do not independently establish authenticity.","manifest":manifest,"timeline":timeline(manifest)}
