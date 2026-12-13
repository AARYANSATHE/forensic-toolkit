"""Local desktop dashboard; no network service."""
import argparse
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from .store import Store
from . import artifacts, extended, disk, audit

class Dashboard:
    def __init__(self, window, root):
        self.window, self.root = window, root
        self.store = Store(root)
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.busy = False
        window.title("Forensic Toolkit | Investigation Suite")
        window.geometry("1180x780")
        window.minsize(850,600)
        window.protocol("WM_DELETE_WINDOW", self.close)
        style=ttk.Style(window)
        style.configure("Title.TLabel",font=("TkDefaultFont",18,"bold"))
        top=ttk.Frame(window,padding=16); top.pack(fill="x")
        ttk.Label(top,text="Digital Investigation Suite",style="Title.TLabel").pack(anchor="w")
        ttk.Label(top,text="LOCAL WORKSPACE  /  Educational prototype — authorized evidence only").pack(anchor="w")
        toolbar=ttk.Frame(window,padding=(16,0)); toolbar.pack(fill="x")
        self.buttons=[]
        for title,fn in [("New case",self.new_case),("Import evidence",self.ingest),("Verify integrity",self.verify),("Refresh",self.refresh)]:
            b=ttk.Button(toolbar,text=title,command=fn); b.pack(side="left",padx=4); self.buttons.append(b)
        panes=ttk.Panedwindow(window,orient="horizontal"); panes.pack(fill="both",expand=True,padx=16,pady=12)
        left=ttk.Frame(panes,padding=8); right=ttk.Frame(panes,padding=8)
        panes.add(left,weight=1); panes.add(right,weight=3)
        ttk.Label(left,text="CASES").pack(anchor="w")
        self.cases=ttk.Treeview(left,show="tree",height=7,selectmode="browse"); self.cases.pack(fill="x")
        self.cases.bind("<<TreeviewSelect>>",lambda e:self.inventory())
        ttk.Label(left,text="EVIDENCE INVENTORY").pack(anchor="w",pady=(12,4))
        self.items=ttk.Treeview(left,columns=("size",),show="tree headings",selectmode="browse")
        self.items.heading("#0",text="File"); self.items.heading("size",text="Bytes"); self.items.column("size",width=80); self.items.pack(fill="both",expand=True)
        self.items.bind("<<TreeviewSelect>>",lambda e:self.inspect())
        tabs=ttk.Notebook(right); tabs.pack(fill="both",expand=True)
        overview=ttk.Frame(tabs,padding=8); hexpane=ttk.Frame(tabs,padding=8)
        tabs.add(overview,text="Evidence overview"); tabs.add(hexpane,text="Hex viewer")
        advanced=ttk.Frame(tabs,padding=8); tabs.add(advanced,text="Artifacts and reports")
        controls=ttk.Frame(advanced); controls.pack(fill="x")
        for label,fn in [("Metadata",lambda:self.artifact("metadata")),("Entropy blocks",lambda:self.artifact("blocks")),("Carve candidates",lambda:self.artifact("carve")),("SQLite schema",lambda:self.artifact("sqlite_schema")),("EXIF",lambda:self.artifact("exif")),("Timeline",lambda:self.case_output(False)),("Export report",lambda:self.case_output(True))]:
            b=ttk.Button(controls,text=label,command=fn); b.pack(side="left"); self.buttons.append(b)
        extra=ttk.Frame(advanced); extra.pack(fill="x")
        for label,fn in [("Recover images",self.recover),("Browser history",self.history),("Raw disk MBR",lambda:self.artifact("disk")),("Audit checkpoint",self.checkpoint)]:
            b=ttk.Button(extra,text=label,command=fn); b.pack(side="left"); self.buttons.append(b)
        self.artout=ScrolledText(advanced,wrap="word",state="disabled"); self.artout.pack(fill="both",expand=True)
        self.blockchart=tk.Canvas(advanced,height=120,background="#eef3f7"); self.blockchart.pack(fill="x")
        self.details=ScrolledText(overview,height=16,wrap="word",state="disabled"); self.details.pack(fill="both",expand=True)
        self.chart=tk.Canvas(overview,height=100,background="#eef3f7",highlightthickness=0); self.chart.pack(fill="x",pady=8)
        bar=ttk.Frame(hexpane); bar.pack(fill="x")
        self.offset=tk.StringVar(value="0")
        ttk.Label(bar,text="Offset (decimal or 0x hex)").pack(side="left")
        ttk.Entry(bar,textvariable=self.offset,width=15).pack(side="left",padx=6)
        for label,fn in [("Go",self.hexpage),("Previous",lambda:self.move(-256)),("Next",lambda:self.move(256))]:
            ttk.Button(bar,text=label,command=fn).pack(side="left")
        self.hextext=ScrolledText(hexpane,font="TkFixedFont",wrap="none",state="disabled"); self.hextext.pack(fill="both",expand=True)
        self.status=tk.StringVar(value="Ready")
        ttk.Label(window,textvariable=self.status,padding=10).pack(fill="x")
        self.refresh()
    def selected(self,tree):
        return next(iter(tree.selection()),None)
    def write(self,widget,text):
        widget.configure(state="normal"); widget.delete("1.0","end"); widget.insert("1.0",text); widget.configure(state="disabled")
    def refresh(self):
        old=self.selected(self.cases)
        self.cases.delete(*self.cases.get_children())
        for row in self.store.cases(): self.cases.insert("","end",iid=row["id"],text=row["title"])
        if old and self.cases.exists(old): self.cases.selection_set(old)
        self.inventory()
    def inventory(self):
        old=self.selected(self.items)
        self.items.delete(*self.items.get_children())
        cid=self.selected(self.cases)
        if cid:
            for row in self.store.manifest(cid)["evidence"]:
                self.items.insert("","end",iid=row["id"],text=row["name"],values=(row["metadata"]["size"],))
        if old and self.items.exists(old): self.items.selection_set(old)
        self.inspect()
    def new_case(self):
        title=simpledialog.askstring("New case","Case title",parent=self.window)
        if not title:return
        investigator=simpledialog.askstring("New case","Investigator",parent=self.window)
        if not investigator:return
        try:
            cid=self.store.create_case(title,investigator); self.refresh(); self.cases.selection_set(cid)
        except Exception as e: messagebox.showerror("Case error",str(e))
    def task(self,fn,done):
        if self.busy:return
        self.busy=True
        for b in self.buttons:b.configure(state="disabled")
        self.status.set("Processing locally…")
        def work():
            s=Store(self.root)
            try:return fn(s)
            finally:s.close()
        future=self.pool.submit(work)
        def poll():
            if not future.done():self.window.after(100,poll);return
            self.busy=False
            for b in self.buttons:b.configure(state="normal")
            try:done(future.result())
            except Exception as e: self.status.set("Operation failed"); messagebox.showerror("Operation failed",str(e))
        self.window.after(100,poll)
    def ingest(self):
        cid=self.selected(self.cases)
        if not cid:messagebox.showinfo("Select case","Create or select a case first.");return
        path=filedialog.askopenfilename(parent=self.window)
        if path:self.task(lambda s:s.ingest(cid,path),lambda eid:self.imported(cid,eid))
    def imported(self,cid,eid):
        self.cases.selection_set(cid); self.inventory(); self.items.selection_set(eid); self.status.set("Evidence copied and verified")
    def verify(self):
        eid=self.selected(self.items)
        if not eid:return
        self.task(lambda s:s.verify(eid),lambda result:self.status.set("Integrity MATCH" if result["match"] else "WARNING: integrity MISMATCH"))
    def inspect(self):
        eid=self.selected(self.items)
        self.chart.delete("all")
        if not eid:
            self.write(self.details,"Select evidence to inspect."); self.write(self.hextext,""); return
        row=self.store.evidence(eid); m=row["metadata"]
        self.write(self.details,json.dumps(row,indent=2))
        value=m["entropy"]
        self.chart.create_text(12,15,anchor="w",text=f"Ingestion entropy: {value:.3f} / 8 bits per byte")
        self.chart.create_rectangle(12,32,412,57,fill="#d4dfe8",outline="")
        self.chart.create_rectangle(12,32,12+400*value/8,57,fill="#17618a",outline="")
        self.chart.create_text(12,78,anchor="w",text="0                  2                  4                  6                  8")
        self.offset.set("0"); self.hexpage()
    def move(self,delta):
        try:self.offset.set(str(max(0,int(self.offset.get(),0)+delta)));self.hexpage()
        except ValueError:messagebox.showerror("Offset","Enter a valid integer offset.")
    def hexpage(self):
        eid=self.selected(self.items)
        if not eid:return
        try:
            rows=self.store.view(eid,int(self.offset.get(),0),256)
            self.write(self.hextext,"\n".join(f'{r["offset"]:012X}  {r["hex"]:<47}  {r["ascii"]}' for r in rows) or "End of file")
        except (ValueError,OSError,OverflowError) as e:messagebox.showerror("Hex viewer",str(e))
    def artifact(self,kind):
        eid=self.selected(self.items)
        if not eid:return
        def work(s):
            if not s.verify(eid)["match"]:raise ValueError("Evidence integrity mismatch")
            return (extended.exif if kind=="exif" else disk.inspect_disk if kind=="disk" else getattr(artifacts,kind))(s.vault/eid)
        def done(result):
            self.write(self.artout,json.dumps(result,indent=2))
            self.blockchart.delete("all")
            rows=result.get("blocks",[])
            if rows:
                width=max(1,self.blockchart.winfo_width()-20)
                for i,row in enumerate(rows):
                    x=10+i*width/len(rows)
                    self.blockchart.create_line(x,110,x,110-row["entropy"]*12,fill="#17618a",width=max(1,width/len(rows)))
            self.status.set("Analysis complete")
        self.task(work,done)
    def extended_task(self,fn):
        eid=self.selected(self.items)
        if not eid:return
        def work(s):
            if not s.verify(eid)["match"]:raise ValueError("Evidence integrity mismatch")
            result=fn(s.vault/eid)
            with s.db:s.event(s.evidence(eid)["case_id"],"extended_analysis",{"id":eid})
            return result
        def done(result):
            self.write(self.artout,json.dumps(result,indent=2));self.status.set("Analysis complete")
        self.task(work,done)
    def recover(self):
        if not self.selected(self.items):return
        directory=filedialog.askdirectory()
        if not directory:return
        output=Path(directory).resolve()
        if output==Path(self.root).resolve() or Path(self.root).resolve() in output.parents:
            messagebox.showerror("Output","Choose a directory outside the case workspace.");return
        self.extended_task(lambda p:extended.recover_images(p,output))
    def history(self):
        if not self.selected(self.items):return
        if not messagebox.askyesno("Authorization","Confirm you are authorized to examine this supplied history database."):return
        kind=simpledialog.askstring("Browser","Enter chromium or firefox")
        if kind:self.extended_task(lambda p:extended.browser_history(p,kind.strip().lower(),authorized=True))
    def checkpoint(self):
        cid=self.selected(self.cases)
        if not cid:return
        self.write(self.artout,json.dumps(audit.chain(self.store.manifest(cid)["events"]),indent=2))
        self.status.set("Save the head separately to detect later changes")
    def case_output(self,export):
        cid=self.selected(self.cases)
        if not cid:return
        if not export:
            self.write(self.artout,json.dumps(artifacts.timeline(self.store.manifest(cid)),indent=2));return
        path=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON report","*.json"),("HTML report","*.html")])
        if path:
            output=Path(path).resolve()
            if Path(self.root).resolve() in output.parents:
                messagebox.showerror("Output","Choose a location outside the case workspace.");return
            try:
                with open(path,"x",encoding="utf-8") as f:
                    if path.lower().endswith(".html"):f.write(extended.html_report(self.store.manifest(cid)))
                    else:json.dump(artifacts.report(self.store.manifest(cid)),f,indent=2)
                self.status.set("Report exported")
            except OSError as e:messagebox.showerror("Report",str(e))
    def close(self):
        if self.busy:messagebox.showinfo("Busy","Wait for the current operation to finish.");return
        self.pool.shutdown();self.store.close();self.window.destroy()

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",default=str(Path.home()/".forensic-toolkit"));a=p.parse_args()
    window=tk.Tk(); Dashboard(window,a.root); window.mainloop()

if __name__=="__main__":main()
