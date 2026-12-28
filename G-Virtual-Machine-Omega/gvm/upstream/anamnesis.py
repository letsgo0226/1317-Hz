"""Bounded, offline, non-LLM research memory. Inputs are data, never commands."""
import hashlib,json,re,sys,subprocess
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MAX_BYTES=65536
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def H(x):return hashlib.sha256(x).hexdigest()
def check_g():
    b=(ROOT/"G.sh").read_bytes()
    if len(b)!=1317 or H(b)!=SHA:raise ValueError("core mismatch")
    return b
def g(*a):
    check_g()
    return subprocess.check_output(["sh",str(ROOT/"G.sh"),*a],timeout=5)
def enc(b):
    if type(b)!=bytes or len(b)>MAX_BYTES:raise ValueError("bytes bound")
    return (b"\x01"+b).hex()
def dec(s):
    if type(s)!=str or len(s)>2*(MAX_BYTES+1) or not re.fullmatch(r"01(?:[0-9a-f]{2})*",s):raise ValueError("invalid code")
    return bytes.fromhex(s)[1:]
def strict_json(b):
    if len(b)>MAX_BYTES:raise ValueError("input bound")
    def pairs(p):
        d={}
        for k,v in p:
            if k in d:raise ValueError("duplicate key")
            d[k]=v
        return d
    return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite")))
def atom(x):return type(x)==str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,31}",x) is not None
def validate(k):
    if type(k)!=dict or set(k)!={"schema","facts","rules"} or type(k["schema"])!=int or k["schema"]!=1:raise ValueError("schema")
    f,r=k["facts"],k["rules"]
    if type(f)!=list or type(r)!=list or len(f)>32 or len(r)>64:raise ValueError("bounds")
    atoms=set(); ids=set()
    for x in f:
        if type(x)!=dict or set(x)!={"atom","source"} or not all(atom(x[y]) for y in x):raise ValueError("fact schema")
        atoms.add(x["atom"])
    for x in r:
        if type(x)!=dict or set(x)!={"id","if","then","source"} or not all(atom(x[y]) for y in ("id","then","source")) or type(x["if"])!=list or not 1<=len(x["if"])<=8 or not all(map(atom,x["if"])) or len(set(x["if"]))!=len(x["if"]) or x["id"] in ids:raise ValueError("rule schema")
        ids.add(x["id"]); atoms.update(x["if"]); atoms.add(x["then"])
    if len(atoms)>32:raise ValueError("symbol cap")
    return k
def infer(k):
    validate(k)
    evidence={}
    for x in k["facts"]:evidence.setdefault(x["atom"],{"kind":"ASSUMED_PREMISE","source":x["source"]})
    rounds=0
    for _ in range(33):
        rounds+=1
        added=False
        for r in sorted(k["rules"],key=lambda r:r["id"]):
            if r["then"] not in evidence and all(a in evidence for a in r["if"]):
                evidence[r["then"]]={"kind":"DEDUCED_CONDITIONALLY","rule":r["id"],"source":r["source"],"premises":r["if"]};added=True
        if not added:break
    else:raise AssertionError("bound")
    return {"derived":sorted(evidence),"proof":evidence,"rounds":rounds,"scope":"conditional Horn inference; not external truth"}
def common(a,b):
    validate(a);validate(b)
    # Exact literal syntax only; never equate labels across distinct namespaces.
    key=lambda r:(tuple(sorted(r["if"])),r["then"])
    out=[]
    for x in a["rules"]:
        for y in b["rules"]:
            if key(x)==key(y):out.append({"if":list(key(x)[0]),"then":x["then"],"left":[x["id"],x["source"]],"right":[y["id"],y["source"]]})
    return out
def archive(k,parent=None):
    validate(k)
    if parent is not None and (type(parent)!=str or not re.fullmatch("[0-9a-f]{64}",parent)):raise ValueError("parent")
    body={"schema":1,"core":SHA,"parent":parent,"kb":k}
    b=canonical(body)
    return {"code":enc(b),"sha256":H(b)}
def restore(a,trusted_digest):
    if type(a)!=dict or set(a)!={"code","sha256"} or type(trusted_digest)!=str or not re.fullmatch("[0-9a-f]{64}",trusted_digest):raise ValueError("trusted digest required")
    b=dec(a["code"])
    if H(b)!=a["sha256"] or H(b)!=trusted_digest:raise ValueError("integrity")
    v=strict_json(b)
    if canonical(v)!=b or type(v)!=dict or set(v)!={"schema","core","parent","kb"} or type(v["schema"])!=int or v["schema"]!=1 or v["core"]!=SHA:raise ValueError("version")
    if v["parent"] is not None and (type(v["parent"])!=str or not re.fullmatch("[0-9a-f]{64}",v["parent"])):raise ValueError("parent")
    validate(v["kb"])
    return v["kb"]
def samples(c):
    if type(c)!=list or not 1<=len(c)<=8 or any(type(x)!=int or abs(x)>255 for x in c):raise ValueError("coefficient cap")
    return [sum(v*(i+1)**j for i,v in enumerate(c)) for j in range(len(c))]
def invert(y):
    if type(y)!=list or not 1<=len(y)<=8 or any(type(x)!=int or abs(x)>10**11 for x in y):raise ValueError("sample cap")
    n=len(y);m=[[Fraction((i+1)**j) for i in range(n)]+[Fraction(y[j])] for j in range(n)]
    for j in range(n):
        p=next(i for i in range(j,n) if m[i][j]);m[j],m[p]=m[p],m[j];t=m[j][j];m[j]=[x/t for x in m[j]]
        for i in range(n):
            if i!=j:
                t=m[i][j];m[i]=[a-t*b for a,b in zip(m[i],m[j])]
    return [r[-1] for r in m]
def mask_step(f,r):
    u,v=r
    return f|v if f&u==u else f
def g_mask_step(f,r):
    """Only 4-bit finite abstract rule, actual immutable G RUN."""
    u,v=r
    assert 0<=f<16 and 0<u<16 and v in (1,2,4,8)
    rules=[[0,x,1,mask_step(x,(u,v)),0] for x in range(16)]
    out=json.loads(g("run",json.dumps([0,0,[f],rules,1])))
    return out[2][0][1]
def main():
    check_g()
    args=sys.argv[1:]
    if args==["verify-core"]:
        b=check_g()
        if g("quine")!=b or g("omega").strip()!=b"True" or int(g("self"),16).to_bytes(len(b)+1,"big")!=b"\x01"+b or g("decode",g("self").strip().decode())!=b:raise ValueError("G verification failure")
        print(json.dumps({"bytes":len(b),"sha256":H(b),"quine":True,"self_decode":True,"omega":True}));return
    if len(args) not in (1,2):raise ValueError("infer | archive | restore DIGEST | verify-core")
    v=strict_json(sys.stdin.buffer.read(MAX_BYTES+1));m=args[0]
    if m=="infer" and len(args)==1:o=infer(v)
    elif m=="archive" and len(args)==1:o=archive(v)
    elif m=="restore" and len(args)==2:o=restore(v,args[1])
    else:raise ValueError("unknown command")
    print(canonical(o).decode())
if __name__=="__main__":main()
