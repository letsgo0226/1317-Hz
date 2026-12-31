"""G-PURE v3 host-only abstract finite optimization and inert counter twin."""
from dataclasses import dataclass
from fractions import Fraction
MAX_CANDIDATES=64
MAX_COMPARISONS=4032
OBJECTIVES=("ClinicalBenefit","Safety","EvidenceQuality","QualityOfLife",
            "FunctionalPreservation","Accessibility","Uncertainty")
CLINICAL_STATUS="NO_ESTABLISHED_OPTIMUM"

@dataclass(frozen=True)
class Candidate:
    key: str
    scores: tuple
    evidence_admissible: bool|None
    safety_admissible: bool|None
    ethics_admissible: bool|None

def admissible(c):
    return (isinstance(c,Candidate)
        and all(g is True for g in (c.evidence_admissible,c.safety_admissible,c.ethics_admissible))
        and type(c.scores) is tuple and len(c.scores)==7
        and all(type(v) is int and 0<=v<=3 for v in c.scores))

def dominates(x,y):
    if not (admissible(x) and admissible(y)):raise ValueError("inadmissible")
    pairs=list(zip(x.scores[:6],y.scores[:6]))+[(y.scores[6],x.scores[6])]
    return all(a>=b for a,b in pairs) and any(a>b for a,b in pairs)

def pareto(candidates,budget=MAX_COMPARISONS):
    if type(budget) is not int or not 0<=budget<=MAX_COMPARISONS: raise ValueError("budget")
    if type(candidates) not in (list,tuple) or len(candidates)>MAX_CANDIDATES:raise ValueError("finite input bound")
    if any(not isinstance(c,Candidate) or type(c.key) is not str or not 1<=len(c.key)<=64 for c in candidates):raise ValueError("record")
    if len({c.key for c in candidates})!=len(candidates):raise ValueError("duplicate key")
    eligible=[c for c in candidates if admissible(c)]
    rejected=sorted(c.key for c in candidates if not admissible(c))
    upper=len(eligible)*(len(eligible)-1)
    out={"clinical_status":CLINICAL_STATUS,"upper_bound":upper,"rejected":rejected}
    if upper>budget:return dict(out,status="BUDGET_EXCEEDED",front=None,comparisons=0)
    front=[];count=0
    for c in eligible:
        bad=False
        for other in eligible:
            if other.key==c.key:continue
            count+=1
            if dominates(other,c):bad=True;break
        if not bad:front.append(c.key)
    return dict(out,status="SYNTHETIC_FRONT" if eligible else "NO_ADMISSIBLE_DATA",
                front=sorted(front),comparisons=count)

# Nonbiological demonstration: an inert virtual counter in 0..8.
# No physiological quantities, actuator, electrical output or treatment policy.
COUNTER_DOMAIN=frozenset(range(9))
MAX_TWIN_STEPS=64
@dataclass(frozen=True)
class Twin:
    possible:frozenset
    time:int=0
    status:str="UNOBSERVED"
    def __post_init__(self):
        if type(self.possible) is not frozenset or any(type(x) is not int or x not in COUNTER_DOMAIN for x in self.possible):
            raise ValueError("counter state")
        if type(self.time) is not int or not 0<=self.time<=MAX_TWIN_STEPS:raise ValueError("counter time")
        if self.status not in ("UNOBSERVED","OBSERVED","UNKNOWN","CONTRADICTED"):raise ValueError("status")
        if (not self.possible)!=(self.status=="CONTRADICTED"):raise ValueError("status inconsistent")
    def estimate(self):
        """Exact conditional minimax center and radius on integer toy-state set."""
        if not self.possible or self.status in ("UNOBSERVED","UNKNOWN"):
            return {"status":self.status,"center":None,"error_upper_bound":None}
        lo,hi=min(self.possible),max(self.possible)
        return {"status":self.status,"center":Fraction(lo+hi,2),
                "error_upper_bound":Fraction(hi-lo,2)}
def update(twin,measurement):
    """Fixed toy drift: next counter differs by at most one. Synthetic reading
    differs by at most one. No input intended as a control action."""
    if not isinstance(twin,Twin) or twin.time>=MAX_TWIN_STEPS:raise ValueError("counter budget")
    if measurement is not None and (type(measurement) is not int or not -1<=measurement<=9):raise ValueError("measurement domain")
    predicted=frozenset(y for x in twin.possible for y in COUNTER_DOMAIN if abs(y-x)<=1)
    retained=predicted if measurement is None else frozenset(y for y in predicted if abs(y-measurement)<=1)
    status="CONTRADICTED" if not retained else ("UNKNOWN" if measurement is None else "OBSERVED")
    return Twin(retained,twin.time+1,status)

