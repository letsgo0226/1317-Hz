"""Finite, non-self-modifying candidate repair; never installs a candidate."""
from itertools import product
import json
from .core import invoke,core_bytes

def evaluate():
    spec=(0,1,1,0) # XOR truth table
    initial=(0,1,1,1) # OR mutant
    cases=[(tuple(row),sum(x!=y for x,y in zip(row,spec))) for row in product((0,1),repeat=4)]
    accepted=[row for row,err in cases if err==0]
    assert len(accepted)==1 and initial!=accepted[0]
    out=[]
    for row in (initial,accepted[0]):
        checks=[]
        for x in range(4):
            rules=[[0,k,1,row[k],0] for k in range(4)]
            obs=json.loads(invoke(core_bytes(),'run',json.dumps([0,0,[x],rules,1])))
            checks.append(obs[2][0][1]==spec[x])
        out.append({'table':row,'matches':checks,'eligible_for_human_review':all(checks)})
    ambiguous=[row for row,err in cases if row[:3]==spec[:3]]
    assert len(ambiguous)==2
    return {'scope':'SIMULATED','candidates':len(cases),'complete_vector_checks':64,
            'actual_G_checks':8,'ambiguous_partial_candidates':len(ambiguous),'results':out,
            'installed':False,'reason':'human approval required; no code change'}
