"""Strict, read-only wrapper around the existing native six-bit gate.
A finite ACCEPT is not authority, a safety assessment, or external permission.
Revocation here is an explicitly supplied synthetic snapshot, not live governance.
"""
from __future__ import annotations
import hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
G=ROOT/"1317-Hz.sh"
SPEC_PATH=ROOT/"g_pure_omega/gate.tm.json"
G_SHA256="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
GATE_BLOB="73acf53e8caec31a3e091843ca07dab178dc5a33"
FLAG_ORDER=("confirmed_goal","authorized_action","permitted_action","safety_check","budget","read_only_research")

def git_blob(b:bytes)->str:
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()

def reference_spec():
    data=SPEC_PATH.read_bytes()
    if git_blob(data)!=GATE_BLOB:raise ValueError("gate pin mismatch")
    s=json.loads(data)
    expected=[]
    for q in range(6):expected.extend([[q,0,7,0,0],[q,1,q+1,1,1]])
    if s["initial_state"]!=0 or s["accept"]!=6 or s["reject"]!=7 or s["transitions"]!=expected:raise ValueError("unexpected gate")
    return s

def invoke_native(payload):
    raw=G.read_bytes()
    if len(raw)!=1317 or hashlib.sha256(raw).hexdigest()!=G_SHA256:raise ValueError("G pin mismatch")
    r=subprocess.run(["sh",str(G),"run",json.dumps(payload,separators=(",",":"))],check=True,capture_output=True,timeout=10)
    return json.loads(r.stdout)

def decision(finite_accept,reason,executed=False,state=None,halted=None):
    return {"finite_accept":finite_accept,"reason":reason,"native_executed":executed,
            "native_state":state,"native_halted":halted,"external_authority":False,"external_execution":False}

def evaluate(flags,steps,*,revoked):
    # Exact bit length and types; Python bool must not be accepted implicitly as int.
    if type(flags) not in (tuple,list) or len(flags)!=6 or any(type(b)!=int or b not in (0,1) for b in flags):
        return decision(False,"MALFORMED_FLAGS")
    if type(steps)!=int or not 0<=steps<=6:return decision(False,"MALFORMED_STEP_BUDGET")
    if revoked is not False:return decision(False,"REVOKED_OR_UNKNOWN")
    frozen=list(flags)
    try:
        s=reference_spec()
        q,h,t,halted=invoke_native([0,0,frozen,s["transitions"],steps])
        # All relevant raw results are checked: full traversal, six explicit ones.
        full=(type(q)==int and q==6 and type(h)==int and h==6 and halted is True and t==[[i,1] for i in range(6)])
        if full and frozen==[1]*6 and steps==6:return decision(True,"FINITE_ACCEPT_ONLY",True,q,halted)
        return decision(False,"NO_FINITE_ACCEPT",True,q,halted)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError):
        return decision(False,"NATIVE_OR_PIN_FAILURE")
