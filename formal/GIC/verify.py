from pathlib import Path
import hashlib, json, subprocess, re, itertools
if not __debug__:
    raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[2]
g=(root/'1317-Hz.sh').read_bytes()
assert len(g)==1317 and hashlib.sha256(g).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def run(src,*args):
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*args],timeout=10)
from fractions import Fraction
src=g
total=0
for n in range(1,17):
    src=run(src,"quine")
    assert src==g
    assert Fraction(1,1+n*n)<Fraction(1,n)
    # G tests whether the first n cells match the all-zero limit.
    # symbol 1 denotes false, 2 denotes true, blank 0 halts.
    rules=[[0,1,0,1,1],[0,2,1,2,1],[1,1,1,1,1],[1,2,1,2,1]]
    for side in (1,2):
        for width in (n,n+1):
            tape=([1]*n+[side])[:width]
            q,h,out,halt=json.loads(run(src,'run',json.dumps([0,0,tape,rules,width])))
            assert q==int(side==2 and width>n) and h==width and halt
            total+=1
# Fixed-length binary codes: even one bit less loses distinguishability.
for n in range(1,13):
    worlds=range(2**n)
    assert len({x%(2**(n-1)) for x in worlds})==2**(n-1)
# All 4-code decoders to 4-bit worlds, exhibit a missing word for each.
for outputs in itertools.product(range(16),repeat=4):
    missing=sum((1-((x>>i)&1))<<i for i,x in enumerate(outputs))
    assert missing not in outputs
print('GIC_RUNTIME_PASSED',total,'G runs, 16 quines, 65536 decoders',flush=True)
p=Path(__file__).with_name('Model.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==8
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'GIC\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('GIC_AUDIT_PASSED',len(names),names)
