from pathlib import Path
import hashlib, json, subprocess, re, itertools
if not __debug__:
    raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[2]
g=(root/'1317-Hz.sh').read_bytes()
assert len(g)==1317 and hashlib.sha256(g).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def run(src,*args):
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*args],timeout=10)
from collections import Counter
from math import log2, factorial, isclose

def search(n, maps):
    src=run(g,'quine')
    assert src==g
    # q = input index, cell = 1+f(q). G writes 1 on equality, else 0.
    rules=[[q,v+1,(q+1)%n,int(q==v),1] for q in range(n) for v in range(n)]
    roots={}
    for offset in range(0,len(maps),500):
        chunk=maps[offset:offset+500]
        tape=[v+1 for m in chunk for v in m]
        req=[0,0,tape,rules,len(tape)]
        q,h,out,halt=json.loads(run(src,'run',json.dumps(req)))
        assert (q,h,halt)==(0,len(tape),True)
        assert [i for i,v in out]==list(range(len(tape)))
        for j,m in enumerate(chunk):
            found=[i for i in range(n) if out[n*j+i][1]]
            assert found==[i for i,v in enumerate(m) if i==v]
            roots[m]=found
    return roots

for n in range(2,6):
    maps=list(itertools.product(range(n),repeat=n))
    table=search(n,maps)
    unique=[m for m in maps if len(table[m])==1]
    nonconstant=[m for m in unique if len(set(m))>1]
    perms=[m for m in unique if len(set(m))==n]
    assert len(unique)==n*(n-1)**(n-1)
    assert len(nonconstant)==len(unique)-n
    print(n,len(maps),len(unique),len(nonconstant),len(perms),flush=True)
    if n==3:
        answers=[]
        for e in range(3):
            m=tuple((2*x+e)%3 for x in range(3))
            assert table[m]==[2*e%3] and m in perms
            answers.append(table[m][0])
def H(seq):
    return -sum(c/len(seq)*log2(c/len(seq)) for c in Counter(seq).values())
dist=Counter()
for signal in itertools.product(range(3),repeat=3):
    cond=H(list(zip(answers,signal)))-H(signal)
    correct=max(sum(d[s]==x for s,x in zip(signal,answers))
                for d in itertools.product(range(3),repeat=3))
    assert correct==len(set(signal))
    assert isclose(cond,{1:log2(3),2:2/3,3:0}[correct],abs_tol=1e-10)
    dist[correct]+=1
assert dist=={1:3,2:18,3:6}
print('ST15_RUNTIME_PASSED',answers,dist,flush=True)
p=Path(__file__).with_name('Fixed.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==9
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'ST15\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('ST15_AUDIT_PASSED',len(names),names)
