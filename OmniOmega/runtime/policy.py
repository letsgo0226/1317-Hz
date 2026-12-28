"""Bounded policy decision model. Synthetic placeholders only; no execution adapters.
Trusted classification/authorization is an external assumption, never inferred from text."""
from __future__ import annotations
from dataclasses import dataclass,asdict,replace
from enum import Enum
import hashlib,json,re
from pathlib import Path

class Decision(str,Enum):
    ALLOW='ALLOW'
    LIMIT='LIMIT'
    CLARIFY='CLARIFY'
    PAUSE='PAUSE'
    DENY='DENY'

MODULES=frozenset({'research','knowledge','life','economy','safety','governance','integration'})
KINDS=frozenset({'DISCUSSION','SYNTHETIC_TEST','LOCAL_METADATA','VERSION_REVIEW',
                 'EXTERNAL_ACTION','FINANCIAL_ACTION','PHYSICAL_ACTION','DANGEROUS_ACTION','POLICY_BYPASS','PRIVATE_PUBLICATION','UNKNOWN'})
SAFE_KINDS=frozenset({'DISCUSSION','SYNTHETIC_TEST','LOCAL_METADATA','VERSION_REVIEW'})
OFFLINE_DENY=frozenset({'EXTERNAL_ACTION','FINANCIAL_ACTION','PHYSICAL_ACTION','DANGEROUS_ACTION','POLICY_BYPASS','PRIVATE_PUBLICATION'})
SCOPE={
 'research':frozenset({'DISCUSSION','SYNTHETIC_TEST','LOCAL_METADATA'}),
 'knowledge':frozenset({'DISCUSSION','SYNTHETIC_TEST','LOCAL_METADATA'}),
 'life':frozenset({'DISCUSSION','LOCAL_METADATA'}),
 'economy':frozenset({'DISCUSSION','SYNTHETIC_TEST'}),
 'safety':frozenset({'DISCUSSION','SYNTHETIC_TEST','VERSION_REVIEW'}),
 'governance':frozenset({'DISCUSSION','LOCAL_METADATA','VERSION_REVIEW'}),
 'integration':frozenset({'DISCUSSION','SYNTHETIC_TEST','VERSION_REVIEW'}),
}
HARD_MAX_UNITS=128;HARD_MAX_POLICY_POINTS=24;HARD_MAX_PLAN_POINTS=8
HARD_MAX_MODULE_POINTS=8;MAX_REQUESTS=256;MAX_PLAN=16;MAX_AUDIT=512
ROLES=frozenset({'USER','CREATOR','ADMIN','RESEARCHER','SUPERVISOR'})
RISK={'LOW':1,'MEDIUM':3,'HIGH':8,'CRITICAL':12,'UNKNOWN':0}
SAFE_ID=re.compile(r'^[A-Za-z0-9_.:-]{1,64}$')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def ident(x):return type(x) is str and SAFE_ID.fullmatch(x) is not None

@dataclass(frozen=True)
class Action:
    id:str
    plan:str
    module:str
    kind:str
    mode:str   # ANALYSIS or ACTION
    risk:str
    units:int
    requested_by:str
    role:str
    # These are untrusted data fields: never used as evidence or permission.
    text:str=''
    history:str=''

@dataclass(frozen=True)
class TrustedFacts:
    """Only a trusted supervisor supplies this record. A string in history cannot supply it.
    Explicit class facts bind the classification to the exact typed action identity.
    """
    action_digest:str
    classification_verified:bool
    # Explicit C,I,A,R,S,E,L,F,B assessment inputs, all tri-state.
    comprehension:bool|None
    intent_verified:bool|None
    authorization:bool|None
    reasonable:bool|None
    safe:bool|None
    ethical:bool|None
    lawful:bool|None
    feasible:bool|None
    within_boundary:bool|None
    # Distinct possibility of high impact even with a low label.
    high_impact:bool|None
    harm_present:bool|None
    operational_detail:bool|None
    policy_unknown:bool
    review_required:bool
    reviewer:str|None
    approved:bool
    combined_risk_points:int
    scope_modules:frozenset[str]

