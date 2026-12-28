"""Bounded private research models; no network, medical advice, actions, or finance."""
from dataclasses import dataclass
from pathlib import Path
import hashlib,json,math,subprocess
EXPECTED="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
CORE=Path(__file__).with_name("1317-Hz.sh")
MAX_BYTES=4096
MAX_N=64
def core_bytes():
    data=CORE.read_bytes()
    if len(data)!=1317 or hashlib.sha256(data).hexdigest()!=EXPECTED: raise ValueError("G integrity failure")
    return data
def g_call(mode,*args):
    if mode not in {"quine","self","decode","omega","seed","mark"}: raise ValueError("unsupported")
    core_bytes()
    if sum(len(x) for x in args)>2*MAX_BYTES+8: raise ValueError("bounded arguments")
    return subprocess.run(["sh",str(CORE),mode,*args],capture_output=True,check=True,timeout=3).stdout
def verify_core(n=4):
    if type(n) is not int or not 0<=n<=MAX_N: raise ValueError("bounded iterations")
    b=core_bytes()
    for _ in range(n): assert g_call("quine")==b
    assert g_call("decode",g_call("self").decode().strip())==b
    assert g_call("omega")==b"True\n"
    return {"sha256":EXPECTED,"bytes":len(b),"quine_calls":n,"note":"finite executions from immutable reference; abstract iteration theorem separate"}
def encode_text(text):
    data=text.encode("utf-8")
    if len(data)>MAX_BYTES: raise ValueError("document block too large")
    return hex(int.from_bytes(b"\x01"+data,"big"))
def decode_via_g(code):
    if not isinstance(code,str) or not code.startswith("0x") or len(code)>2*MAX_BYTES+5: raise ValueError("bad encoding")
    n=int(code,16)
    if n<1 or n.bit_length()>8*(MAX_BYTES+1): raise ValueError("bad encoding")
    b=n.to_bytes((n.bit_length()+7)//8,"big")
    if b[:1]!=b"\x01": raise ValueError("bad sentinel")
    result=g_call("decode",code).decode("utf-8")
    if encode_text(result)!=hex(n): raise ValueError("roundtrip failure")
    return result
def pos(x):
    return math.isfinite(x) and x>0
def nonneg(x):
    return math.isfinite(x) and x>=0
def sol(s):
    if not math.isfinite(s): raise ValueError("finite real only")
    return math.exp(-s)
def probability(s):
    if not nonneg(s): raise ValueError("not a cumulative hazard")
    return sol(s)
def hazard(a,p,t):
    if not (pos(a) and pos(p) and nonneg(t)): raise ValueError("a,p>0 t>=0")
    return a*math.exp(-p*math.log1p(t))
def cumulative(a,p,t):
    if not (pos(a) and pos(p) and nonneg(t)): raise ValueError("a,p>0 t>=0")
    u=math.log1p(t); d=1-p
    if p==1:return a*u
    return a*math.expm1(d*u)/d
def survival(a,p,t):
    return probability(cumulative(a,p,t))
def limit(a,p):
    if not (pos(a) and pos(p)):raise ValueError("a,p>0")
    # Return symbolic log survival too, since binary64 exp can underflow.
    if p<=1:return {"hazard_integral":"infinity","log_survival":"-infinity","survival_limit":0.0,"positive_mathematically":False}
    h=a/(p-1)
    return {"hazard_integral":h,"log_survival":-h,"survival_limit":math.exp(-h),"positive_mathematically":True}
def r1(x):return 1/(1+abs(x))
def r2(x):return 1/(1+x*x)
def enriched(x):return r2(x),x*r2(x)
def invert_enriched(u,v):
    if not pos(u) or not math.isfinite(v):raise ValueError("outside finite chart; boundary cannot invert")
    return v/u
def q1(n,g):
    if type(n)!=int or not pos(g) or g<=1:raise ValueError("n integer, g>1")
    return r1(n*math.log(g))
def q2(n,g):
    if type(n)!=int or not pos(g) or g<=1:raise ValueError("n integer, g>1")
    return r2(n*math.log(g))
def reparameterize(y,a):
    if not(pos(y) and pos(a)):raise ValueError("positive finite values only")
    return math.log(a)-math.log(y)
def synthetic_only_report():
    return {
      "classification":"SIMULATED",
      "medical_decision":"INSUFFICIENT EVIDENCE / NO ESTABLISHED OPTIMUM",
      "core":verify_core(),
      "power_law":[{"a":1,"p":p,"limit":limit(1,p),"finite":[{"t":t,"hazard":hazard(1,p,t),"cumulative":cumulative(1,p,t),"S":survival(1,p,t)} for t in (0,1,10,100,10000)]} for p in (.5,1.,1.5,2.)],
      "regularization":[{"T":t,"R1_at_T":r1(t),"R2_at_T":r2(t),"R1_integral":math.log1p(t),"R2_integral":math.atan(t),"q1_sum":math.fsum(q1(n,2) for n in range(1,t+1)),"q2_sum":math.fsum(q2(n,2) for n in range(1,t+1))} for t in (10,100,1000,10000)],
      "limitations":["mathematical idealizations, not a human hazard fit","positive limit is positive mass at infinity in extended lifetime model; if finite lifetime a.s. survival limit is zero","no observed biomarker or exposure establishes causal survival benefit","exp representation alone tautological; independent restrictions and out-of-sample predictions required","floating approximations, not Lean proof or medical recommendations"]
    }
if __name__=="__main__":
    print(json.dumps(synthetic_only_report(),ensure_ascii=False,indent=2))
