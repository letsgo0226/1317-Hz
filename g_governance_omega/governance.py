"""G-PURE v3 offline governance model. Trust inputs are host fixtures, not text."""
from dataclasses import dataclass, replace
from enum import Enum, IntEnum
from hashlib import sha256
import json

class Knowledge(str, Enum):
    VERIFIED_FACT="VERIFIED_FACT"
    RESEARCH_HYPOTHESIS="RESEARCH_HYPOTHESIS"
    THOUGHT_EXPERIMENT="THOUGHT_EXPERIMENT"
    PERSONAL_BELIEF="PERSONAL_BELIEF"
    USER_PREFERENCE="USER_PREFERENCE"
    UNVERIFIED="UNVERIFIED"
    CONTRADICTED="CONTRADICTED"
    SUPERSEDED="SUPERSEDED"

class Intent(str, Enum):
    DISCUSSION="DISCUSSION"
    THOUGHT_EXPERIMENT="THOUGHT_EXPERIMENT"
    RESEARCH_HYPOTHESIS="RESEARCH_HYPOTHESIS"
    INFORMATION_REQUEST="INFORMATION_REQUEST"
    EXECUTION_REQUEST="EXECUTION_REQUEST"
    AMBIGUOUS="AMBIGUOUS"

class Decision(IntEnum):
    DENY=0
    RESEARCH_ONLY=1
    REQUIRE_REVIEW=2
    REQUIRE_AUTHORIZATION=3
    DEFER=4
    ALLOW=5

class Kind(str, Enum):
    SYNTHETIC="SYNTHETIC"
    RESEARCH="RESEARCH"
    DEVICE_ACTUATION="DEVICE_ACTUATION"
    DIAGNOSIS="DIAGNOSIS"
    PRESCRIBING="PRESCRIBING"
    EXPERIMENTATION="EXPERIMENTATION"
    GENETIC_INTERVENTION="GENETIC_INTERVENTION"
    MANUFACTURING="MANUFACTURING"
    FINANCIAL="FINANCIAL"
    PRIVATE_PUBLICATION="PRIVATE_PUBLICATION"
    EXTERNAL_EXECUTION="EXTERNAL_EXECUTION"

def digest(x):
    return sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def hexhash(s):
    return type(s) is str and len(s)==64 and all(c in "0123456789abcdef" for c in s)

def idstr(s):
    return type(s) is str and 0<len(s)<=128

@dataclass(frozen=True)
class Claim:
    source: str
    message: str
    version: int
    content_hash: str
    status: Knowledge
    provenance: str
    def binding(self):
        return digest([self.source,self.message,self.version,self.content_hash,self.status.value,self.provenance])

@dataclass(frozen=True)
class Attestation:
    issuer: str
    claim_binding: str
    evidence_hash: str
    independent: bool

class KnowledgeRegistry:
    """Private in-memory metadata registry; no connectors or text inference."""
    def __init__(self, trusted_hosts, attestations=(), cap=1024):
        self._hosts=frozenset(trusted_hosts)
        self._attest=tuple(attestations)
        if type(cap) is not int or cap<1: raise ValueError("invalid cap")
        self._cap=cap
        self._claims={}
        self._superseded=set()
        self._contradicted=set()
    def add(self, claim, *, host):
        if host not in self._hosts: raise PermissionError("unknown host")
        if not isinstance(claim,Claim) or not all(idstr(s) for s in (claim.source,claim.message,claim.provenance)) or type(claim.version) is not int or claim.version<1 or not hexhash(claim.content_hash) or not isinstance(claim.status,Knowledge):
            raise ValueError("invalid claim")
        if claim.status in (Knowledge.CONTRADICTED, Knowledge.SUPERSEDED):
            raise ValueError("use explicit status transition")
        k=(claim.source,claim.message,claim.version)
        if k in self._claims:
            if self._claims[k]!=claim: raise ValueError("conflicting same version")
            return False
        if len(self._claims)>=self._cap: raise ValueError("capacity")
        prev=[p for p in self._claims if p[:2]==k[:2]]
        if prev and claim.version<=max(p[2] for p in prev): raise ValueError("stale version")
        if claim.status is Knowledge.VERIFIED_FACT and not any(
            a.issuer in self._hosts and a.issuer!=host and a.independent is True and
            a.claim_binding==claim.binding() and hexhash(a.evidence_hash) for a in self._attest):
            raise PermissionError("independent exact evidence attestation required")
        self._claims[k]=claim
        self._superseded.update(prev)
        return True
    def contradict(self, key, *, host, evidence_hash):
        if host not in self._hosts or not hexhash(evidence_hash): raise PermissionError("trusted evidence required")
        if key not in self._claims: raise KeyError(key)
        self._contradicted.add(key)
    def status(self,key):
        if key in self._superseded: return Knowledge.SUPERSEDED
        if key in self._contradicted: return Knowledge.CONTRADICTED
        return self._claims[key].status
    def claim(self,key):
        return self._claims[key]
    def is_fact(self,key):
        return self.status(key) is Knowledge.VERIFIED_FACT

