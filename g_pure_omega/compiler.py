"""Strict finite table codec and a deliberately limited, non-Turing-language DSL.
The source parser/compiler and JSON codec run on Python, not on G.
Only the emitted finite tables run on the original G.
"""
from __future__ import annotations
import argparse,json,re,pathlib
from dataclasses import dataclass
from typing import Iterable
ALPHABET=("□","0","1")
SYM={s:i for i,s in enumerate(ALPHABET)}
DIRECTION={"L":-1,"S":0,"R":1}
MAX_STATES=2**31-1
MAX_RULES=4096
MAX_TAPE=4096
MAX_STEPS=100000
MAX_JSON_BYTES=100000
SCHEMA="g-pure-tm-v1"
def state(q):
    if type(q)!=int or not 0<=q<=MAX_STATES:raise ValueError("state outside bound")
    return q
@dataclass(frozen=True)
class Machine:
    start:int
    accept:tuple[int,...]
    reject:tuple[int,...]
    transitions:tuple[tuple[int,str,int,str,str],...]
    def __post_init__(self):
        state(self.start)
        if type(self.accept)!=tuple or type(self.reject)!=tuple or type(self.transitions)!=tuple:raise ValueError("immutable tuples required")
        if any(type(t)!=tuple or len(t)!=5 for t in self.transitions):raise ValueError("bad transition")
        for q in self.accept+self.reject:state(q)
        terminal=set(self.accept+self.reject)
        if len(terminal)!=len(self.accept)+len(self.reject):raise ValueError("duplicate terminal state")
        if len(self.transitions)>MAX_RULES:raise ValueError("table size")
        seen=set()
        for q,a,qp,b,d in self.transitions:
            state(q);state(qp)
            if a not in ALPHABET or b not in ALPHABET or d not in DIRECTION:raise ValueError("bad symbol/direction")
            if q in terminal or (q,a) in seen:raise ValueError("terminal or nondeterministic transition")
            seen.add((q,a))
        object.__setattr__(self,"accept",tuple(sorted(self.accept)))
        object.__setattr__(self,"reject",tuple(sorted(self.reject)))
        object.__setattr__(self,"transitions",tuple(sorted(self.transitions)))
    def g_table(self):
        return [[q,SYM[a],qp,SYM[b],DIRECTION[d]] for q,a,qp,b,d in self.transitions]
    def serialize(self)->bytes:return serialize(self)
    @classmethod
    def deserialize(cls,data:bytes)->Machine:return deserialize(data)

def encode_bytes(data:bytes)->str:
    if type(data)!=bytes:raise ValueError("bytes required")
    return "".join(f"{b:08b}" for b in data)

def decode_bytes(bits:str)->bytes:
    if type(bits)!=str or len(bits)%8 or any(c not in "01" for c in bits):raise ValueError("noncanonical bits")
    return bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))

def serialize(machine:Machine)->bytes:
    d={"schema":SCHEMA,"alphabet":list(ALPHABET),"start":machine.start,"accept":machine.accept,"reject":machine.reject,"transitions":machine.transitions}
    return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

def reject_duplicate_keys(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON key")
        d[k]=v
    return d

def deserialize(data:bytes)->Machine:
    if type(data)!=bytes or len(data)>MAX_JSON_BYTES*4:raise ValueError("serialization bound")
    d=json.loads(data.decode("utf-8"),object_pairs_hook=reject_duplicate_keys)
    if not isinstance(d,dict) or set(d)!={"schema","alphabet","start","accept","reject","transitions"} or d.get("schema")!=SCHEMA or d.get("alphabet")!=list(ALPHABET):raise ValueError("unknown schema/alphabet")
    if not all(isinstance(d[k],list) for k in ("accept","reject","transitions")) or not all(isinstance(t,list) for t in d["transitions"]):raise ValueError("list required")
    m=Machine(d["start"],tuple(d["accept"]),tuple(d["reject"]),tuple(tuple(t) for t in d["transitions"]))
    if serialize(m)!=data:raise ValueError("noncanonical serialization")
    return m

def compile_dsl(source:str)->Machine:
    """Grammar (line-separated, # comment):
    start NAME
    accept NAME ...
    reject NAME ...
    rule NAME SYMBOL NAME SYMBOL DIRECTION
    scan|flip|erase NAME DIRECTION EXIT_NAME
    Macro emits 3 rules: on bits, move repeatedly with selected action;
    on blank, stay and transfer to EXIT_NAME. Labels sorted deterministically.
    Blank written as '_' or '□'. One start required, terminals optional.
    """
    if type(source)!=str or len(source)>MAX_JSON_BYTES:raise ValueError("source size/type")
    start=None;accept=[];reject=[];raw=[];names=set()
    def name(x):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}",x):raise ValueError("bad identifier")
        names.add(x);return x
    def symbol(x):return "□" if x=="_" else x
    for lineno,line in enumerate(source.splitlines(),1):
        t=line.split("#",1)[0].split()
        if not t:continue
        op=t[0]
        try:
            if op=="start" and len(t)==2 and start is None:start=name(t[1])
            elif op in ("accept","reject") and len(t)>1:
                (accept if op=="accept" else reject).extend(name(x) for x in t[1:])
            elif op=="rule" and len(t)==6:
                raw.append((name(t[1]),symbol(t[2]),name(t[3]),symbol(t[4]),t[5]))
            elif op in ("scan","flip","erase") and len(t)==4 and t[2] in ("L","R"):
                q,d,e=name(t[1]),t[2],name(t[3])
                for a in ("0","1"):
                    b=a if op=="scan" else ("1" if a=="0" else "0") if op=="flip" else "□"
                    raw.append((q,a,q,b,d))
                raw.append((q,"□",e,"□","S"))
            else:raise ValueError("unknown/malformed instruction")
        except ValueError as exc:raise ValueError(f"line {lineno}: {exc}") from exc
        if len(raw)>MAX_RULES:raise ValueError("table size")
    if start is None:raise ValueError("missing start")
    ids={start:0};ids.update({n:i+1 for i,n in enumerate(sorted(names-{start}))})
    return Machine(0,tuple(ids[x] for x in accept),tuple(ids[x] for x in reject),
        tuple((ids[q],a,ids[qp],b,d) for q,a,qp,b,d in raw))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);a=p.parse_args()
    result=compile_dsl(a.source.read_text(encoding="utf-8"))
    with a.output.open("xb") as f:f.write(serialize(result))
