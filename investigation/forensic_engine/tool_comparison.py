"""Independent comparisons on synthetic fixtures only."""
import json, subprocess, tempfile, struct
from pathlib import Path
from PIL import Image
from .extended import exif
from .disk import inspect_disk

def command(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True,timeout=60).stdout

def run():
    checks=[]
    def check(field,expected,actual):
        checks.append(dict(field=field,expected=expected,actual=actual,passed=expected==actual))
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); image=p/"fixture.jpg"; tags=Image.Exif();tags[271]="Synthetic camera"
        Image.new("RGB",(16,24)).save(image,exif=tags)
        other=json.loads(command("exiftool","-j","-n","-Make","-ImageWidth","-ImageHeight",str(image)))[0]
        own=exif(image)
        check("EXIF Make",other["Make"],own["IFD0"]["271:Make"])
        check("image dimensions",[other["ImageWidth"],other["ImageHeight"]],own["dimensions"])
        raw=bytearray(512*64);raw[450]=0x83;struct.pack_into("<II",raw,454,8,32);raw[510:512]=b"\x55\xaa"
        disk=p/"fixture.raw";disk.write_bytes(raw)
        output=command("mmls","-i","raw","-t","dos","-b","512",str(disk))
        rows=[line.split() for line in output.splitlines() if "Linux" in line and len(line.split())>=5]
        if len(rows)!=1: raise ValueError("Unexpected mmls output: "+output)
        row=rows[0]; own=inspect_disk(disk)["partitions"][0]
        check("MBR start LBA",int(row[2]),own["start_lba"])
        check("MBR sector count",int(row[4]),own["sectors"])
    return {"dataset":"synthetic-tool-comparison-v1","tools":{"exiftool":command("exiftool","-ver").strip(),"mmls":command("mmls","-V").strip()},"checks":checks,"passed":sum(c["passed"] for c in checks),"total":len(checks)}
if __name__=="__main__":
    r=run();print(json.dumps(r,indent=2));raise SystemExit(r["passed"]!=r["total"])
