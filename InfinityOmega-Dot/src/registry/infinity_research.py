"""Finite offline models only: no network, real deployment or financial operations."""
from fractions import Fraction as F
from math import log,log2,isqrt,isclose
from collections import Counter
import hashlib,json,subprocess,resource,time,sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"timeline"/"prior"/"G-Virtual-Machine-Omega"))
from gvm.core import invoke as pinned_invoke
G_HASH="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
UPSTREAM_HASH="04742f36a703ba40d8b14bc6f922e8318f1d7e75cd0ed3d6e0142234330a74ca"
OPERATIONS=frozenset(("quine_chain","finite_tm","document_conversion"))
MAX_CALLS=64
def sha(b):return hashlib.sha256(b).hexdigest()
def R1(x):return 1/(1+abs(F(x)))
def R2(x):return 1/(1+F(x)**2)
def R1_inverse(r,sign):
    r=F(r)
    if not 0<r<=1 or sign not in (-1,0,1) or (sign==0)!=(r==1):raise ValueError("domain/sign")
    return sign*(1/r-1)
def R2_inverse(r,sign):
    r=F(r);x=1/r-1 if 0<r<=1 else None
    if x is None or sign not in (-1,0,1) or (sign==0)!=(r==1):raise ValueError("domain/sign")
    a,b=isqrt(x.numerator),isqrt(x.denominator)
    if a*a!=x.numerator or b*b!=x.denominator:raise ValueError("not rational-image")
    return sign*F(a,b)
def C(c,g,n):
    c,g=F(c),F(g)
    if c<=0 or g<=1 or type(n) is not int or abs(n)>1024:raise ValueError("bounded positive growth")
    return c*g**n
def q(g,n):
    g=F(g)
    if g<=1 or type(n) is not int or abs(n)>1024:raise ValueError("bounded")
    return 1/(1+abs(n*log(float(g))))
def H(values):
    v=list(values);N=len(v)
    if not N:raise ValueError("nonempty")
    return -sum((c/N)*log2(c/N) for c in Counter(v).values())
def independent_tm(spec):
    q,h,t,r,n=spec;t=dict(enumerate(t));R={(a,b):(c,d,e) for a,b,c,d,e in r}
    for k in range(n):
        if (q,t.get(h,0)) not in R:break
        q,b,d=R[q,t.get(h,0)];t[h]=b;h+=d
    return [q,h,[[i,v] for i,v in sorted(t.items())],(q,t.get(h,0)) not in R]
class Registry:
    """Trusted local operator passes the G path and explicitly opted-in capabilities.
    The caller cannot supply arbitrary shell command or access external resources.
    STOP revokes execution; unknown and denied calls do not execute G.
    """
    def __init__(self,gpath,allowed=(),max_calls=MAX_CALLS):
        if type(max_calls) is not int or not 0<=max_calls<=MAX_CALLS:raise ValueError("bounded budget")
        if not set(allowed)<=OPERATIONS:raise ValueError("unknown authorization")
        self.g=Path(gpath).resolve();self._core=self.g.read_bytes()
        if len(self._core)!=1317 or sha(self._core)!=G_HASH:raise ValueError("immutable core")
        self.allowed=frozenset(allowed);self.max_calls=max_calls;self.calls=0;self.stopped=False
    def stop(self):self.stopped=True
    def _call(self,*args):
        if self.stopped or self.calls>=self.max_calls:raise RuntimeError("STOP/budget")
        if self.g.read_bytes()!=self._core:raise RuntimeError("integrity")
        self.calls+=1
        return pinned_invoke(self._core,*args)
    def run(self,operation,data=None):
        if self.stopped:return {"status":"STOPPED"}
        if type(operation) is not str or operation not in OPERATIONS:return {"status":"UNKNOWN","detail":"unsupported task; no certified universal solution"}
        if operation not in self.allowed:return {"status":"DENIED"}
        n0=self.calls;cpu0=time.process_time();child0=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.perf_counter()
        try:
            if operation=="quine_chain":
                if type(data) is not int or not 1<=data<=16:raise ValueError("1..16 actual generations")
                if self.calls+data>self.max_calls:raise RuntimeError("budget")
                hashes=[]
                for _ in range(data):
                    out=self._call("quine")
                    if out!=self._core:raise RuntimeError("quine mismatch")
                    hashes.append(sha(out))
                value={"hashes":hashes,"runtime_bound":data,"note":"same immutable G content repeatedly executed; no infinity or independent machine power"}
            elif operation=="finite_tm":
                if type(data) is not list or len(data)!=5:raise ValueError("schema")
                q,h,t,r,n=data
                if type(q) is not int or type(h) is not int or type(n) is not int or not 0<=q<=64 or abs(h)>64 or not 0<=n<=32:raise ValueError("bounded")
                if type(t) is not list or len(t)>64 or any(type(x) is not int or not 0<=x<=64 for x in t):raise ValueError("bounded tape")
                if type(r) is not list or len(r)>64 or any(type(x) is not list or len(x)!=5 or any(type(y) is not int for y in x) or not 0<=min(x[:4]) or max(x[:4])>64 or x[4] not in (-1,0,1) for x in r):raise ValueError("bounded rules")
                if len({tuple(x[:2]) for x in r})!=len(r):raise ValueError("duplicate transition")
                actual=json.loads(self._call("run",json.dumps(data,separators=(",",":"))))
                if actual!=independent_tm(data):raise RuntimeError("oracle mismatch")
                value={"state":actual,"decision":"HALTED" if actual[3] else "UNKNOWN","note":"budget exhaustion is not undecidability/nontermination proof"}
            else:
                modpath=Path(__file__).with_name("upstream_gvm.py")
                if sha(modpath.read_bytes())!=UPSTREAM_HASH:raise RuntimeError("upstream digest")
                spec=spec_from_file_location("infinity_upstream",modpath);m=module_from_spec(spec);spec.loader.exec_module(m)
                raw=m.canonical(data);out=m.to_csv(data);back=m.canonical(m.from_csv(out))
                if len(back)>8192:raise ValueError("byte limit")
                envelope=hex(int.from_bytes(b"\1"+back,"big"));decoded=self._call("decode",envelope)
                if raw!=back or decoded!=raw:raise RuntimeError("roundtrip")
                value={"input_bytes":len(raw),"output_bytes":len(out),"input_sha256":sha(raw),"recovered_sha256":sha(decoded),
                       "csv":out.decode(),"envelope":envelope,"quality":"exact structured supported text roundtrip","market_demand":"UNKNOWN",
                       "financial_settlement":"NONE","net_profit":"UNKNOWN"}
            status="COMPUTATIONALLY_TESTED";reason=None
        except (ValueError,RuntimeError,subprocess.SubprocessError,OSError) as e:
            status="UNKNOWN";value=None;reason=type(e).__name__+": "+str(e)
        child=resource.getrusage(resource.RUSAGE_CHILDREN)
        return {"status":status,"result":value,"reason":reason,"calls_this_run":self.calls-n0,"total_calls":self.calls,
                "elapsed_s":time.perf_counter()-start,"parent_cpu_s":time.process_time()-cpu0,
                "child_cpu_s":child.ru_utime+child.ru_stime-child0.ru_utime-child0.ru_stime,
                "new_cash_spend_observed":0,"all_in_resource_cost":"UNKNOWN; electricity, labor, depreciation unmeasured"}
