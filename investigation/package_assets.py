"""Archive portable distribution, retaining executable modes and symlinks."""
import hashlib
import platform
import shutil
from pathlib import Path

def main():
    out=Path("release-assets");out.mkdir(exist_ok=False)
    name=f"ForensicToolkit-{platform.system().lower()}-{platform.machine().lower()}"
    fmt="zip" if platform.system()=="Windows" else "gztar"
    archive=Path(shutil.make_archive(str(out/name),fmt,root_dir="dist",base_dir="ForensicToolkit"))
    with archive.open("rb") as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
    (out/(archive.name+".sha256")).write_text(f"{digest}  {archive.name}\n",encoding="ascii")
if __name__=="__main__":main()
