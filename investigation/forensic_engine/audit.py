"""Exportable SHA-256 event chain; external checkpoint required."""
import hashlib
import json
import hmac

def chain(events):
    previous="0"*64
    rows=[]
    for event in events:
        payload=json.dumps({"previous":previous,"event":event},sort_keys=True,separators=(",",":"),ensure_ascii=True)
        digest=hashlib.sha256(payload.encode()).hexdigest()
        rows.append({"previous":previous,"event":event,"digest":digest})
        previous=digest
    return {"entries":rows,"head":previous}

def verify_chain(record,expected_head):
    rebuilt=chain([r["event"] for r in record["entries"]])
    return rebuilt==record and hmac.compare_digest(rebuilt["head"],expected_head)
