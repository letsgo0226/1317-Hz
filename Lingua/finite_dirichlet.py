#!/usr/bin/env python3
"""Research-only finite Dirichlet correspondence: exact rational evaluations, no analytic continuation or OCR improvement proof."""
import json,time
from fractions import Fraction as F
from pathlib import Path

def encode(data):
    n=len(data)
    if n>12:raise ValueError('bounded 12 bytes')
    return [sum((F(a,j**t) for j,a in enumerate(data,1)),F(0)) for t in range(n)]

def decode(v):
    n=len(v)
    if n>12:raise ValueError('bounded 12 samples')
    a=[[F(1,j**t) for j in range(1,n+1)]+[v[t]] for t in range(n)]
    for i in range(n):
        q=next(j for j in range(i,n) if a[j][i]);a[i],a[q]=a[q],a[i]
        d=a[i][i];a[i]=[x/d for x in a[i]]
        for j in range(n):
            if i!=j:
                d=a[j][i];a[j]=[x-d*y for x,y in zip(a[j],a[i])]
    x=[r[-1] for r in a]
    if any(q.denominator!=1 or not 0<=q<=255 for q in x):raise ValueError('invalid coefficients')
    return bytes(int(q) for q in x)

def main():
    cases=[b'',b'\x00',b'score',b'stone',b'123456789012',b'\xff\x00\x01', '文字'.encode(), 'αβγ'.encode()]
    cases += [bytes([a,b]) for a in (0,1,127,255) for b in (0,1,127,255)]
    t=time.perf_counter();d=[decode(encode(x))==x for x in cases];duration=time.perf_counter()-t
    t=time.perf_counter(); b=[int.from_bytes(b'\x01'+x,'big').to_bytes(len(x)+1,'big')[1:]==x for x in cases];direct=time.perf_counter()-t
    identical_measurement=b'stone'; assert decode(encode(identical_measurement))==identical_measurement and identical_measurement!=b'score'
    o={'cases':len(cases),'dirichlet_roundtrips':sum(d),'integer_reference_roundtrips':sum(b),'dirichlet_elapsed_seconds':duration,'integer_elapsed_seconds':direct,'wrong_candidate_retained':True,'scope':'Finite exact rational map, distinct nodes 1/j; no OCR improvement and no continuous analytic continuation tested.'}
    print(json.dumps(o,indent=2));assert all(d) and all(b)
if __name__=='__main__':main()
