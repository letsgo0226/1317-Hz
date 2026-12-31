"""Private host-only metadata adapter, not a platform connector or execution layer."""
from __future__ import annotations
from dataclasses import dataclass,asdict
from datetime import datetime
import hashlib,json,re

MAX_RECORDS=256;MAX_GOALS=128;MAX_AUDIT=1024;MAX_BYTES=2_000_000
ID=re.compile(r'[A-Za-z0-9_.:~\-]{1,256}\Z')
HEX=re.compile(r'[0-9a-f]{64}\Z')
PROVENANCE={'SYNTHETIC_FIXTURE','HOST_EXPORTED_METADATA'}
PURPOSES=frozenset({'PRIVATE_METADATA','CANDIDATE_GOAL','CONFIRMED_GOAL'})
SCOPES=frozenset({'writing','mathematics','software','knowledge','health_research','finance_research','education','creative','safety','other_research'})
class Blocked(ValueError):pass
def need(v,msg):
    if not v:raise Blocked(msg)
def iid(v):return type(v) is str and ID.fullmatch(v) is not None
def hex64(v):return type(v) is str and HEX.fullmatch(v) is not None
def timestamp(v):
    if type(v) is not str or len(v)>48:return False
    try:
        t=datetime.fromisoformat(v.replace('Z','+00:00'));return t.tzinfo is not None and 'T' in v
    except ValueError:return False
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()
def digest(x):return hashlib.sha256(canon(x)).hexdigest()
def clone(x):return json.loads(canon(x))

@dataclass(frozen=True)
class Record:
    SourceID:str
    MessageID:str
    Timestamp:str
    Version:int
    ContentHash:str
    Provenance:str
    Authorization:str
    RevocationStatus:str
    def valid(self):
        return (all(iid(v) for v in (self.SourceID,self.MessageID,self.Authorization))
            and timestamp(self.Timestamp) and type(self.Version) is int and 1<=self.Version<=10**9
            and hex64(self.ContentHash) and type(self.Provenance) is str and self.Provenance in PROVENANCE
            and self.RevocationStatus in ('ACTIVE','REVOKED'))
    def key(self):return (self.SourceID,self.MessageID,self.Version)
    def lineage(self):return (self.SourceID,self.MessageID)
    def binding(self):
        # Revocation is a monotone host control, not part of immutable source binding.
        p=asdict(self);p.pop('RevocationStatus');return digest(p)

@dataclass(frozen=True)
class Access:
    """External host grant, not a string in the message or source content."""
    grant_id:str
    issuer:str
    owner:str
    record_binding:str
    purposes:frozenset[str]
    approved:bool
    revoked:bool=False
    def valid(self):
        return all(iid(v) for v in (self.grant_id,self.issuer,self.owner)) and hex64(self.record_binding) and type(self.purposes) is frozenset and self.purposes<=PURPOSES and type(self.approved) is bool and type(self.revoked) is bool

@dataclass(frozen=True)
class Goal:
    goal_id:str
    source_id:str
    message_id:str
    version:int
    record_binding:str
    owner:str
    scope:str
    summary_hash:str
    thought_experiment:bool
    def valid(self):
        return all(iid(v) for v in (self.goal_id,self.source_id,self.message_id,self.owner)) and type(self.version) is int and 1<=self.version<=10**9 and hex64(self.record_binding) and hex64(self.summary_hash) and type(self.scope) is str and self.scope in SCOPES and type(self.thought_experiment) is bool
    def key(self):return (self.source_id,self.message_id,self.version)
    def binding(self):return digest(asdict(self))

@dataclass(frozen=True)
class Confirmation:
    """Separate host-verified representation of the owner's explicit goal confirmation."""
    confirmation_id:str
    host_issuer:str
    owner:str
    goal_binding:str
    permitted_scope:str
    explicit:bool
    revoked:bool=False
    def valid(self):
        return all(iid(v) for v in (self.confirmation_id,self.host_issuer,self.owner)) and hex64(self.goal_binding) and type(self.permitted_scope) is str and self.permitted_scope in SCOPES and type(self.explicit) is bool and type(self.revoked) is bool

