"""Finite model checking, not actual physical or financial semantics."""
from itertools import product
import json
counts={"kripke_point_valuations":0,"kripke_local_frames":0,
        "causal_maps":0,"causal_start_states":0,"finite_cut":0}
for bits in product((False, True), repeat=4):
    rel=lambda w,v: bits[2*w+v]
    for w in range(2):
        box_valid=True
        diamond_valid=True
        for p in product((False,True),repeat=2):
            box=all(not rel(w,v) or p[v] for v in range(2))
            diamond=any(rel(w,v) and p[v] for v in range(2))
            box_valid &= not box or p[w]
            diamond_valid &= not diamond or p[w]
            counts["kripke_point_valuations"]+=1
        assert box_valid == rel(w,w)
        assert diamond_valid == (not rel(w,1-w))
        counts["kripke_local_frames"]+=1
histogram={}
nonconvergent_unique=0
for f in product(range(3),repeat=3):
    fixed=[x for x in range(3) if f[x]==x]
    histogram[len(fixed)]=histogram.get(len(fixed),0)+1
    counts["causal_maps"]+=1
    for start in range(3):
        x=start; visited=set()
        while x not in visited:
            visited.add(x); x=f[x]
        if len(fixed)==1 and x not in fixed:
            nonconvergent_unique+=1
        counts["causal_start_states"]+=1
assert histogram=={0:8,1:12,2:6,3:1}
assert nonconvergent_unique>0
for a,N,boundary in product(range(1,11),range(1,21),range(5)):
    f=[boundary+i*a for i in range(N+1)]
    assert sum(f[i+1]-f[i] for i in range(N)) == N*a
    assert f[N]-f[0] == N*a
    counts["finite_cut"]+=1
print(json.dumps({"scope":"SYNTHETIC ONLY","checks":counts,
                  "causal_fixed_point_histogram":histogram,
                  "unique_fixed_point_nonconvergent_starts":nonconvergent_unique},sort_keys=True))
