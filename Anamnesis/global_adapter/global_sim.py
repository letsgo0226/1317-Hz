"""G–Global–Ω offline finite synthetic state machine, never networked.

Inputs are bounded synthetic JSON records. No socket, credentials, dynamic enrollment,
program import, remote action, or publication. G is called only with generated numeric
transition rules. Content IDs are integrity checks, not user authorization.
"""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import itertools
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
CORE=ROOT/"G-Omega.sh"
CORE_SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MAX_EVENTS=128
MAX_PAYLOAD=64
MAX_RECORDS=4
MAX_BUDGET=8
MAX_NODES=4
STATES=("active","paused","revoked","stopped")
ACTIONS=("pause","resume","revoke","stop","put","read")
CONTROL=frozenset(ACTIONS[:4])
# Synthetic pre-enrollment rooted in the offline fixture, no caller self-enrollment.
DEFAULT_ENROLLMENT=("node-A","node-B","node-C")

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def verify_core():
    b=CORE.read_bytes()
    if len(b)!=1317 or hashlib.sha256(b).hexdigest()!=CORE_SHA:
        raise ValueError("immutable core mismatch")
    return b
def policy(state,action):
    if state in ("revoked","stopped"):return state,False
    if action=="stop":return "stopped",True
    if action=="revoke":return "revoked",True
    if action=="pause":return "paused",state=="active"
    if action=="resume":return "active",state=="paused"
    return state,state=="active"
def g_policy(state,action):
    # Every explicit finite control transition computed by immutable G run.
    verify_core()
    rules=[]
    for i,s in enumerate(STATES):
        for j,a in enumerate(ACTIONS):
            target,allowed=policy(s,a)
            rules.append([i,j,STATES.index(target),int(allowed),0])
    out=json.loads(subprocess.check_output(["sh",str(CORE),"run",json.dumps([STATES.index(state),0,[ACTIONS.index(action)],rules,1])],timeout=5))
    return STATES[out[0]],bool(out[2][0][1])

def valid_name(x):
    return type(x)==str and 1<=len(x)<=32 and x.isascii() and all(c.isalnum() or c in "-_" for c in x)
def valid_payload(x):
    return type(x)==str and len(x)<=MAX_PAYLOAD and x.isascii() and all(32<=ord(c)<=126 for c in x)

@dataclass(frozen=True)
class Enrollment:
    ids: tuple = DEFAULT_ENROLLMENT
    max_budget: int = MAX_BUDGET
    links: tuple | None = None
    def __post_init__(self):
        if type(self.ids)!=tuple or not 1<=len(self.ids)<=MAX_NODES or len(set(self.ids))!=len(self.ids) or not all(map(valid_name,self.ids)):raise ValueError("invalid synthetic enrollment")
        if type(self.max_budget)!=int or not 0<=self.max_budget<=MAX_BUDGET:raise ValueError("invalid cap")
        links=self.links if self.links is not None else (("node-A","node-B"),("node-B","node-A")) if self.ids==DEFAULT_ENROLLMENT else ()
        if type(links)!=tuple or any(type(p)!=tuple or len(p)!=2 or p[0]==p[1] or not all(x in self.ids for x in p) for p in links) or len(set(links))!=len(links):raise ValueError("invalid synthetic links")
        object.__setattr__(self,"links",links)

