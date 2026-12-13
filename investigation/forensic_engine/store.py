"""Local case database and evidence copies. Not a tamper-proof audit system."""
import json
import os
import sqlite3
import stat
import uuid
from datetime import datetime, timezone
from pathlib import Path
from .analysis import analyze, hashers, hex_view

def now():
    return datetime.now(timezone.utc).isoformat()

class Store:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.vault = self.root / "evidence"
        self.vault.mkdir(mode=0o700, exist_ok=True)
        if self.vault.is_symlink() or (self.root / 'cases.sqlite').is_symlink():
            raise ValueError('Workspace symlinks are not supported')
        self.db = sqlite3.connect(self.root / "cases.sqlite")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,title TEXT NOT NULL, investigator TEXT NOT NULL,created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),name TEXT NOT NULL,acquired TEXT NOT NULL,metadata TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),at TEXT NOT NULL,action TEXT NOT NULL,detail TEXT NOT NULL);
        """)

    def close(self):
        self.db.close()

    def event(self, case, action, detail):
        self.db.execute("INSERT INTO events(case_id,at,action,detail) VALUES(?,?,?,?)",(case,now(),action,json.dumps(detail)))

    def create_case(self,title,investigator):
        if not title.strip() or not investigator.strip():
            raise ValueError("Title and investigator required")
        cid = str(uuid.uuid4())
        with self.db:
            self.db.execute("INSERT INTO cases VALUES(?,?,?,?)",(cid,title,investigator,now()))
            self.event(cid,"case_created",{})
        return cid

    def cases(self):
        return [dict(row) for row in self.db.execute("SELECT * FROM cases ORDER BY created")]

    def ingest(self,case,source):
        if not self.db.execute("SELECT 1 FROM cases WHERE id=?",(case,)).fetchone():
            raise ValueError("Unknown case")
        source = Path(source)
        if source.is_symlink() or not source.is_file():
            raise ValueError("Only regular, non-symlink files supported")
        eid = str(uuid.uuid4())
        dest = self.vault / eid
        hashes = hashers()
        created = False
        try:
            flags = os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0) | getattr(os,"O_BINARY",0)
            with os.fdopen(os.open(source,flags),"rb") as src:
                before = os.fstat(src.fileno())
                if not stat.S_ISREG(before.st_mode):
                    raise ValueError("Source is not a regular file")
                with os.fdopen(os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_BINARY",0),0o600),"wb") as dst:
                    created = True
                    while chunk := src.read(1024*1024):
                        dst.write(chunk)
                        for h in hashes.values(): h.update(chunk)
                    dst.flush()
                    os.fsync(dst.fileno())
                after = os.fstat(src.fileno())
            if (before.st_size,before.st_mtime_ns,before.st_ctime_ns)!=(after.st_size,after.st_mtime_ns,after.st_ctime_ns):
                raise ValueError("Source changed during ingestion")
            info = analyze(dest)
            if info["hashes"] != {a:h.hexdigest() for a,h in hashes.items()} or info["size"] != before.st_size:
                raise ValueError("Copy verification failed")
            info["source_mtime_ns"] = before.st_mtime_ns
            os.chmod(dest,0o400)
            with self.db:
                self.db.execute("INSERT INTO evidence VALUES(?,?,?,?,?)",(eid,case,source.name,now(),json.dumps(info)))
                self.event(case,"evidence_ingested",{"id":eid,"sha256":info["hashes"]["sha256"]})
        except BaseException:
            if created and dest.exists():
                os.chmod(dest,0o600)
                dest.unlink()
            raise
        return eid

    def evidence(self,eid):
        row = self.db.execute("SELECT * FROM evidence WHERE id=?",(eid,)).fetchone()
        if row is None: raise ValueError("Unknown evidence")
        record = dict(row)
        record["metadata"] = json.loads(record["metadata"])
        return record

    def verify(self,eid):
        record = self.evidence(eid)
        path = self.vault / record['id']
        if path.is_symlink() or not path.is_file(): raise ValueError('Invalid evidence copy')
        actual = analyze(path)
        ok = actual["hashes"] == record["metadata"]["hashes"] and actual["size"] == record["metadata"]["size"]
        with self.db:
            self.event(record["case_id"],"verification",{"id":eid,"match":ok})
        return {"match":ok,"actual":actual}

    def view(self,eid,offset=0,length=256):
        return hex_view(self.vault / self.evidence(eid)["id"],offset,length)

    def manifest(self,case):
        row = self.db.execute("SELECT * FROM cases WHERE id=?",(case,)).fetchone()
        if row is None: raise ValueError("Unknown case")
        return {"case":dict(row),"evidence":[self.evidence(r["id"]) for r in self.db.execute("SELECT id FROM evidence WHERE case_id=? ORDER BY acquired",(case,))],
                "events":[dict(r) for r in self.db.execute("SELECT * FROM events WHERE case_id=? ORDER BY id",(case,))]}
