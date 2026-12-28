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
import math
from collections import Counter
maps=list(itertools.product((0,1),repeat=2))
hist=[0,0,0]
perfect=[0,0,0]
def entropy(values):
    return -sum((n/len(values))*math.log2(n/len(values)) for n in Counter(values).values())
src=g
for s,d,f in itertools.product(maps,repeat=3):
    src=run(src,'quine')
    assert src==g
    rules=[[q,x,q+1,m[x],0] for q,m in enumerate([s,d,f]) for x in (0,1)]
    fixed=[]
    correct=[]
    for x in [0,1]:
        state,head,tape,halt=json.loads(run(src,'run',json.dumps([0,0,[x],rules,3])))
        assert [state,head,tape,halt]==[3,0,[[0,f[d[s[x]]]]],True]
        if tape[0][1]==x:
            fixed.append(x)
        correct.append(d[s[x]]==x)
    conditional=entropy([(x,s[x]) for x in (0,1)])-entropy(s)
    assert conditional==(s[0]==s[1])
    hist[len(fixed)]+=1
    if all(correct):
        assert conditional==0 and fixed==[x for x in (0,1) if f[x]==x]
        perfect[len(fixed)]+=1
print("G fixed counts 0/1/2",hist,"perfect subset",perfect,flush=True)
assert hist==[4,56,4] and perfect==[2,4,2]

# Synthetic PayPal-shaped fixtures only. No endpoint, credentials or live settlement.
def model(events):
    seen={}
    captures={}
    refunds={}
    for event in events:
        key,kind,cid,amount=event
        if key in seen:
            if event!=seen[key]: raise ValueError("conflicting event")
            continue
        if type(amount)!=int or amount<=0: raise ValueError("bad cents")
        seen[key]=event
        if kind=="PAYMENT.CAPTURE.PENDING": continue
        if kind=="PAYMENT.CAPTURE.COMPLETED":
            if captures.setdefault(cid,amount)!=amount: raise ValueError("amount conflict")
        elif kind=="PAYMENT.CAPTURE.REFUNDED":
            if cid not in captures or cid in refunds or amount!=captures[cid]:
                raise ValueError("only one full refund supported")
            refunds[cid]=amount
        else: raise ValueError("unsupported")
    return sum(captures.values())-sum(refunds.values())
paid=("E1","PAYMENT.CAPTURE.COMPLETED","C1",300)
pending=("E0","PAYMENT.CAPTURE.PENDING","C1",300)
refund=("E2","PAYMENT.CAPTURE.REFUNDED","C1",300)
for case,expected in [([],0),([pending],0),([paid],300),([paid,paid],300),
                      ([paid,("E3",*paid[1:])],300),([paid,refund],0)]:
    gross=model(case)
    assert gross==expected
    # A correct prediction on the identity loop costs 50 cents in this example.
    assert gross-50==expected-50
    print("synthetic events",len(case),"net cents",gross-50)
print("ST14_RUNTIME_PASSED 64 maps, 128 G runs, 6 synthetic payment scenarios",flush=True)
p=Path(__file__).with_name('Feedback.lean')
s=p.read_text()
assert not re.search(r'\b(sorry|admit|axiom)\b',s)
names=re.findall(r'^theorem (\w+)',s,re.M)
assert len(names)==8
r=subprocess.run(['lean','-DwarningAsError=true',str(p)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(r.stdout,flush=True)
r.check_returncode()
for name in names:
    rows=re.findall(r"'ST14\."+name+r"'\s+(?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",r.stdout)
    assert len(rows)==1 and set(rows[0].replace(',',' ').split())<={'propext','Classical.choice','Quot.sound'},name
print('ST14_AUDIT_PASSED',len(names),names)
