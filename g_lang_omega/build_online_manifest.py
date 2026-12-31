"""Regenerate flat, pinned local deployment manifest. No network or deployment."""
from pathlib import Path
import hashlib,shutil
ROOT=Path(__file__).resolve().parent
d=ROOT/"online"
shutil.copyfile(ROOT/"lang_core.py",d/"lang_core.py")
files=sorted(p for p in d.iterdir() if p.is_file() and p.name!="SHA256SUMS")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(d/"SHA256SUMS").write_text("".join(sha(p)+"  "+p.name+"\n" for p in files))
template=(ROOT/"install-ish.template").read_text()
import re
out=re.sub(r"manifest=[0-9a-f]{64}","manifest="+sha(d/"SHA256SUMS"),template)
(ROOT/"install-ish.sh").write_text(out)
print("Manifest",sha(d/"SHA256SUMS"),"Installer",sha(ROOT/"install-ish.sh"),"bytes",(ROOT/"install-ish.sh").stat().st_size, "payload files",len(files),"payload bytes",sum(p.stat().st_size for p in files))
