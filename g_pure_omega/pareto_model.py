"""G–PURE–Ω §9: finite synthetic host model; not a clinical decision tool."""
from dataclasses import dataclass
from typing import Optional

MAX_CANDIDATES=64
MAX_COMPARISONS=MAX_CANDIDATES*(MAX_CANDIDATES-1)
OBJECTIVES=("healthspan_benefit","functional_preservation","safety",
            "evidence_quality","accessibility","uncertainty")
@dataclass(frozen=True)
class Candidate:
    key: str
    scores: tuple
    evidence_admissible: Optional[bool]
    safety_admissible: Optional[bool]
    ethics_admissible: Optional[bool]

def admissible(c):
    """Each gate must be explicit True; scores are ordinal synthetic integers."""
    return (all(g is True for g in (c.evidence_admissible,c.safety_admissible,c.ethics_admissible))
            and isinstance(c.scores,tuple) and len(c.scores)==6
            and all(type(x) is int and 0<=x<=3 for x in c.scores))

def dominates(x,y):
    """Both candidates must have passed independent eligibility."""
    if not admissible(x) or not admissible(y): raise ValueError("inadmissible candidate")
    pairs=tuple(zip(x.scores[:5],y.scores[:5]))+((y.scores[5],x.scores[5]),)
    return all(a>=b for a,b in pairs) and any(a>b for a,b in pairs)

def pareto(candidates, *, budget=MAX_COMPARISONS):
    """Fail closed on unknown or malformed evidence; never emit a clinical recommendation."""
    if type(budget) is not int or not 0<=budget<=MAX_COMPARISONS: raise ValueError("invalid budget")
    # Require a finite concrete input, rather than an unbounded iterable.
    if not isinstance(candidates,(list,tuple)) or len(candidates)>MAX_CANDIDATES:
        raise ValueError("candidate limit")
    if any(not isinstance(c,Candidate) or type(c.key) is not str or not c.key or len(c.key)>64 for c in candidates):
        raise ValueError("invalid record")
    if len({c.key for c in candidates})!=len(candidates): raise ValueError("duplicate ID")
    eligible=[c for c in candidates if admissible(c)]
    rejected=sorted(c.key for c in candidates if not admissible(c))
    upper=len(eligible)*(len(eligible)-1)
    if upper>budget:
        return {"status":"BUDGET_EXCEEDED","front":None,"rejected":rejected,
                "comparisons":0,"upper_bound":upper,"clinical_status":"NO_ESTABLISHED_OPTIMUM"}
    comparisons=0
    front=[]
    for c in eligible:
        dominated=False
        for other in eligible:
            if c.key==other.key: continue
            comparisons+=1
            if dominates(other,c):
                dominated=True
                break
        if not dominated: front.append(c.key)
    return {"status":"SYNTHETIC_FRONT" if eligible else "NO_ADMISSIBLE_DATA",
            "front":sorted(front),"rejected":rejected,"comparisons":comparisons,
            "upper_bound":upper,"clinical_status":"NO_ESTABLISHED_OPTIMUM"}

