"""Local checkpoint only; no private note contents, no external operation."""
import json,hashlib,os,tempfile,datetime
from tensor_codec import SHA
from pathlib import Path
def checkpoint(path,stage,axis):
    if type(stage)!=int or not 0<=stage<=100000 or axis not in "SLMTWN" or len(axis)!=1:raise ValueError("checkpoint bounds")
    p=Path(path)
    if p.is_symlink():raise ValueError("checkpoint symlink")
    data={"stage":stage,"axis":axis,"schema":1,"core_sha256":SHA,"version":"1.0.0","utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
    raw=json.dumps(data,sort_keys=True,separators=(",",":")).encode()
    obj={"record":data,"sha256":hashlib.sha256(raw).hexdigest()}
    fd,tmp=tempfile.mkstemp(dir=str(p.parent),prefix=".checkpoint-")
    try:
        with os.fdopen(fd,"w") as f:json.dump(obj,f);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return obj["sha256"]
def restore(path):
    p=Path(path)
    if p.is_symlink() or not p.is_file() or p.stat().st_size>4096:raise ValueError("checkpoint unavailable")
    obj=json.loads(p.read_text());d=obj["record"]
    raw=json.dumps(d,sort_keys=True,separators=(",",":")).encode()
    if set(d)!={"stage","axis","schema","core_sha256","version","utc"} or d["core_sha256"]!=SHA or d["version"]!="1.0.0" or not isinstance(d["utc"],str) or d["schema"]!=1 or type(d["stage"])!=int or not 0<=d["stage"]<=100000 or d["axis"] not in list("SLMTWN") or hashlib.sha256(raw).hexdigest()!=obj["sha256"]:raise ValueError("checkpoint integrity")
    return d
