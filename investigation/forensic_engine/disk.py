"""Read-only raw 512-byte-sector MBR inspection."""
import struct
from pathlib import Path

def inspect_disk(path):
    size=Path(path).stat().st_size
    with open(path,"rb") as f: header=f.read(512)
    if len(header)!=512 or header[510:]!=b"\x55\xaa":raise ValueError("No MBR signature")
    rows=[]
    for i in range(4):
        e=header[446+i*16:462+i*16]
        start,count=struct.unpack_from("<II",e,8)
        if not e[4] or not count:continue
        rows.append({"slot":i+1,"type":hex(e[4]),"start_lba":start,"sectors":count,"offset":start*512,"length":count*512,"within_image":start>0 and (start+count)*512<=size})
    return {"image_size":size,"sector_size":512,"partitions":rows,"protective_gpt":any(r["type"]=="0xee" for r in rows),"warning":"MBR candidates only; no filesystem or GPT parsing"}
