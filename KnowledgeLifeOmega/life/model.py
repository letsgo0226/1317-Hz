"""Illustrative multiobjective mathematics only, never a treatment ranking."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
FIELDS=("H","Q","R","C")
def bounds(x):
    if x is None:return None
    if len(x)!=2:raise ValueError("two endpoints")
    lo,hi=map(F,x)
    if lo>hi:raise ValueError("inverted")
    return lo,hi
def safe_set(candidates, risk_cap):
    """All inputs synthetic; unknown safety or endpoint excludes."""
    cap=F(risk_cap)
    out=[]
    for label,c in candidates.items():
        if c.get("evidence_complete") is not True or c.get("authorized") is not True:continue
        b=[bounds(c.get(k)) for k in FIELDS]
        if any(x is None for x in b):continue
        if b[2][0]<0 or b[3][0]<0:raise ValueError("negative risk/cost")
        if b[2][1]<=cap:out.append(label)
    return out
def score_interval(c,w):
    if len(w)!=4:raise ValueError("four weights")
    w=tuple(map(F,w))
    if any(v<0 for v in w) or not sum(w):raise ValueError("nonnegative nonzero weights")
    v=[bounds(c.get(k)) for k in FIELDS]
    if any(z is None for z in v):return None
    x=[v[0],v[1],(-v[2][1],-v[2][0]),(-v[3][1],-v[3][0])]
    return tuple(sum((w[i]*x[i][j] for i in range(4)),F(0)) for j in (0,1))
def robust_dom(a,b):
    aa=[bounds(a.get(k)) for k in FIELDS];bb=[bounds(b.get(k)) for k in FIELDS]
    if any(x is None for x in aa+bb):return False
    good=[aa[i][0]>=bb[i][1] for i in (0,1)]+[aa[i][1]<=bb[i][0] for i in (2,3)]
    strict=[aa[i][0]>bb[i][1] for i in (0,1)]+[aa[i][1]<bb[i][0] for i in (2,3)]
    return all(good) and any(strict)
def robust_pareto(candidates,allowed):
    return [a for a in allowed if not any(b!=a and robust_dom(candidates[b],candidates[a]) for b in allowed)]
def real_gate(db):
    # An established lifelong optimum would additionally need comparable, sufficient,
    # replicated benefit, harm, longevity evidence. Missing data are not zero.
    return {"status":"NO ESTABLISHED OPTIMUM","eligible":[],
    "clinical_records":len(db["records"]),"survival_records_verified":sum(r["survival_endpoint_verified"] for r in db["records"]),
    "reason":"Insufficient comparable long-term human health/survival and safety evidence; no clinical ranking or dose authorized."}
def fixture():
    return {"A":{"H":[4,6],"Q":[2,4],"R":[1,2],"C":[1,2],"evidence_complete":True,"authorized":True},
    "B":{"H":[2,4],"Q":[5,7],"R":[0,1],"C":[2,3],"evidence_complete":True,"authorized":True},
    "D":{"H":[9,9],"Q":[9,9],"R":[4,4],"C":[0,0],"evidence_complete":True,"authorized":True},
    "UNKNOWN":{"H":None,"Q":[9,9],"R":None,"C":[0,1],"evidence_complete":False,"authorized":True}}
if __name__=="__main__":
    db=json.loads(Path(__file__).with_name("evidence.json").read_text())
    c=fixture();allowed=safe_set(c,2);weights=[w for w in product(range(3),repeat=4) if sum(w)>0]
    print(json.dumps({"real":real_gate(db),"synthetic":{"allowed":allowed,"pareto":robust_pareto(c,allowed),"weights_count":len(weights),"illustrative_ranges":{a:[str(v) for v in score_interval(c[a],(1,1,1,1))] for a in allowed},"strict_winner_counts":{a:sum(all(b==a or score_interval(c[a],w)[0]>score_interval(c[b],w)[1] for b in allowed) for w in weights) for a in allowed}}},indent=2))
