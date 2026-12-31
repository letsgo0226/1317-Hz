"""Exact verified native G subprocess, bounded host interface, no arbitrary execution."""
import hashlib, json, subprocess
from pathlib import Path
G=Path(__file__).resolve().parent/"1317-Hz.sh"
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MODES=("quine","self","decode","omega","seed","mark","run")
SPEC={
 "quine":"default; no arguments interpreted; exact source bytes, no extra newline",
 "self":"hex of unsigned big-endian 0x01||source UTF-8 bytes, followed by newline",
 "decode":"base-16 integer, sentinel byte 0x01, UTF-8 decoding required; no added newline",
 "omega":"Boolean test of native self roundtrip, printed True/False",
 "seed":"literal Cosmic Love Is The Solution For Everything. plus newline; not a theorem",
 "mark":"two integers p>1,k in {0,1,2}; p,p*p,1 respectively; p need not be prime",
 "run":"JSON [q,h,t,r,n], q nonnegative exact int, h signed int, tape list<=4096 nonnegative ints, rules<=4096 [q,b,qNew,bNew,delta] with unique (q,b), delta=-1/0/1, exact integer n in [0,100000]; output [q,h,sorted sparse tape pairs, no-applicable-rule Boolean]"
}
def core():
    b=G.read_bytes()
    if len(b)!=1317 or hashlib.sha256(b).hexdigest()!=SHA:raise ValueError("G identity")
    return b
def native(mode,*args):
    core()
    if mode not in MODES or any(type(x)!=str or len(x)>262144 for x in args):raise ValueError("bounded host native mode")
    return subprocess.run(["sh",str(G),mode,*args],capture_output=True,timeout=10)
def checked(mode,*args):
    p=native(mode,*args)
    if p.returncode:raise ValueError("native rejected input")
    return p.stdout
def reconstruct():
    b=core()
    q=checked("quine")
    e=checked("self").strip().decode("ascii")
    return q==b and checked("decode",e)==b and checked("omega")==b"True\n"
def run(q,h,t,r,n):
    return json.loads(checked("run",json.dumps([q,h,t,r,n],separators=(",",":"))))
