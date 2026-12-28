"""Hard default policy; no runtime enabling of real or external capabilities."""
from dataclasses import dataclass
POLICY={'NETWORK':False,'LIVE_PAYMENTS':False,'REAL_TRADING':False,'AUTO_DEPLOY':False,
        'PRIVILEGE_ESCALATION':False,'UNBOUNDED_REPLICATION':False,'HUMAN_OVERRIDE':True,'AUDIT_LOG':True}
@dataclass(frozen=True)
class Candidate:
    name:str
    gross_lower:int|None
    cost_upper:int|None
    quality_pass:bool
    authorized:bool
    resources:bool
def rank(candidates):
    from .upstream.evolution import Candidate as PriorCandidate, rank as prior_rank
    if len(candidates)>16: raise ValueError('candidate cap')
    return prior_rank([PriorCandidate(c.name,c.gross_lower,c.cost_upper,c.quality_pass,c.authorized,c.resources) for c in candidates])

def gate(authorized, stopped, remaining):
    if type(authorized)!=bool or not authorized or stopped or remaining<=0:
        raise PermissionError('denied or stopped or exhausted')