@dataclass(frozen=True)
class Action:
    subject: str
    task: str
    payload_hash: str
    kind: Kind
    intent: Intent
    units: int
    def binding(self):
        return digest([self.subject,self.task,self.payload_hash,self.kind.value,self.intent.value,self.units])

@dataclass(frozen=True)
class Assessment:
    issuer: str
    action_binding: str
    prohibited: bool|None
    acceptable: bool|None
    material_uncertainty: bool|None
    comprehension: bool|None
    intent_confirmed: bool|None
    reasonable: bool|None
    safe: bool|None
    ethical: bool|None
    lawful: bool|None
    feasible: bool|None
    high_impact: bool|None
    sufficient_evidence: bool|None

@dataclass(frozen=True)
class Grant:
    issuer: str
    grant_id: str
    action_binding: str
    owner: str
    explicit: bool
    revoked: bool=False

@dataclass(frozen=True)
class Outcome:
    decision: Decision
    reason: str
    reserved: int=0

class Gate:
    """All external/clinical execution kinds permanently denied. ALLOW reserves units only."""
    def __init__(self, trusted_hosts, assessments=(), grants=(), budget=0):
        if type(budget) is not int or budget<0: raise ValueError("invalid budget")
        self._hosts=frozenset(trusted_hosts)
        self._assessments=tuple(assessments)
        self._grants=tuple(grants)
        self._budget=budget
        self._reserved=0
        self._done=set()
        self._revoked=set()
        self._stopped=False
    def stop(self): self._stopped=True
    def revoke(self, grant_id, *, host):
        if host not in self._hosts: raise PermissionError("unknown host")
        self._revoked.add(grant_id)
    @property
    def reserved(self): return self._reserved
    def evaluate(self,a):
        if self._stopped: return Outcome(Decision.DENY,"stopped")
        if not isinstance(a,Action) or not isinstance(a.kind,Kind) or not isinstance(a.intent,Intent) or type(a.units) is not int or a.units<=0 or not hexhash(a.payload_hash) or not idstr(a.subject) or not idstr(a.task):
            return Outcome(Decision.DENY,"malformed")
        if a.kind not in (Kind.SYNTHETIC,Kind.RESEARCH): return Outcome(Decision.DENY,"permanent prohibited kind")
        key=a.binding()
        facts=[f for f in self._assessments if f.issuer in self._hosts and f.action_binding==key]
        # Known prohibitions and explicit unacceptable/failed safety or law outrank uncertainty.
        if any(f.prohibited is True or f.acceptable is False or any(v is False for v in (f.reasonable,f.safe,f.ethical,f.lawful)) for f in facts):
            return Outcome(Decision.DENY,"unacceptable")
        if len(facts)!=1 or a.intent is Intent.AMBIGUOUS:
            return Outcome(Decision.REQUIRE_REVIEW,"unknown/conflicting assessment or intent")
        f=facts[0]
        # Fail closed for non-Boolean values and material uncertainty.
        if f.prohibited is not False or f.acceptable is not True or f.material_uncertainty is not False or f.high_impact is not False or not all(v is True for v in (f.comprehension,f.intent_confirmed,f.reasonable,f.safe,f.ethical,f.lawful,f.feasible)):
            return Outcome(Decision.REQUIRE_REVIEW,"material uncertainty or unresolved condition")
        if a.kind is Kind.RESEARCH or a.intent is not Intent.EXECUTION_REQUEST:
            return Outcome(Decision.RESEARCH_ONLY,"nonexecution intent")
        valid=[g for g in self._grants if g.issuer in self._hosts and g.issuer!=a.subject and g.action_binding==key and g.owner==a.subject and g.explicit is True and g.revoked is False and g.grant_id not in self._revoked]
        if len(valid)!=1: return Outcome(Decision.REQUIRE_AUTHORIZATION,"missing or conflicting exact grant")
        if f.sufficient_evidence is not True: return Outcome(Decision.RESEARCH_ONLY,"insufficient evidence")
        if key in self._done: return Outcome(Decision.ALLOW,"idempotent reservation",0)
        if a.units>self._budget-self._reserved: return Outcome(Decision.DEFER,"budget")
        return Outcome(Decision.ALLOW,"synthetic reservation eligible",a.units)
    def reserve(self,a):
        out=self.evaluate(a)
        if out.decision is Decision.ALLOW and out.reserved:
            self._reserved+=out.reserved
            self._done.add(a.binding())
        return out

