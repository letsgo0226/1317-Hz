"""Bounded local deterministic simulator and exact original G adapter.
No external actions are represented by table output. A halt is not real-world authorisation.
"""
from __future__ import annotations
import argparse,hashlib,json,pathlib,subprocess
from dataclasses import dataclass
from compiler import Machine,deserialize,SYM,MAX_TAPE,MAX_STEPS,MAX_JSON_BYTES
G=pathlib.Path(__file__).resolve().parents[1]/"1317-Hz.sh"
G_COMMIT="429aa569c3b3a43d4e85219b62c1f46e9129e14d"
G_HASH="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
@dataclass(frozen=True)
class Result:
    state:int
    head:int
    tape:tuple[tuple[int,int],...]
    halted:bool
    outcome:str
    def raw(self):return [self.state,self.head,[list(x) for x in self.tape],self.halted]

def invoke(mode,*args)->bytes:
    b=G.read_bytes()
    if len(b)!=1317 or hashlib.sha256(b).hexdigest()!=G_HASH:raise ValueError("immutable G mismatch")
    return subprocess.check_output(["sh",str(G),mode,*args],timeout=15)

def verify_g():
    b=G.read_bytes()
    return {"reference_commit":G_COMMIT,"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b),
            "quine":invoke("quine")==b,"self_decode":invoke("decode",invoke("self").decode().strip())==b,
            "omega":invoke("omega").strip()==b"True"}

def tape_codes(tape):
    if type(tape)!=str or len(tape)>MAX_TAPE or any(c not in SYM for c in tape):raise ValueError("invalid tape")
    return [SYM[c] for c in tape]

def bounds(steps,head):
    if type(steps)!=int or not 0<=steps<=MAX_STEPS:raise ValueError("step budget")
    if type(head)!=int or abs(head)>MAX_STEPS:raise ValueError("head bound")

def classify(m,q,halted):
    if not halted:return "STEP_LIMIT"
    if q in m.accept:return "ACCEPT"
    if q in m.reject:return "REJECT"
    return "UNDEFINED_HALT"

def result(m,q,h,t,halted):
    return Result(q,h,tuple(tuple(pair) for pair in t),halted,classify(m,q,halted))

def run(machine:Machine,tape:str,steps:int,head:int=0)->Result:
    bounds(steps,head)
    t=dict(enumerate(tape_codes(tape)));q=machine.start;h=head
    trans={(q,a):(qp,b,d) for q,a,qp,b,d in machine.g_table()}
    for _ in range(steps):
        tr=trans.get((q,t.get(h,0)))
        if tr is None:break
        q,b,d=tr;t[h]=b;h+=d
    halted=(q,t.get(h,0)) not in trans
    return result(machine,q,h,sorted(t.items()),halted)

def run_g(machine:Machine,tape:str,steps:int,head:int=0)->Result:
    bounds(steps,head)
    payload=json.dumps([machine.start,head,tape_codes(tape),machine.g_table(),steps],separators=(",",":"))
    if len(payload.encode())>MAX_JSON_BYTES:raise ValueError("subprocess argument upper bound")
    q,h,t,halted=json.loads(invoke("run",payload))
    return result(machine,q,h,t,halted)

def crosscheck(machine:Machine,tape:str,steps:int,head:int=0)->Result:
    a=run(machine,tape,steps,head);b=run_g(machine,tape,steps,head)
    if a!=b:raise AssertionError("reference G mismatch")
    return a

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("machine",type=pathlib.Path,nargs="?");p.add_argument("tape",nargs="?",default="");p.add_argument("--steps",type=int,default=100);p.add_argument("--head",type=int,default=0);p.add_argument("--verify-g",action="store_true");a=p.parse_args()
    if a.verify_g:print(json.dumps(verify_g(),indent=2))
    elif a.machine:print(json.dumps(crosscheck(deserialize(a.machine.read_bytes()),a.tape,a.steps,a.head).__dict__,ensure_ascii=False))
    else:p.error("machine or --verify-g required")
