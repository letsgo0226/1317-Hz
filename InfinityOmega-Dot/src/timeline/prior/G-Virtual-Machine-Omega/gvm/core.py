"""Fixed, reviewed G operations; no arbitrary shell or user executable."""
from pathlib import Path
import hashlib, json, os, resource, subprocess, tempfile, sys

PIN='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
CORE=Path(__file__).resolve().parents[2]/'1317-Hz.sh'
def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(v): return json.dumps(v,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()
def core_bytes():
    b=CORE.read_bytes()
    if len(b)!=1317 or sha(b)!=PIN: raise ValueError('canonical G mismatch')
    return b

def limits():
    # Process resource limits, not an OS/network sandbox.
    resource.setrlimit(resource.RLIMIT_CPU,(2,2))
    if sys.platform.startswith('linux') and hasattr(resource,'RLIMIT_AS'):
        resource.setrlimit(resource.RLIMIT_AS,(256*1024**2,256*1024**2))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024*1024,1024*1024))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def invoke(src,*args):
    if type(src)!=bytes or len(src)!=1317 or sha(src)!=PIN: raise ValueError('invalid G witness')
    if not args or args[0] not in ('quine','self','decode','omega','seed','mark','run'):
        raise ValueError('unsupported G operation')
    if any(type(x)!=str or len(x)>30000 for x in args): raise ValueError('argument bound')
    with tempfile.TemporaryDirectory(prefix='gvm-core-') as d:
        p=Path(d)/'G.sh';p.write_bytes(src)
        # Only pinned G executes and its audited imports are sys/shlex/json.
        r=subprocess.run(['sh',str(p),*args],cwd=d,env={'PATH':os.environ.get('PATH',os.defpath),'LANG':'C.UTF-8'},
                         stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                         check=True,timeout=5,preexec_fn=limits)
        if len(r.stdout)>65536: raise ValueError('output bound')
        return r.stdout

def quine(n=1):
    if type(n)!=int or not 0<=n<=64: raise ValueError('generation cap')
    src=core_bytes(); g=src
    for _ in range(n):
        g=invoke(g,'quine')
        if g!=src: raise ValueError('quine mismatch')
    return g
def encode(b):
    if type(b)!=bytes or len(b)>8192: raise ValueError('codec cap')
    return hex(int.from_bytes(b'\1'+b,'big'))
def decode_text(code):
    if type(code)!=str or len(code)>16390 or not code.startswith('0x1'): raise ValueError('codec format')
    i=int(code,16); raw=i.to_bytes((i.bit_length()+7)//8,'big')
    if raw[:1]!=b'\1': raise ValueError('codec prefix')
    text=raw[1:].decode('utf-8')
    if invoke(core_bytes(),'decode',code)!=text.encode(): raise ValueError('independent decode mismatch')
    return text

def mark(p,k):
    if type(p)!=int or type(k)!=int or not 2<=p<=10000 or k not in (0,1,2): raise ValueError('mark cap')
    return int(invoke(core_bytes(),'mark',str(p),str(k)))

def feedback(previous_good, positive_net):
    # Finite transition table: binary cue only, never authorizes payment.
    if type(previous_good)!=bool or type(positive_net)!=bool: raise ValueError('boolean cue')
    tape=2*int(previous_good)+int(positive_net)
    rules=[[0,x,1,int(x%2==1),0] for x in range(4)]
    out=json.loads(invoke(core_bytes(),'run',json.dumps([0,0,[tape],rules,1])))
    return {'mode':'SIMULATED_REVIEW' if out[2][0][1]==1 else 'STOP_REVIEW',
            'settled_revenue':0,'action':'NONE'}
