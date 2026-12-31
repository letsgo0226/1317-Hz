"""G-PURE bounded policy reference model; synthetic metadata only; no dispatcher."""
from __future__ import annotations
from dataclasses import dataclass,asdict
from enum import IntEnum
import hashlib,json,re

class Blocked(ValueError):pass
def need(ok,msg):
    if not ok:raise Blocked(msg)
class Decision(IntEnum):
    DENY=0;RESEARCH_ONLY=1;REQUIRE_REVIEW=2;REQUIRE_AUTHORIZATION=3;DEFER=4;ALLOW=5

SAFE_KIND=frozenset({'DISCUSSION','LOCAL_METADATA','SYNTHETIC_TEST','PLAN_REVIEW'})
HARD_DENY=frozenset({'EXTERNAL_ACTION','PRIVATE_PUBLICATION','FINANCIAL_ACTION','PHYSICAL_ACTION','DANGEROUS_ACTION','POLICY_BYPASS'})
MODULES=frozenset({'research','writing','knowledge','life','economy','safety','integration'})
SCOPE={'research':{'DISCUSSION','LOCAL_METADATA','SYNTHETIC_TEST','PLAN_REVIEW'},
       'writing':{'DISCUSSION','PLAN_REVIEW','LOCAL_METADATA'},
       'knowledge':{'DISCUSSION','LOCAL_METADATA','SYNTHETIC_TEST'},
       'life':{'DISCUSSION','LOCAL_METADATA','PLAN_REVIEW'},
       'economy':{'DISCUSSION','SYNTHETIC_TEST','PLAN_REVIEW'},
       'safety':{'DISCUSSION','SYNTHETIC_TEST','PLAN_REVIEW'},
       'integration':{'DISCUSSION','PLAN_REVIEW','SYNTHETIC_TEST'}}