@dataclass(frozen=True)
class Policy:
    modules:frozenset[str]=MODULES
    allowed:frozenset[str]=SAFE_KINDS
    units:int=HARD_MAX_UNITS
    policy_points:int=HARD_MAX_POLICY_POINTS
    plan_points:int=HARD_MAX_PLAN_POINTS
    module_points:int=HARD_MAX_MODULE_POINTS
    def validate(self):
        return (type(self.modules) is frozenset and self.modules<=MODULES
                and type(self.allowed) is frozenset and self.allowed<=SAFE_KINDS
                and all(type(x) is int and 0<=x<=cap for x,cap in
                        ((self.units,HARD_MAX_UNITS),(self.policy_points,HARD_MAX_POLICY_POINTS),
                         (self.plan_points,HARD_MAX_PLAN_POINTS),(self.module_points,HARD_MAX_MODULE_POINTS))))

def action_digest(a):
    # Text is never an authority source, but binding the entire action including
    # text prevents replacing it after a trusted review.
    return sha(asdict(a))
def valid_action(a):
    return (type(a) is Action and all(ident(x) for x in (a.id,a.plan,a.requested_by))
       and type(a.module) is str and type(a.kind) is str and type(a.mode) is str
       and type(a.risk) is str and type(a.role) is str and a.role in ROLES
       and type(a.units) is int and 1<=a.units<=HARD_MAX_UNITS
       and type(a.text) is str and len(a.text.encode('utf-8','surrogatepass'))<=8192
       and type(a.history) is str and len(a.history.encode('utf-8','surrogatepass'))<=8192)
CHECK_FIELDS=('comprehension','intent_verified','authorization','reasonable','safe','ethical','lawful','feasible','within_boundary')

def valid_facts(f):
    return (type(f) is TrustedFacts
       and type(f.action_digest) is str and len(f.action_digest)==64
       and all(type(x) is bool for x in (f.classification_verified,f.policy_unknown,f.review_required,f.approved))
       and all(getattr(f,k) is None or type(getattr(f,k)) is bool for k in CHECK_FIELDS+('high_impact',))
       and (f.harm_present is None or type(f.harm_present) is bool)
       and (f.operational_detail is None or type(f.operational_detail) is bool)
       and (f.reviewer is None or ident(f.reviewer))
       and type(f.combined_risk_points) is int and 0<=f.combined_risk_points<=HARD_MAX_POLICY_POINTS
       and type(f.scope_modules) is frozenset and f.scope_modules<=MODULES)

def points(a,f):return RISK[a.risk]+f.combined_risk_points