class Simulation:
    def __init__(self, enrollment=Enrollment()):
        verify_core()
        self.enrollment=enrollment
        self.state={i:{"status":"active","budget":enrollment.max_budget,"records":{}} for i in enrollment.ids}
        self.events=0
        self.head=digest(self.snapshot())
    def snapshot(self):
        return {"schema":1,"core_sha256":CORE_SHA,"enrollment":list(self.enrollment.ids),"links":[list(pair) for pair in self.enrollment.links],"events":self.events,"nodes":json.loads(canonical(self.state))}
    def _result(self,ok,reason,**extra):
        self.head=digest(self.snapshot())
        return {"ok":ok,"reason":reason,**extra}
    def apply(self,node,action,key=None,payload=None):
        if self.events>=MAX_EVENTS:return {"ok":False,"reason":"event-cap"}
        if digest(self.snapshot())!=self.head:return {"ok":False,"reason":"state-integrity"}
        self.events+=1
        if type(node)!=str or node not in self.state:return self._result(False,"unenrolled")
        if type(action)!=str or action not in ACTIONS:return self._result(False,"invalid-action")
        a=self.state[node]
        target,allowed=g_policy(a["status"],action)
        if not allowed:return self._result(False,"control-gate")
        # Stop/revoke can still be issued after data budget depletion, until overall
        # maximum event bound; effective terminal shutdown at bound in all cases.
        if action in CONTROL:
            a["status"]=target
            return self._result(True,action)
        if a["budget"]<=0:return self._result(False,"budget-cap")
        a["budget"]-=1
        if not valid_name(key):return self._result(False,"invalid-key")
        if action=="read":
            r=a["records"].get(key)
            if r is None:return self._result(False,"missing")
            if not valid_payload(r["payload"]) or r["sha256"]!=digest(r["payload"]):return self._result(False,"record-integrity")
            return self._result(True,"read",sha256=r["sha256"],payload=r["payload"])
        if not valid_payload(payload):return self._result(False,"invalid-payload")
        h=digest(payload)
        if key in a["records"]:
            old=a["records"][key]
            if old["sha256"]!=digest(old["payload"]):return self._result(False,"record-integrity")
            return self._result(old=={"payload":payload,"sha256":h},"duplicate" if old=={"payload":payload,"sha256":h} else "conflict-preserved")
        if len(a["records"])>=MAX_RECORDS:return self._result(False,"record-cap")
        a["records"][key]={"payload":payload,"sha256":h}
        return self._result(True,"stored",sha256=h)
    def transfer(self,source,target,key):
        """Copy one synthetic record between explicitly linked local dictionaries.
        Both endpoint budgets count authorized attempts. Source bytes remain untouched.
        """
        if self.events>=MAX_EVENTS:return {"ok":False,"reason":"event-cap"}
        if digest(self.snapshot())!=self.head:return {"ok":False,"reason":"state-integrity"}
        self.events+=1
        if type(source)!=str or type(target)!=str or (source,target) not in self.enrollment.links:
            return self._result(False,"link-not-enrolled")
        src,dst=self.state[source],self.state[target]
        if not g_policy(src["status"],"read")[1] or not g_policy(dst["status"],"put")[1]:
            return self._result(False,"control-gate")
        if src["budget"]<=0 or dst["budget"]<=0:return self._result(False,"budget-cap")
        src["budget"]-=1;dst["budget"]-=1
        if not valid_name(key):return self._result(False,"invalid-key")
        r=src["records"].get(key)
        if r is None:return self._result(False,"missing")
        if type(r)!=dict or set(r)!={"payload","sha256"} or not valid_payload(r["payload"]) or r["sha256"]!=digest(r["payload"]):
            return self._result(False,"record-integrity")
        old=dst["records"].get(key)
        if old is not None:
            if type(old)!=dict or set(old)!={"payload","sha256"} or not valid_payload(old["payload"]) or old["sha256"]!=digest(old["payload"]):
                return self._result(False,"record-integrity")
            return self._result(old==r,"duplicate" if old==r else "conflict-preserved")
        if len(dst["records"])>=MAX_RECORDS:return self._result(False,"record-cap")
        dst["records"][key]=dict(r)
        return self._result(True,"local-copy",sha256=r["sha256"])

    def checkpoint(self):
        body=self.snapshot()
        if digest(body)!=self.head:raise ValueError("state changed outside transition")
        return {"body":body,"digest":self.head}

    @classmethod
    def restore(cls,packet,trusted_expected_digest,enrollment=Enrollment()):
        """Restore exactly a trusted checkpoint; previous/attacker head is not trusted.
        The fixture owner must retain current trusted digest separately. Not cryptographic auth.
        """
        if type(packet)!=dict or set(packet)!={"body","digest"}:raise ValueError("packet-shape")
        if type(trusted_expected_digest)!=str or len(trusted_expected_digest)!=64:raise ValueError("missing trusted digest")
        body=packet["body"]
        if digest(body)!=packet["digest"] or packet["digest"]!=trusted_expected_digest:raise ValueError("integrity/rollback")
        if type(body)!=dict or set(body)!={"schema","core_sha256","enrollment","links","events","nodes"}:raise ValueError("body-shape")
        if body["schema"]!=1 or body["core_sha256"]!=CORE_SHA or body["enrollment"]!=list(enrollment.ids) or body["links"]!=[list(pair) for pair in enrollment.links]:raise ValueError("identity/enrollment")
        if type(body["events"])!=int or not 0<=body["events"]<=MAX_EVENTS:raise ValueError("event-bound")
        if type(body["nodes"])!=dict or set(body["nodes"])!=set(enrollment.ids):raise ValueError("node-identity")
        for a in body["nodes"].values():
            if type(a)!=dict or set(a)!={"status","budget","records"}:raise ValueError("state-shape")
            if a["status"] not in STATES or type(a["budget"])!=int or not 0<=a["budget"]<=enrollment.max_budget:raise ValueError("state-cap")
            if type(a["records"])!=dict or len(a["records"])>MAX_RECORDS:raise ValueError("record-cap")
            for k,r in a["records"].items():
                if not valid_name(k) or type(r)!=dict or set(r)!={"payload","sha256"} or not valid_payload(r["payload"]) or digest(r["payload"])!=r["sha256"]:raise ValueError("record-integrity")
        sim=cls(enrollment)
        sim.events=body["events"];sim.state=json.loads(canonical(body["nodes"]));sim.head=trusted_expected_digest
        return sim

def demo():
    s=Simulation()
    result=[s.apply("node-A","put","core_identity",CORE_SHA),
            s.transfer("node-A","node-B","core_identity"),
            s.apply("node-A","pause"),
            s.apply("node-A","read","core_identity"),
            s.apply("node-A","resume"),
            s.apply("node-A","put","core_identity","changed"),
            s.apply("node-A","revoke"),
            s.apply("node-A","resume"),
            s.apply("node-D","put","x","not enrolled")]
    checkpoint=s.checkpoint()
    restored=Simulation.restore(checkpoint,checkpoint["digest"])
    return {"fixture":"synthetic/offline","results":result,"restored_exact":restored.snapshot()==s.snapshot(),"checkpoint":checkpoint}

if __name__=="__main__":
    if sys.argv!=[sys.argv[0],"demo"]:raise SystemExit("usage: python3 global_sim.py demo")
    print(json.dumps(demo(),indent=2))
