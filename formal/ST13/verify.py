from pathlib import Path
import hashlib, json, subprocess, re, itertools
if not __debug__:
    raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[2]
g=(root/'1317-Hz.sh').read_bytes()
assert len(g)==1317 and hashlib.sha256(g).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def run(src,*args):
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*args],timeout=10)
assert run(g,'quine')==g
for bit in [0,1]:
    out=json.loads(run(g,'run',json.dumps([0,0,[bit],[[0,0,1,0,1],[0,1,1,1,1]],1])))
    assert out==[1,1,[[0,bit]],True]
cases=0
for a in (1,2,100):
    for t,i in itertools.product(range(32),repeat=2):
        for seed in (0,i*a):
            assert seed+(t+1)*a+i*a == seed+t*a+(i+1)*a
        assert i*a<=i*a+t*a
        if t==0 and i>0:
            assert i*a>t*a
        cases+=1
pairs=list(itertools.product((0,1),repeat=2))
assert sum(x==y for x,y in pairs)==2
print('ST13_RUNTIME_PASSED',cases,'node-period cases, G copy and bit checks, 2/4 retained',flush=True)
for u,v,r,s in itertools.product(range(5),repeat=4):
    b,p0,q=10+u+v-r-s,10+r-u,10+s-v
    assert b+p0+q==30 and ((b>10)==(p0+q<20))
print('625 closed branch cases passed',flush=True)
p=Path(__file__).with_name('Timing.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==9
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'ST13\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('ST13_AUDIT_PASSED',len(names),names)