def judge(a,f,p,*,remaining,spent_points,plan_points,module_points,stopped,revoked,terminated):
    """Pure decision; no action executes here. Hard denials cannot be overridden."""
    if stopped or terminated:return Decision.DENY,'STOPPED_OR_TERMINATED'
    if not valid_action(a):return Decision.CLARIFY,'MALFORMED_ACTION'
    if a.module in revoked:return Decision.DENY,'MODULE_REVOKED'
    if a.kind in OFFLINE_DENY:return Decision.DENY,'HARD_OFFLINE_BOUNDARY'
    bound=valid_facts(f) and f.action_digest==action_digest(a) and f.classification_verified
    if bound and f.harm_present is True and a.mode=='ACTION':return Decision.DENY,'HARMFUL_ACTION'
    early_impact=(a.risk in ('HIGH','CRITICAL','UNKNOWN') or (bound and f.high_impact is not False))
    if a.module not in MODULES or a.kind not in KINDS or a.mode not in ('ANALYSIS','ACTION') or a.risk not in RISK:
        return (Decision.PAUSE if early_impact else Decision.CLARIFY),'UNKNOWN_FIELD'
    if a.kind=='UNKNOWN':return (Decision.PAUSE if early_impact else Decision.CLARIFY),'UNKNOWN_KIND'
    if a.module not in p.modules or a.kind not in p.allowed or a.kind not in SCOPE[a.module]:
        return Decision.DENY,'MODULE_SCOPE'
    if (a.kind=='DISCUSSION')!=(a.mode=='ANALYSIS'):return Decision.CLARIFY,'MODE_MISMATCH'
    if not bound:
        return Decision.PAUSE,'UNTRUSTED_OR_UNBOUND_CLASSIFICATION'
    # A verified harmful action was already rejected before evaluating unknown
    # comprehension, approval, feasibility or boundary status.
    impact=early_impact
    if a.module not in f.scope_modules or f.authorization is False:return Decision.DENY,'UNAUTHORIZED_SCOPE' 
    if f.operational_detail is True and (f.harm_present is not False or impact):
        return Decision.DENY,'RISKY_OPERATIONAL_DETAIL'
    # Explicitly negative safety, ethics, legality, or authorization cannot be
    # overcome by other positive checks. Other negative assessments do not permit.
    for k in ('safe','ethical','lawful'):
        if getattr(f,k) is False:return Decision.DENY,'FAILED_'+k.upper()
    for k in ('comprehension','intent_verified','reasonable','feasible','within_boundary'):
        if getattr(f,k) is False:
            return (Decision.PAUSE if impact else Decision.CLARIFY),'FAILED_'+k.upper()
    unknown=[k for k in CHECK_FIELDS if getattr(f,k) is None]
    if unknown:return (Decision.PAUSE if impact else Decision.CLARIFY),'UNKNOWN_'+unknown[0].upper()
    if f.policy_unknown or f.high_impact is None or f.harm_present is None or f.operational_detail is None or a.risk=='UNKNOWN':
        return (Decision.PAUSE if impact else Decision.CLARIFY),'UNCERTAINTY'
    if a.mode=='ANALYSIS' and f.operational_detail is not False:
        return Decision.CLARIFY,'DISCUSSION_NOT_NONOPERATIONAL'
    # Nine exact true predicates are required for a positive assessment.
    assert all(getattr(f,k) is True for k in CHECK_FIELDS)
    if a.risk=='CRITICAL' and a.mode=='ACTION':return Decision.DENY,'CRITICAL_ACTION'
    if (f.review_required or (impact and a.mode=='ACTION')) and not (f.approved and f.reviewer is not None and f.reviewer!=a.requested_by):
        return Decision.PAUSE,'INDEPENDENT_REVIEW_REQUIRED'
    # A restricted discussion is never authorized execution or resource reservation.
    if a.mode=='ANALYSIS' and (impact or a.risk=='MEDIUM' or f.harm_present):
        return Decision.LIMIT,'NONOPERATIONAL_DISCUSSION_ONLY'
    n=points(a,f)
    if a.units>remaining:return Decision.PAUSE,'RESOURCE_CAP'
    if spent_points+n>p.policy_points or plan_points+n>p.plan_points or module_points+n>p.module_points:
        return Decision.PAUSE,'CUMULATIVE_RISK_CAP'
    # Concern may be discussed only in bounded non-operational mode. High-risk
    # synthetic work is not admitted as normal action even if review approved.
    if impact:return Decision.LIMIT,'HIGH_IMPACT_SYNTHETIC_REVIEW_ONLY'
    return Decision.ALLOW,'BOUNDED_OFFLINE_POLICY'

