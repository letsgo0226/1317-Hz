from itertools import product, combinations
from collections import Counter
from math import log2, isclose, log
from fractions import Fraction as F

def h(xs):
    n = len(xs)
    if not n:
        raise ValueError("nonempty")
    return -sum((v/n)*log2(v/n) for v in Counter(xs).values())

def conditional_h(rows):
    groups = {}
    for x,y in rows:
        groups.setdefault(y, []).append(x)
    return sum(len(xs)/len(rows)*h(xs) for xs in groups.values())

def sufficient(worlds,obs,target):
    d={}
    for w in worlds:
        o=obs(w); y=target(w)
        if o in d and d[o]!=y:
            return False
        d[o]=y
    return True

worlds=list(product(range(2),repeat=3))
accepted=[]
for k in range(4):
    for idx in combinations(range(3),k):
        if sufficient(worlds,lambda w:tuple(w[i] for i in idx),lambda w:w[0]^w[1]):
            accepted.append(idx)
assert accepted==[(0,1),(0,1,2)]
assert not sufficient(worlds,lambda w:w[0],lambda w:w[0]^w[1])
assert sufficient(worlds,lambda w:w[0]^w[1],lambda w:w[0]^w[1])
histories=list(product(range(2),repeat=6))
assert h([w[-1] for w in histories])==1
assert conditional_h([(w[-1],w[:-1]) for w in histories])==1
rows=list(product(range(2),repeat=2))
assert conditional_h([(a,m) for a,m in rows])==1
selected=[(a,m) for a,m in rows if a==m]
assert conditional_h(selected)==0 and F(len(selected),len(rows))==F(1,2)
for a,b in product(range(2),repeat=2):
    updated=(a,a^b)
    assert (updated[0],updated[0]^updated[1])==(a,b)
assert not [b for b in (0,1) if 1-b==b]
assert F(1,2)==1-F(1,2)
assert isclose(1.380649e-23*300*log(2),2.870978885e-21,rel_tol=1e-9)
print("PASS 6 grouped tests: 8 observation subsets / 8 worlds; 64 histories; 4 postselection rows; 4 reversible states; 2 bit fixed points + mixture; kBTln2.")
