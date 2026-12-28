from pathlib import Path
import hashlib, json, subprocess, re, itertools
if not __debug__:
    raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[2]
g=(root/'1317-Hz.sh').read_bytes()
assert len(g)==1317 and hashlib.sha256(g).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def run(src,*args):
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*args],timeout=10)
# G classifies adjacent flows by remembering the previous value in its state.
src=g
for n in range(1,17):
    src=run(src,'quine')
    assert src==g
    rules=[[q,x,x,1 if x>q else 2 if x==q else 3,1] for q in range(n+1) for x in range(1,n+1)]
    for closed in [False,True]:
        tape=list(range(1,n+1)) + ([1] if closed else [])
        # Use symbol n+1 for a zero transfer so the blank (0) halts.
        if closed:
            tape[-1]=n+1
        extra=[[q,n+1,0,3 if q else 2,1] for q in range(n+1)]
        data=[0,0,tape,rules+extra,len(tape)]
        expected=[1]*n + ([3] if closed else [])
        assert json.loads(run(src,'run',json.dumps(data)))==[0 if closed else n,len(tape),[list(x) for x in enumerate(expected)],True]
count=0
for n in range(1,7):
    for f in itertools.product(range(4),repeat=n):
        d=[x-y for x,y in zip(f[1:]+f[:1],f)]
        assert sum(d)==0 and min(d)<=0
        count+=1
print('ST12_RUNTIME_PASSED 16 generations, 32 G tapes,',count,'finite rings',flush=True)
p=Path(__file__).with_name('Flow.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==10
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'ST12\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('ST12_AUDIT_PASSED',len(names),names)