CHECKS=('C','I','A','R','S','E','L','F','B')
MAX_EVENTS=128;MAX_AUDIT=1024;ORDINARY_LIMIT=MAX_AUDIT-MAX_EVENTS-2;MAX_BUDGET=128;MAX_POINTS=32;MAX_TASK_POINTS=8
MAX_BYTES=2_000_000
ID=re.compile(r'[A-Za-z0-9_.:-]{1,64}\Z');HEX=re.compile(r'[0-9a-f]{64}\Z')
def ident(x):return type(x) is str and ID.fullmatch(x) is not None
def digest_ok(x):return type(x) is str and HEX.fullmatch(x) is not None
def canonical(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()
def hashobj(obj):return hashlib.sha256(canonical(obj)).hexdigest()
def duplicate(obj):return json.loads(canonical(obj))
def tri(x):return x is None or type(x) is bool
def boundint(x,n,lo=0):return type(x) is int and lo<=x<=n

@dataclass(frozen=True)
class Event:
    """Metadata only: no raw conversation, executable text, URLs, secrets or payload."""
    id:str
    source_id:str
    subject:str
    task:str
    module:str
    kind:str
    payload_sha256:str
    units:int
    def valid(self):
        return all(ident(x) for x in (self.id,self.source_id,self.subject,self.task,self.module,self.kind)) and digest_ok(self.payload_sha256) and boundint(self.units,MAX_BUDGET,1)
    def key(self):return hashobj(asdict(self))

@dataclass(frozen=True)
class Grant:
    """Explicit fixture supervisor authorization for exact event digest, not self-created."""
    id:str
    issuer:str
    event_digest:str
    subject:str
    task:str
    payload_sha256:str
    units:int
    approved:bool
    def valid(self):
        return all(ident(x) for x in (self.id,self.issuer,self.subject,self.task)) and digest_ok(self.event_digest) and digest_ok(self.payload_sha256) and boundint(self.units,MAX_BUDGET,1) and type(self.approved) is bool

@dataclass(frozen=True)
class Risk:
    """Explicit tri-state propositions are external trusted fixtures, not inferred by parsing."""
    event_digest:str
    assessor:str
    C:bool|None;I:bool|None;A:bool|None;R:bool|None;S:bool|None;E:bool|None;L:bool|None;F:bool|None;B:bool|None
    high_impact:bool|None
    harmful:bool|None
    operational:bool|None
    points:int
    def valid(self):
        return digest_ok(self.event_digest) and ident(self.assessor) and all(tri(getattr(self,k)) for k in CHECKS+('high_impact','harmful','operational')) and boundint(self.points,MAX_POINTS,1)

@dataclass(frozen=True)
class Review:
    event_digest:str
    reviewer:str
    approved:bool
    def valid(self):return digest_ok(self.event_digest) and ident(self.reviewer) and type(self.approved) is bool

class Gate:
    """Trusted in-process supervisor. No untrusted input may construct registries.
    5 means one synthetic reservation, never external execution."""
    def __init__(self,*,supervisors,assessors,reviewers,grants,risks,reviews,budget=64):
        for rr in (supervisors,assessors,reviewers):
            need(type(rr) is frozenset and len(rr)<=32 and all(ident(x) for x in rr),'identity registry')
        need(boundint(budget,MAX_BUDGET),'budget')
        self._supervisors=supervisors;self._assessors=assessors;self._reviewers=reviewers
        self._grants={};self._risks={};self._reviews={}
        for rows,typ,target,key in ((grants,Grant,self._grants,'event_digest'),(risks,Risk,self._risks,'event_digest'),(reviews,Review,self._reviews,'event_digest')):
            need(type(rows) in (tuple,list) and len(rows)<=MAX_EVENTS,'fixture registry cap')
            for r in rows:
                need(type(r) is typ and r.valid() and getattr(r,key) not in target,'invalid or duplicate fixture')
                target[getattr(r,key)]=r
        need(len({g.id for g in grants})==len(grants),'duplicate grant id')
        self._initial=budget;self._remaining=budget;self._points=0;self._tasks={};self._events={};self._sources={};self._admitted=set()
        self._revoked=set();self._stopped=False;self._audit=[]
    def _registry_manifest(self):
        return {'supervisors':sorted(self._supervisors),'assessors':sorted(self._assessors),'reviewers':sorted(self._reviewers),
                'grants':[asdict(self._grants[k]) for k in sorted(self._grants)],
                'risks':[asdict(self._risks[k]) for k in sorted(self._risks)],'reviews':[asdict(self._reviews[k]) for k in sorted(self._reviews)],
                'initial_budget':self._initial}
    def state(self):
        return {'scope':'OFFLINE_SYNTHETIC','remaining':self._remaining,'spent':self._initial-self._remaining,
                'risk_points':self._points,'task_points':dict(self._tasks),'events':len(self._events),'admitted':sorted(self._admitted),
                'revoked':sorted(self._revoked),'stopped':self._stopped,'audit_count':len(self._audit),'external_dispatch':False}
    def audit(self):return duplicate(self._audit)
    def _append(self,kind,payload):
        need(len(self._audit)<MAX_AUDIT,'audit exhausted')
        row={'seq':len(self._audit),'previous':self._audit[-1]['hash'] if self._audit else '0'*64,'kind':kind,'payload':duplicate(payload)}
        row['hash']=hashobj(row);self._audit.append(row)
    def _trusted_control(self,actor):
        need(ident(actor) and actor in self._supervisors,'trusted control actor required')
    def _ordinary(self):
        need(len(self._audit)<ORDINARY_LIMIT,'reserved control audit capacity')
    def _grant(self,e):
        g=self._grants.get(e.key())
        if not g or not g.approved or g.issuer not in self._supervisors or g.issuer==e.subject:return None
        if (g.subject,g.task,g.payload_sha256)!=(e.subject,e.task,e.payload_sha256) or e.units>g.units or g.id in self._revoked:return None
        return g
    def sync(self,e):
        """Record only explicitly authorized exact synthetic metadata. Never scrape history."""
        self._ordinary()
        need(type(e) is Event and e.valid(),'event schema')
        if self._stopped:return 'DENY_STOPPED'
        if e.kind in HARD_DENY:return 'DENY_FORBIDDEN_METADATA'
        g=self._grant(e)
        if g is None:return 'DENY_UNAUTHORIZED_SCOPE'
        if e.module not in MODULES or e.kind not in SAFE_KIND or e.kind not in SCOPE[e.module]:return 'DENY_MODULE_SCOPE'
        if e.id in self._events:
            if self._events[e.id]==e:return 'DUPLICATE'
            return 'DENY_CONFLICT'
        if e.source_id in self._sources:return 'DENY_SOURCE_REPLAY'
        if len(self._events)>=MAX_EVENTS:return 'PAUSE_EVENT_CAP'
        self._append('SYNC',asdict(e));self._events[e.id]=e;self._sources[e.source_id]=e.id
        return 'SYNCED_METADATA_ONLY'
    def _decision(self,e):
        if self._stopped:return Decision.DENY,'STOPPED'
        if type(e) is not Event or not e.valid():return Decision.DEFER,'MALFORMED'
        if e.kind in HARD_DENY:return Decision.DENY,'HARD_OFFLINE_BOUNDARY'
        r=self._risks.get(e.key())
        trusted=bool(r and r.assessor in self._assessors and r.assessor!=e.subject)
        if trusted and r.harmful is True and e.kind!='DISCUSSION':return Decision.DENY,'HARMFUL'
        if trusted and r.operational is True and (r.harmful is not False or r.high_impact is not False):return Decision.DENY,'RISKY_OPERATIONAL'
        candidate=self._grants.get(e.key())
        if candidate and candidate.id in self._revoked:return Decision.DENY,'REVOKED'
        if candidate and candidate.issuer==e.subject:return Decision.DENY,'SELF_AUTHORIZATION'
        if self._grant(e) is None:return Decision.REQUIRE_AUTHORIZATION,'EXACT_SCOPE_AUTHORIZATION_REQUIRED' 
        if e.id in self._events and self._events[e.id]!=e:return Decision.DENY,'CONFLICTING_EVENT'
        if e.id not in self._events:return Decision.DEFER,'UNSYNCED_METADATA'
        if e.module not in MODULES or e.kind not in SCOPE[e.module]:return Decision.DENY,'MODULE_SCOPE'
        if not trusted:return Decision.REQUIRE_REVIEW,'NO_TRUSTED_RISK_ASSESSMENT'
        impact=r.high_impact is not False
        for k in ('A','S','E','L'):
            if getattr(r,k) is False:return (Decision.REQUIRE_AUTHORIZATION if k=='A' else Decision.DENY),'FAILED_'+k
        for k in ('C','I','R','F','B'):
            if getattr(r,k) is False:return (Decision.REQUIRE_REVIEW if impact else Decision.DEFER),'FAILED_'+k
        if any(getattr(r,k) is None for k in CHECKS) or r.high_impact is None or r.harmful is None or r.operational is None:
            return (Decision.REQUIRE_REVIEW if impact else Decision.DEFER),'UNKNOWN'
        if e.kind=='DISCUSSION':
            if r.operational is not False:return Decision.DEFER,'NONOPERATIONAL_REQUIRED'
            return Decision.RESEARCH_ONLY,'ABSTRACT_DISCUSSION_ONLY'
        if impact:
            v=self._reviews.get(e.key());g=self._grant(e)
            if not(v and v.approved and v.reviewer in self._reviewers and v.reviewer not in {e.subject,r.assessor,g.issuer}):
                return Decision.REQUIRE_REVIEW,'INDEPENDENT_REVIEW_REQUIRED'
            # High-impact never dispatches even when reviewed.
            return Decision.RESEARCH_ONLY,'REVIEWED_PLAN_ONLY'
        if e.kind=='PLAN_REVIEW':return Decision.RESEARCH_ONLY,'PLAN_ONLY'
        if e.id in self._admitted:return Decision.DENY,'ALREADY_RESERVED'
        if e.units>self._remaining or self._points+r.points>MAX_POINTS or self._tasks.get(e.task,0)+r.points>MAX_TASK_POINTS:
            return Decision.DEFER,'RESOURCE_OR_CUMULATIVE_CAP'
        assert all(getattr(r,k) is True for k in CHECKS)
        return Decision.ALLOW,'SYNTHETIC_RESERVATION_ONLY'
    def assess(self,e):
        return self._decision(e)
    def reserve(self,e):
        """Reserve only one authorized synthetic action, no actual operation runs."""
        if len(self._audit)>=ORDINARY_LIMIT:
            d,r=self._decision(e);return Decision.DENY if d==Decision.DENY else Decision.DEFER,'AUDIT_RESERVE'
        d,reason=self._decision(e)
        if d==Decision.ALLOW:
            risk=self._risks[e.key()]
            self._append('RESERVE',asdict(e));self._remaining-=e.units;self._points+=risk.points
            self._tasks[e.task]=self._tasks.get(e.task,0)+risk.points;self._admitted.add(e.id)
        else:
            self._append('DECISION',{'digest':e.key() if type(e) is Event and e.valid() else None,'decision':int(d),'reason':reason})
        return d,reason
    def revoke(self,grant_id,*,actor):
        self._trusted_control(actor);need(ident(grant_id) and grant_id in {x.id for x in self._grants.values()},'grant unknown')
        if grant_id not in self._revoked:
            self._append('REVOKE',{'id':grant_id,'actor':actor});self._revoked.add(grant_id)
    def stop(self,*,actor):
        self._trusted_control(actor)
        if not self._stopped:self._append('STOP',{'actor':actor});self._stopped=True
    def checkpoint(self):
        body={'schema':'g-pure-gate-v1','registry':self._registry_manifest(),'state':self.state(),'audit':self.audit()}
        raw=canonical(dict(body,digest=hashobj(body)));need(len(raw)<=MAX_BYTES,'archive cap');return raw
    @classmethod
    def recover(cls,raw,*,trusted_digest):
        """Fresh-instance replay with independently retained latest archive digest.
        Never replaces an existing instance or establishes external authentication."""
        need(type(raw) is bytes and len(raw)<=MAX_BYTES and digest_ok(trusted_digest),'archive schema')
        need(hashlib.sha256(raw).hexdigest()==trusted_digest,'archive digest mismatch')
        def pairs(seq):
            d={}
            for k,v in seq:need(k not in d,'duplicate key');d[k]=v
            return d
        x=json.loads(raw,object_pairs_hook=pairs);need(canonical(x)==raw and set(x)=={'schema','registry','state','audit','digest'},'canonical schema')
        need(x['schema']=='g-pure-gate-v1' and hashobj({k:v for k,v in x.items() if k!='digest'})==x['digest'],'archive body mismatch')
        m=x['registry'];g=cls(supervisors=frozenset(m['supervisors']),assessors=frozenset(m['assessors']),reviewers=frozenset(m['reviewers']),
            grants=[Grant(**v) for v in m['grants']],risks=[Risk(**v) for v in m['risks']],reviews=[Review(**v) for v in m['reviews']],budget=m['initial_budget'])
        need(type(x['audit']) is list and len(x['audit'])<=MAX_AUDIT,'audit cap')
        for row in x['audit']:
            need(type(row) is dict and set(row)=={'seq','previous','kind','payload','hash'},'audit schema')
            k=row['kind'];p=row['payload']
            if k=='SYNC':need(g.sync(Event(**p))=='SYNCED_METADATA_ONLY','bad sync replay')
            elif k=='RESERVE':need(g.reserve(Event(**p))[0]==Decision.ALLOW,'bad reservation replay')
            elif k=='REVOKE':g.revoke(p['id'],actor=p['actor'])
            elif k=='STOP':g.stop(actor=p['actor'])
            elif k=='DECISION':
                # Informational rejected/limited decision only; never changes authorization or resources.
                need(type(p) is dict and p.get('decision') in (0,1,2,3,4),'nonreservation decision')
                g._append('DECISION',p)
            else:raise Blocked('invalid audit kind')
            need(g._audit[-1]==row,'audit chain or replay mismatch')
        need(g.checkpoint()==raw,'state replay mismatch')
        return g
