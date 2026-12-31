"""Bounded sparse continuation adapter for immutable G (host orchestration)."""
from __future__ import annotations
import hashlib,json,subprocess
from pathlib import Path
from dataclasses import dataclass
HASH="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MAX_SPAN=4096
MAX_INT=2**31-1
MAX_CHUNK=100000
MAX_TOTAL=1000000
MAX_CALLS=256
MAX_JSON=100000
@dataclass(frozen=True)
class State:
    q:int
    h:int
    tape:tuple
    def __post_init__(self):
        uint(self.q); coord(self.h)
        if type(self.tape)!=tuple: raise ValueError("tape must be tuple")
        prev=None
        for entry in self.tape:
            if type(entry)!=tuple or len(entry)!=2: raise ValueError("bad entry")
            p,v=entry;coord(p);uint(v)
            if prev is not None and p<=prev: raise ValueError("unsorted or duplicate position")
            prev=p
def uint(x):
    if type(x)!=int or not 0<=x<=MAX_INT: raise ValueError("integer bound")
def coord(x):
    if type(x)!=int or abs(x)>MAX_INT: raise ValueError("coordinate bound")
def validate_rules(rules):
    if type(rules) not in (tuple,list) or len(rules)>4096:raise ValueError("rules")
    seen={}
    for r in rules:
        if type(r) not in (tuple,list) or len(r)!=5:raise ValueError("rule")
        for x in r[:4]:uint(x)
        if type(r[4])!=int or r[4] not in (-1,0,1):raise ValueError("direction")
        k=tuple(r[:2])
        if k in seen: raise ValueError("duplicate rule")
        seen[k]=tuple(r[2:])
    return seen
def span(state):
    return state.tape[-1][0]-state.tape[0][0]+1 if state.tape else 0
def native(g,q,h,t,rules,n):
    b=Path(g).read_bytes()
    if len(b)!=1317 or hashlib.sha256(b).hexdigest()!=HASH:raise ValueError("G integrity")
    arg=json.dumps([q,h,t,rules,n],separators=(",",":"))
    if len(arg.encode())>MAX_JSON:raise ValueError("argument bound")
    out=json.loads(subprocess.check_output(["sh",str(g),"run",arg],timeout=15))
    if type(out)!=list or len(out)!=4 or type(out[3])!=bool:raise ValueError("G response")
    return out
@dataclass(frozen=True)
class Progress:
    state:State
    status:str
    reserved_steps:int
    calls:int
    exact_executed_steps:int|None

def advance(g,state,rules,steps,chunk=100,call_limit=MAX_CALLS):
    """Return checkpoint on bound exhaustion; never drop explicit blank writes.
    Batched contiguous input needs no padding. Sparse gaps require one-step
    native execution, because untouched padding and writes of zero coincide.
    Early native halt in a batch does not report its transition count.
    """
    if not isinstance(state,State):raise ValueError("state")
    lookup=validate_rules(rules)
    if type(steps)!=int or not 0<=steps<=MAX_TOTAL:raise ValueError("steps")
    if type(chunk)!=int or not 1<=chunk<=MAX_CHUNK:raise ValueError("chunk")
    if type(call_limit)!=int or not 0<=call_limit<=MAX_CALLS:raise ValueError("call limit")
    total=calls=0
    # Reserve one native G call even for zero-step halt test, unless call bound.
    while True:
        if span(state)>MAX_SPAN:
            return Progress(state,"UNSUPPORTED_WIDE_STATE",total,calls,total)
        if calls>=call_limit:
            return Progress(state,"CALL_LIMIT",total,calls,total)
        old=dict(state.tape);w=span(state);off=state.tape[0][0] if old else 0
        dense=[old.get(off+i,0) for i in range(w)]
        has_gaps=len(old)!=w
        take=min(steps-total,1 if has_gaps else chunk)
        if abs(state.h)+take>MAX_INT:
            return Progress(state,"COORDINATE_BOUND",total,calls,total)
        q,h,t,halt=native(g,state.q,state.h-off,dense,rules,take)
        # Native G writes the current position on each transition, including 0.
        # In a sparse one-step invocation, the only potentially touched padding
        # position is the original head; table lookup decides if a step occurred.
        executed=(state.q,old.get(state.h,0)) in lookup and take>0
        actual={p+off:v for p,v in t}
        if has_gaps:
            keep=set(old)
            if executed:keep.add(state.h)
            actual={p:v for p,v in actual.items() if p in keep}
        state=State(q,h+off,tuple(sorted(actual.items())))
        calls+=1;total+=take
        if halt:
            exact=total if take<=1 and executed else (total-take if not executed else None)
            return Progress(state,"HALTED",total,calls,exact)
        if total==steps:
            return Progress(state,"STEP_LIMIT",total,calls,total)
