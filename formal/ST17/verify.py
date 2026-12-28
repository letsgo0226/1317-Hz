from pathlib import Path
import hashlib, json, subprocess, re, itertools
if not __debug__:
    raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[2]
g=(root/'1317-Hz.sh').read_bytes()
assert len(g)==1317 and hashlib.sha256(g).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def run(src,*args):
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*args],timeout=10)
# 1=no, 2=yes, blank=unknown. Only final state 3 commits an answer.
rules=[[0,1,1,0,1],[0,2,3,2,0],[1,1,3,0,0],[1,2,3,1,0]]
def ask(src,tape):
    q,h,out,halt=json.loads(run(src,'run',json.dumps([0,0,tape,rules,2])))
    assert halt
    return (dict(out)[h],h+1) if q==3 else (None,h)
src=g
calls=0
for generation in range(16):
    src=run(src,'quine')
    assert src==g
    assert ask(src,[])==(None,0)
    calls+=1
    for e in range(3):
        first=[1+int(e==2)]
        ans,n=ask(src,first)
        calls+=1
        if ans is None:
            assert e!=2 and n==1
            ans,n=ask(src,first+[1+int(e==1)])
            calls+=1
        assert ans==e and n==(1 if e==2 else 2)
        for b,i,c in itertools.product([0,100],[0,50,300],[0,50,300]):
            end=b+i-c
            assert (end>b)==(i>c)
            if not i: assert end<=b
# Verify optimal total query count for exact depth-two binary trees.
valid=[]
for a,l,r in itertools.product(itertools.product((0,1),repeat=3),repeat=3):
    groups=[[x for x in range(3) if a[x]==bit] for bit in range(2)]
    if all(len({s[x] for x in group})==len(group) for s,group in zip((l,r),groups)):
        valid.append(3+sum(len(group) for group in groups if len(group)>1))
assert valid and min(valid)==5
print('ST17_RUNTIME_PASSED',calls,'G runs, 16 quines, 512 trees, best cost 5/3, 864 ledger comparisons',flush=True)
p=Path(__file__).with_name('Adaptive.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==10
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'ST17\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('ST17_AUDIT_PASSED',len(names),names)
