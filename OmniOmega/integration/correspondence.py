"""Finite technology correspondence; mathematical preservation is not authorization."""
from itertools import product
def audit_mapping(src,dst,encode,decode,f1,f2,max_steps=8):
    if type(max_steps) is not int or not 0<=max_steps<=32 or len(src)>256 or len(dst)>512: raise ValueError("bounded model only")
    src=set(src);dst=set(dst)
    if not src or not dst:raise ValueError("nonempty domains")
    if any(encode(x) not in dst or f1(x) not in src for x in src):raise ValueError("bad source typing")
    if any(decode(y) not in src or f2(y) not in dst for y in dst):raise ValueError("bad target typing")
    left_inverse=all(decode(encode(x))==x for x in src)
    injective=len({encode(x) for x in src})==len(src)
    commute=all(encode(f1(x))==f2(encode(x)) for x in src)
    failures=[]
    for x in sorted(src):
        u=x;v=encode(x)
        for k in range(max_steps+1):
            if encode(u)!=v:failures.append((x,k))
            u=f1(u);v=f2(v)
    return {"left_inverse":left_inverse,"injective":injective,"commute":commute,"finite_steps":max_steps,"comparisons":len(src)*(max_steps+1),"failures":failures,"authorization":"NOT_INFERRED"}
def demo():
    return audit_mapping(range(5),range(10),lambda x:2*x,lambda y:y//2,lambda x:(x+1)%5,lambda y:(y+2)%10)
