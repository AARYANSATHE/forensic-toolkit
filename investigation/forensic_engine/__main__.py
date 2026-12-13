import argparse
import json
from pathlib import Path
from .store import Store

def main():
    p = argparse.ArgumentParser(description="Local digital investigation toolkit")
    p.add_argument("--root",default=str(Path.home()/".forensic-toolkit"))
    sub = p.add_subparsers(dest="command",required=True)
    c = sub.add_parser("create-case"); c.add_argument("title"); c.add_argument("investigator")
    sub.add_parser("cases")
    i = sub.add_parser("ingest"); i.add_argument("case"); i.add_argument("file")
    for cmd in ("inspect","verify","hex"):
        a = sub.add_parser(cmd); a.add_argument("evidence")
        if cmd=="hex":
            a.add_argument("--offset",type=int,default=0); a.add_argument("--length",type=int,default=256)
    m = sub.add_parser("manifest"); m.add_argument("case")
    args = p.parse_args()
    s = Store(args.root)
    try:
        if args.command=="create-case": result={"case_id":s.create_case(args.title,args.investigator)}
        elif args.command=="cases": result=s.cases()
        elif args.command=="ingest": result=s.evidence(s.ingest(args.case,args.file))
        elif args.command=="inspect": result=s.evidence(args.evidence)
        elif args.command=="verify": result=s.verify(args.evidence)
        elif args.command=="hex": result=s.view(args.evidence,args.offset,args.length)
        else: result=s.manifest(args.case)
        print(json.dumps(result,indent=2))
        return 1 if args.command=="verify" and not result["match"] else 0
    except (ValueError,OSError) as e:
        p.exit(2,f"Error: {e}\n")
    finally: s.close()

if __name__=="__main__":
    raise SystemExit(main())
