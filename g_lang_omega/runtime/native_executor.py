import subprocess,json,hashlib
from pathlib import Path
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
def verified(g):
    b=Path(g).read_bytes()
    if len(b)!=1317 or hashlib.sha256(b).hexdigest()!=SHA:raise ValueError("G integrity")
def native(g,tape,rows,bound):
    verified(g)
    if not 1<=len(tape)<=48 or len(rows)>4096 or not 1<=bound<=100000:raise ValueError("native bound")
    payload=json.dumps([0,0,tape,rows,bound],separators=(",",":"))
    if len(payload.encode())>100000:raise ValueError("native argument bound")
    out=json.loads(subprocess.check_output(["sh",str(g),"run",payload],timeout=12))
    if not isinstance(out,list) or len(out)!=4 or type(out[3])!=bool:raise ValueError("native output")
    return out
