"""Bounded local analysis; only explicitly supplied authorized evidence."""
import io
import json
import hashlib
import sqlite3
import warnings
from pathlib import Path
from html import escape
from datetime import datetime, timezone, timedelta
from PIL import Image, ExifTags
from .artifacts import report

def exif(path):
    with warnings.catch_warnings():
        warnings.simplefilter("error",Image.DecompressionBombWarning)
        with Image.open(path,formats=["JPEG","PNG","TIFF","WEBP"]) as im:
            if im.width*im.height>20000000: raise ValueError("Image pixel limit")
            tags=im.getexif()
            def convert(values,names):
                return {f"{k}:{names.get(k,k)}":str(v)[:4096] for k,v in values.items()}
            result={"format":im.format,"dimensions":list(im.size),"IFD0":convert(tags,ExifTags.TAGS)}
            for name,tag in [("EXIF",34665),("GPS",34853),("Interop",40965),("IFD1",1)]:
                result[name]=convert(tags.get_ifd(tag),ExifTags.GPSTAGS if name=="GPS" else ExifTags.TAGS)
            return result

def recover_images(path,output):
    """Recover contiguous PNG/JPEG candidates that pass decoder checks."""
    with open(path,"rb") as f: data=f.read(64*1024*1024+1)
    truncated=len(data)>64*1024*1024; data=data[:64*1024*1024]
    out=Path(output); out.mkdir(parents=True,exist_ok=True)
    results=[]
    attempts=0
    for fmt,start,end in [("PNG",b"\x89PNG\r\n\x1a\n",b"IEND\xaeB\x60\x82"),("JPEG",b"\xff\xd8\xff",b"\xff\xd9")]:
        pos=0
        while attempts<100:
            a=data.find(start,pos)
            if a<0:break
            pos=a+1; attempts+=1
            b=data.find(end,a+len(start))
            if b<0:continue
            b+=len(end); blob=data[a:b]
            if len(blob)>16*1024*1024:continue
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("error",Image.DecompressionBombWarning)
                    with Image.open(io.BytesIO(blob),formats=[fmt]) as im:
                        if im.width*im.height>20000000:continue
                        im.verify()
                    with Image.open(io.BytesIO(blob),formats=[fmt]) as im: im.load()
            except (OSError,ValueError,SyntaxError,Image.DecompressionBombError,Image.DecompressionBombWarning):continue
            digest=hashlib.sha256(blob).hexdigest()
            name=f"{a:012x}-{digest[:16]}.{fmt.lower()}"
            with (out/name).open("xb") as f:f.write(blob)
            results.append({"offset":a,"length":len(blob),"sha256":digest,"file":name,"format":fmt})
            pos=b
    return {"recovered":results,"truncated":truncated,"attempt_limit":attempts>=100}

def browser_history(path,kind,authorized=False):
    if not authorized:raise ValueError("Explicit authorization required")
    queries={"chromium":"SELECT url,title,last_visit_time FROM urls LIMIT 1001",
             "firefox":"SELECT url,title,last_visit_date FROM moz_places LIMIT 1001"}
    if kind not in queries:raise ValueError("Unsupported browser")
    p=Path(path).resolve()
    db=sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF");db.execute("PRAGMA query_only=ON")
        db.set_progress_handler(lambda:1,1000000)
        table="urls" if kind=="chromium" else "moz_places"
        schema=db.execute("SELECT sql FROM sqlite_schema WHERE type='table' AND name=?",(table,)).fetchone()
        if not schema or not schema[0].lstrip().upper().startswith("CREATE TABLE"):raise ValueError("Expected ordinary history table")
        rows=db.execute(queries[kind]).fetchall()
        result=[]
        for url,title,t in rows[:1000]:
            stamp=None
            if isinstance(t,int) and t>0:
                try:stamp=(datetime(1601 if kind=="chromium" else 1970,1,1,tzinfo=timezone.utc)+timedelta(microseconds=t)).isoformat()
                except OverflowError:pass
            result.append({"url":str(url)[:4096],"title":str(title)[:4096],"raw_time":t if isinstance(t,int) else None,"utc":stamp})
        return {"history":result,"truncated":len(rows)>1000,"wal_included":False}
    finally:db.close()

def html_report(manifest):
    data=escape(json.dumps(report(manifest),indent=2,ensure_ascii=False))
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;; style-src &apos;unsafe-inline&apos;"><title>Investigation report</title><style>body{font:16px system-ui;max-width:960px;margin:3rem auto;padding:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eee;padding:1rem}</style><h1>Digital investigation report</h1><p>Educational prototype. Sensitive local data. Not independently validated.</p><pre>'+data+'</pre></html>'