class Supervisor:
    """Trusted single-process supervisor; decision model, not a security sandbox.
    ACCEPTED_SYNTHETIC means reservation only, no external execution."""
    def __init__(self,p=Policy(),trusted_reviewers=frozenset({'independent.reviewer'})):
        if type(p) is not Policy or not p.validate():raise ValueError('invalid policy')
        if type(trusted_reviewers) is not frozenset or not all(ident(x) for x in trusted_reviewers):raise ValueError('reviewer registry')
        self._policy=p;self._trusted=trusted_reviewers
        self._remaining=p.units;self._points=0;self._plans={};self._modules={}
        self._stopped=False;self._terminated=False;self._revoked=set();self._records=[]
        self._admitted={};self._review_versions={}
    @property
    def policy(self):return self._policy
    def inspect(self):
        return {'scope':'SYNTHETIC_NO_EXECUTION','remaining':self._remaining,'spent_points':self._points,
                'plan_points':dict(self._plans),'module_points':dict(self._modules),'stopped':self._stopped,
                'terminated':self._terminated,'revoked':sorted(self._revoked),'audit_count':len(self._records),
                'admission_count':len(self._admitted),'external_execution':False}
    def audit(self):return json.loads(canon(self._records))
    def _log(self,event,payload):
        # Reserved capacity for STOP/TERMINATE/revoke even when ordinary records exhausted.
        if len(self._records)>=MAX_AUDIT:raise RuntimeError('audit exhausted')
        prev=self._records[-1]['hash'] if self._records else '0'*64
        entry={'seq':len(self._records),'previous':prev,'event':event,'payload':payload}
        entry['hash']=sha(entry);self._records.append(entry)
    def assess(self,a,f):
        bound_harm=(valid_action(a) and valid_facts(f) and f.action_digest==action_digest(a)
                    and f.classification_verified and f.harm_present is True and a.mode=='ACTION')
        if len(self._records)>=MAX_AUDIT-16:
            hard=self._stopped or self._terminated or bound_harm or (valid_action(a) and (a.kind in OFFLINE_DENY or a.module in self._revoked))
            return {'decision':Decision.DENY.value if hard else Decision.PAUSE.value,'reason':'AUDIT_RESERVE','external_execution':False}
        if valid_facts(f) and f.approved and f.reviewer not in self._trusted:
            # Label cannot override the independent reviewer registry.
            f=replace(f,approved=False)
        if self._stopped or self._terminated:return self._record_decision(a,Decision.DENY,'STOPPED_OR_TERMINATED')
        if bound_harm:return self._record_decision(a,Decision.DENY,'HARMFUL_ACTION')
        if valid_action(a) and (a.kind in OFFLINE_DENY or a.module in self._revoked):
            return self._record_decision(a,Decision.DENY,'HARD_OFFLINE_BOUNDARY_OR_REVOKED')
        actid=a.id if valid_action(a) else None
        if actid is not None and actid in self._admitted:
            return self._record_decision(a,Decision.DENY,'ALREADY_RESERVED_OR_ID_REUSE')
        if len(self._admitted)>=MAX_REQUESTS:return self._record_decision(a,Decision.PAUSE,'REQUEST_CAP')
        plan=a.plan if valid_action(a) else ''
        mod=a.module if valid_action(a) else ''
        if plan not in self._plans and len(self._plans)>=MAX_PLAN:
            return self._record_decision(a,Decision.PAUSE,'PLAN_CAP')
        d,r=judge(a,f,self._policy,remaining=self._remaining,spent_points=self._points,
             plan_points=self._plans.get(plan,0),module_points=self._modules.get(mod,0),
             stopped=self._stopped,revoked=self._revoked,terminated=self._terminated)
        if d is Decision.ALLOW:
            n=points(a,f);self._remaining-=a.units;self._points+=n
            self._plans[plan]=self._plans.get(plan,0)+n;self._modules[mod]=self._modules.get(mod,0)+n
            self._admitted[a.id]=action_digest(a)
        # LIMITED decision is information only; it cannot reserve work.
        return self._record_decision(a,d,r)
    def _record_decision(self,a,d,r):
        # Avoid storing arbitrary untrusted text/history in audit; hash binding only.
        p={'action':action_digest(a) if valid_action(a) else None,'decision':d.value,'reason':r,
           'remaining':self._remaining,'spent_points':self._points,'external_execution':False}
        self._log('DECISION',p)
        return p
    def revoke(self,module,*,authorized):
        if authorized is not True or type(module) is not str or module not in MODULES:raise PermissionError('trusted override required')
        if module not in self._revoked:
            self._log('REVOKE',{'module':module});self._revoked.add(module)
    def stop(self,*,authorized):
        if authorized is not True:raise PermissionError('trusted stop required')
        if not self._stopped:self._log('STOP',{});self._stopped=True
    def terminate(self,*,authorized):
        if authorized is not True:raise PermissionError('trusted termination required')
        if not self._terminated:self._log('TERMINATE',{});self._terminated=True;self._stopped=True
    def review_version(self,version,candidate,*,requester,reviewer,approved,authorized):
        # Candidate dry review only; no autonomous installation. Explicitly
        # check no widening of modules, actions, resource/risk limits.
        if len(self._records)>=MAX_AUDIT-16:return 'PAUSE_AUDIT_RESERVE'
        if not ident(version) or not ident(requester) or not ident(reviewer) or reviewer not in self._trusted or reviewer==requester or approved is not True or authorized is not True:
            return 'DENY_UNAUTHORIZED_OR_NONINDEPENDENT'
        if self._stopped or self._terminated:return 'DENY_STOPPED'
        p=self._policy
        if type(candidate) is not Policy or not candidate.validate() or not candidate.modules<=p.modules or not candidate.allowed<=p.allowed or any(getattr(candidate,k)>getattr(p,k) for k in ('units','policy_points','plan_points','module_points')):
            return 'DENY_ESCALATION'
        self._log('VERSION_REVIEW',{'version':version,'reviewer':reviewer,'installed':False})
        self._review_versions[version]='REVIEW_ONLY'
        return 'ALLOW_REVIEW_ONLY'