class PrivateMetadataStore:
    """Bounded in-process store; no external API, raw content, or automatic authorization.
    Fixture registries are supplied by a trusted host, not inferred from data."""
    def __init__(self,*,trusted_hosts,source_owners,accesses,confirmations=()):
        need(type(trusted_hosts) is frozenset and 1<=len(trusted_hosts)<=32 and all(iid(x) for x in trusted_hosts),'host registry')
        need(type(source_owners) is dict and len(source_owners)<=MAX_RECORDS and all(iid(k) and iid(v) for k,v in source_owners.items()),'owner registry')
        self._hosts=trusted_hosts;self._owners=clone(source_owners);self._access={};self._confirm={}
        need(type(accesses) in (tuple,list) and len(accesses)<=MAX_RECORDS,'access cap')
        for a in accesses:
            need(type(a) is Access and a.valid() and a.grant_id not in self._access,'access schema/duplicate')
            self._access[a.grant_id]=a
        need(type(confirmations) in (tuple,list) and len(confirmations)<=MAX_GOALS,'confirmation cap')
        ids=set()
        for c in confirmations:
            need(type(c) is Confirmation and c.valid() and c.confirmation_id not in ids and c.goal_binding not in self._confirm,'confirmation schema/collision')
            self._confirm[c.goal_binding]=c;ids.add(c.confirmation_id)
        self._revoked={a.grant_id for a in accesses if a.revoked}
        self._goal_revoked={c.confirmation_id for c in confirmations if c.revoked}
        self._records={};self._latest={};self._goals={};self._audit=[]
    def _access_for(self,r,purpose='PRIVATE_METADATA'):
        a=self._access.get(r.Authorization)
        return a if (a and a.approved and a.grant_id not in self._revoked and
                     a.issuer in self._hosts and a.issuer!=a.owner and self._owners.get(r.SourceID)==a.owner
                     and a.record_binding==r.binding() and purpose in a.purposes) else None
    def _log(self,kind,payload,control=False):
        limit=MAX_AUDIT if control else MAX_AUDIT-MAX_RECORDS-MAX_GOALS
        need(len(self._audit)<limit,'audit cap')
        e={'seq':len(self._audit),'previous':self._audit[-1]['hash'] if self._audit else '0'*64,'kind':kind,'payload':clone(payload)}
        e['hash']=digest(e);self._audit.append(e)
    def _check_record(self,r,records,latest):
        need(type(r) is Record and r.valid(),'invalid metadata schema')
        need(r.RevocationStatus=='ACTIVE' and self._access_for(r),'access absent/revoked/binding mismatch')
        old=records.get(r.key())
        if old:
            need(old==r,'same source/message/version conflict');return 'DUPLICATE'
        prev=latest.get(r.lineage())
        if prev:
            need(r.Version>prev.Version,'stale or unrecognized historical version')
            # Updated versions may retain original timestamp or move forward, not backward.
            need(datetime.fromisoformat(r.Timestamp.replace('Z','+00:00'))>=datetime.fromisoformat(prev.Timestamp.replace('Z','+00:00')),'timestamp rollback')
        need(len(records)<MAX_RECORDS,'record cap')
        records[r.key()]=r;latest[r.lineage()]=r
        return 'SYNCED_PRIVATE_METADATA_ONLY'
    def merge(self,records):
        """Atomic batch. Rejected/conflicting metadata leaves prior state unchanged."""
        need(type(records) in (list,tuple) and 1<=len(records)<=MAX_RECORDS,'batch cap')
        rs=dict(self._records);latest=dict(self._latest);out=[]
        for r in records:out.append(self._check_record(r,rs,latest))
        # Only newly stored source digests enter the audit. No user content.
        fresh=[r.binding() for r,result in zip(records,out) if result!='DUPLICATE']
        if fresh:self._log('MERGE_METADATA',{'bindings':fresh})
        self._records=rs;self._latest=latest
        return out
    def sync(self,r):return self.merge([r])[0]
    def revoke_access(self,grant_id,*,host):
        need(iid(host) and host in self._hosts and iid(grant_id) and grant_id in self._access,'invalid revocation')
        if grant_id not in self._revoked:self._log('REVOKE_ACCESS',{'grant_id':grant_id,'host':host},True);self._revoked.add(grant_id)
    def revoke_confirmation(self,confirmation_id,*,host):
        need(iid(host) and host in self._hosts and iid(confirmation_id) and confirmation_id in {c.confirmation_id for c in self._confirm.values()},'invalid confirmation revocation')
        if confirmation_id not in self._goal_revoked:self._log('REVOKE_CONFIRMATION',{'confirmation_id':confirmation_id,'host':host},True);self._goal_revoked.add(confirmation_id)
    def records(self):
        # Authorized private view only; revoked records no longer returned at all.
        return [asdict(r) for k,r in sorted(self._records.items()) if self._access_for(r)]
    def _source(self,g,purpose):
        r=self._records.get(g.key())
        return r if r and r.binding()==g.record_binding and self._latest.get(r.lineage())==r and self._access_for(r,purpose) and self._owners[r.SourceID]==g.owner else None
    def propose(self,g):
        need(type(g) is Goal and g.valid(),'invalid goal')
        need(self._source(g,'CANDIDATE_GOAL'),'source stale, binding mismatch or revoked')
        if g.goal_id in self._goals:
            need(self._goals[g.goal_id]==g,'goal ID conflict')
            return 'DUPLICATE'
        need(len(self._goals)<MAX_GOALS,'goal cap')
        self._log('CANDIDATE_GOAL',{'binding':g.binding(),'thought_experiment':g.thought_experiment})
        self._goals[g.goal_id]=g
        return 'CANDIDATE_ONLY'
    def _status(self,g):
        if not self._source(g,'CANDIDATE_GOAL'):return 'REVOKED_STALE_OR_UNAVAILABLE'
        if g.thought_experiment:return 'CANDIDATE_THOUGHT_EXPERIMENT'
        c=self._confirm.get(g.binding())
        if c and c.confirmation_id in self._goal_revoked:return 'REVOKED_CONFIRMATION'
        if not (c and c.explicit and c.host_issuer in self._hosts and c.host_issuer!=g.owner and c.owner==g.owner and c.permitted_scope==g.scope and self._source(g,'CONFIRMED_GOAL')):
            return 'CANDIDATE_NEEDS_EXPLICIT_CONFIRMATION'
        return 'CONFIRMED_GOAL_METADATA_ONLY'
    def goals(self):
        # Source scope may be revoked; do not return stale/blocked summary hashes.
        rows=[]
        for key,g in sorted(self._goals.items()):
            status=self._status(g)
            if status=='REVOKED_STALE_OR_UNAVAILABLE':
                rows.append({'goal_id':key,'status':status,'external_execution':False})
            else:rows.append({'goal':asdict(g),'status':status,'external_execution':False,'execution_authorized':False})
        return rows
    def state(self):
        return {'scope':'PRIVATE_HOST_METADATA_ONLY','records_visible':len(self.records()),'records_retained':len(self._records),
                'goals':self.goals(),'revoked_count':len(self._revoked),'revoked_confirmations':len(self._goal_revoked),
                'audit_count':len(self._audit),'external_execution':False,'private_content_scanned':False}
    def revocations(self):
        # Exact private registry for trusted host auditing, not public export.
        return {'access_grant_ids':sorted(self._revoked),'confirmation_ids':sorted(self._goal_revoked)}
    def audit(self):return clone(self._audit)
