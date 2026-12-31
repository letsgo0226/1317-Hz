"""Finite, read-only arithmetic gate. It cannot execute hardware or external actions."""
import hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parent
G=(ROOT.parent/"1317-Hz.sh") if (ROOT.parent/"1317-Hz.sh").is_file() else ROOT/"1317-Hz.sh"
G_SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
REF="429aa569c3b3a43d4e85219b62c1f46e9129e14d"
SPEC=ROOT/"safety_gate.tm.json"
FLAG_NAMES=("synthetic_only","read_only","permitted_reported","budget_reported","hardware_request","revoked_reported")
EXPECTED=(1,1,1,1,0,0)

def rules():
    return [[q,a,q+1 if a==required else 7,a,1 if a==required else 0]
            for q,required in enumerate(EXPECTED) for a in (0,1)]

def read_spec():
    s=json.loads(SPEC.read_text())
    if s.get("start")!=0 or s.get("accept")!=6 or s.get("reject")!=7 or s.get("transitions")!=rules():raise ValueError("gate integrity")
    return s

def invoke(mode,*args):
    raw=G.read_bytes()
    if len(raw)!=1317 or hashlib.sha256(raw).hexdigest()!=G_SHA:raise ValueError("G integrity")
    return subprocess.run(["sh",str(G),mode,*args],check=True,capture_output=True,timeout=10).stdout

def verify_g():
    raw=G.read_bytes()
    return {"commit":REF,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "quine":invoke("quine")==raw,"self_decode":invoke("decode",invoke("self").decode().strip())==raw,
            "omega":invoke("omega").strip()==b"True"}

def raw_native(flags,steps):
    s=read_spec()
    return json.loads(invoke("run",json.dumps([0,0,list(flags),s["transitions"],steps],separators=(",",":"))))

def verdict(accept,reason,executed=False):
    return {"finite_computation_accepted":accept,"reason":reason,"native_executed":executed,
            "external_authority":False,"hardware_output":False,"external_execution":False}

def evaluate(flags,steps):
    if type(flags) not in (tuple,list) or len(flags)!=6 or any(type(b)!=int or b not in (0,1) for b in flags):
        return verdict(False,"MALFORMED_FLAGS")
    if type(steps)!=int or not 0<=steps<=6:return verdict(False,"MALFORMED_BUDGET")
    try:
        fixed=tuple(flags)
        q,h,t,halted=raw_native(fixed,steps)
        full=(type(q)==int and q==6 and h==6 and halted is True and t==[[i,a] for i,a in enumerate(EXPECTED)])
        if full and fixed==EXPECTED and steps==6:return verdict(True,"SYNTHETIC_COMPUTATION_ONLY",True)
        return verdict(False,"NO_FINITE_ACCEPT",True)
    except (subprocess.SubprocessError,OSError,TypeError,ValueError,KeyError):
        return verdict(False,"NATIVE_OR_INTEGRITY_FAILURE")
