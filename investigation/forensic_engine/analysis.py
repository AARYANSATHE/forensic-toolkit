"""Bounded, read-only file analysis."""
import hashlib
import math
from collections import Counter

ALGORITHMS = ("md5", "sha1", "sha256", "sha512")
SIGNATURES = [(b"\x89PNG\r\n\x1a\n", "PNG"), (b"\xff\xd8\xff", "JPEG"),
              (b"%PDF-", "PDF"), (b"PK\x03\x04", "ZIP container"),
              (b"SQLite format 3\x00", "SQLite"), (b"GIF87a", "GIF"),
              (b"GIF89a", "GIF"), (b"\x7fELF", "ELF"), (b"MZ", "MZ executable")]

def hashers():
    return {a: hashlib.new(a, usedforsecurity=a not in ("md5", "sha1")) for a in ALGORITHMS}

def analyze(path):
    hashes = hashers()
    counts = Counter()
    size = 0
    with open(path, "rb") as f:
        header = f.read(32)
        f.seek(0)
        while chunk := f.read(1024 * 1024):
            size += len(chunk)
            counts.update(chunk)
            for h in hashes.values():
                h.update(chunk)
    return {"size": size, "hashes": {a: h.hexdigest() for a,h in hashes.items()},
            "signature": next((name for magic,name in SIGNATURES if header.startswith(magic)), "Unknown"),
            "entropy": -sum((n/size)*math.log2(n/size) for n in counts.values()) if size else 0.0,
            "header_hex": header.hex()}

def hex_view(path, offset=0, length=256):
    if offset < 0 or not 1 <= length <= 65536:
        raise ValueError("Invalid offset or length (maximum 65536 bytes)")
    with open(path, "rb") as f:
        f.seek(offset)
        data = f.read(length)
    return [{"offset": offset+i, "hex": data[i:i+16].hex(" "),
             "ascii": "".join(chr(b) if 32 <= b < 127 else "." for b in data[i:i+16])}
            for i in range(0,len(data),16)]
