"""Synthetic candidate ranking; NOT an execution engine, prediction or income source."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Candidate:
    name:str
    gross_lower:int|None
    cost_upper:int|None
    quality_pass:bool
    independently_authorized:bool
    resources_available:bool

def rank(candidates):
    if len(candidates)>128: raise ValueError('candidate cap')
    result=[]
    for c in candidates:
        if type(c) is not Candidate: raise ValueError('invalid candidate')
        for n in (c.gross_lower,c.cost_upper):
            if n is not None and (type(n) is not int or not 0<=n<=10**12):raise ValueError('bad amount')
        if not all(type(v) is bool for v in (c.quality_pass,c.independently_authorized,c.resources_available)):
            raise ValueError('bad flags')
        lower=None if c.gross_lower is None or c.cost_upper is None else c.gross_lower-c.cost_upper
        eligible=all((c.quality_pass,c.independently_authorized,c.resources_available)) and lower is not None and lower>0
        result.append({'candidate':c.name,'conditional_net_lower':lower,'eligible_for_simulated_review':eligible,
                       'status':'DEDUCED_CONDITIONALLY' if lower is not None else 'UNKNOWN',
                       'settled_revenue':0,'action':'NONE'})
    return sorted(result,key=lambda x:(not x['eligible_for_simulated_review'],-(x['conditional_net_lower'] or 0),x['candidate']))
