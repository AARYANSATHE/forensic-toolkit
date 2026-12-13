"""Opt-in bounded download of a reviewed NIST archive; no extraction."""
import argparse, hashlib, json, tempfile, urllib.request
from urllib.parse import urlsplit
from pathlib import Path

def allowed(url):
    p=urlsplit(url)
    return p.scheme=="https" and p.hostname in {"cfreds-archive.nist.gov","cfreds.nist.gov"} and not p.username and not p.password and p.port in (None,443)

class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not allowed(newurl): raise ValueError("Unapproved redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def acquire(url,destination,expected,limit=3*1024**3):
    if not allowed(url): raise ValueError("Unapproved source")
    if not expected or any(a not in ("md5","sha1","sha256") or len(v)!=hashlib.new(a,usedforsecurity=False).digest_size*2 or any(c not in "0123456789abcdef" for c in v) for a,v in expected.items()): raise ValueError("Published digest required")
    destination=Path(destination)
    hashes={a:hashlib.new(a,usedforsecurity=False) for a in set(expected)|{"sha256"}}
    n=0
    with tempfile.TemporaryFile() as tmp:
        with urllib.request.build_opener(Redirect()).open(url,timeout=60) as response:
            while chunk:=response.read(1024*1024):
                n+=len(chunk)
                if n>limit: raise ValueError("Download limit")
                tmp.write(chunk)
                for h in hashes.values(): h.update(chunk)
        actual={a:h.hexdigest() for a,h in hashes.items()}
        if any(actual[a]!=v for a,v in expected.items()): raise ValueError("Digest mismatch")
        tmp.seek(0)
        with destination.open("xb") as out:
            while chunk:=tmp.read(1024*1024): out.write(chunk)
    return {"url":url,"bytes":n,"digests":actual,"published_expected":expected}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("url");p.add_argument("destination");p.add_argument("--md5");p.add_argument("--sha1");p.add_argument("--sha256");a=p.parse_args()
    print(json.dumps(acquire(a.url,a.destination,{k:getattr(a,k) for k in ("md5","sha1","sha256") if getattr(a,k)}),indent=2))
