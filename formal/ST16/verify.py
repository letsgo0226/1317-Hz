from pathlib import Path
import hashlib, json, subprocess, re, itertools
if not __debug__:
    raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[2]
g=(root/'1317-Hz.sh').read_bytes()
assert len(g)==1317 and hashlib.sha256(g).hexdigest()=='94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a'
def run(src,*args):
    return subprocess.check_output(['bash','--noprofile','--norc','-c',src,'G',*args],timeout=10)
# Fixed transducer. 1=no information, 2/3=A false/true, 4/5=B false/true,
# 6/7/8=one externally supplied ternary response. 9=end, 0=blank.
rules=[]
for state in range(3):
    for token in range(1,10):
        next_state={1:state,2:state,3:2,4:state,5:1,6:0,7:1,8:2,9:3}[token]
        rules.append([state,token,next_state,(2*state)%3 if token==9 else 0,1])
def read(src,tokens):
    tape=tokens+[9]
    req=[0,0,tape,rules,len(tape)]
    q,h,out,halt=json.loads(run(src,'run',json.dumps(req)))
    assert (q,h,halt)==(3,len(tape),True)
    return out[-1][1]
def oracle(e,x):
    return (2*x+e)%3
src=g
count=0
for n in (1,2,4,8,16):
    while count<n:
        src=run(src,'quine')
        assert src==g
        count+=1
    cases=[[],[],[],[]]
    for e in range(3):
        a=2+int(e==2)
        b=4+int(e==1)
        for j,tokens in enumerate(([1]*n,[a]*n,[a]*n+[b],[6+oracle(e,0)])):
            cases[j].append(read(src,tokens))
    scores=[sum(oracle(e,x)==x for e,x in enumerate(answers)) for answers in cases]
    assert scores==[1,2,3,3] and cases[2]==cases[3]==[0,2,1]
    print(n,cases,scores,flush=True)
# Optimal equal-prior deterministic decoders of all Boolean channel pairs.
from itertools import product
channels=list(product(range(2),repeat=3))
perfect=0
for u,v in product(channels,repeat=2):
    keys=[2*x+y for x,y in zip(u,v)]
    best=max(sum(oracle(e,d[k])==d[k] for e,k in enumerate(keys))
             for d in product(range(3),repeat=4))
    assert best==len(set(keys))
    perfect+=int(best==3)
assert perfect==24
print("ST16_RUNTIME_PASSED 16 quines, 60 G tapes, 24/64 separating ordered pairs",flush=True)
p=Path(__file__).with_name('Signal.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==9
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'ST16\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('ST16_AUDIT_PASSED',len(names),names)
