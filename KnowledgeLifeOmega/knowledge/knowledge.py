"""Offline metadata/link gate and synthetic, integer-unit publication funding model.
No book text, network access, real payments, legal determination or grants application."""
from __future__ import annotations
from dataclasses import dataclass,asdict
from pathlib import Path
from urllib.parse import urlsplit
import json
from itertools import product

class Blocked(ValueError):pass
def need(b,msg):
    if not b:raise Blocked(msg)
CAP=10**12
def integer(v):need(type(v) is int and 0<=v<=CAP,'nonnegative bounded integer');return v
SOURCES={'PUBLIC_APPROPRIATION','UNIVERSITY','LIBRARY_CONSORTIUM','PHILANTHROPY','VOLUNTARY_PRINT_SURPLUS'}
LICENSES={'CC0-1.0','CC-BY-4.0','CC-BY-SA-4.0','CC-BY-NC-4.0','CC-BY-ND-4.0','CC-BY-NC-SA-4.0','CC-BY-NC-ND-4.0','PUBLIC_DOMAIN_REVIEWED','UNKNOWN','ALL_RIGHTS_RESERVED'}
def https(url):
    if type(url) is not str:return False
    x=urlsplit(url)
    return x.scheme=='https' and bool(x.hostname) and not x.username and not x.password
def catalog():
    data=json.loads((Path(__file__).parent/'catalog.json').read_text())
    ids=set()
    for b in data:
        need(set(b)=={'id','title','author','year','publisher','url','license','license_url','publisher_free_read','evidence','asset_permissions','verified_metadata'},'metadata schema')
        need(b['id'] not in ids and b['id'] and b['title'] and https(b['url']),'id/url')
        need(b['license'] in LICENSES and https(b['license_url']),'licensing metadata')
        need(type(b['publisher_free_read']) is bool and type(b['verified_metadata']) is bool,'flags')
        ids.add(b['id'])
    return data
def rights(record,action,*,asset_reviewed=False,commercial=False,attribution=False,share_alike=False):
    """Conservative local eligibility policy, not automated license adjudication.
    Publisher-level license alone is never enough to serve arbitrary embedded assets."""
    for v in (asset_reviewed,commercial,attribution,share_alike):need(type(v) is bool,'flag')
    if not record.get('verified_metadata') or not https(record.get('url')):return 'UNKNOWN_BLOCK'
    if action=='METADATA':return 'ALLOW_METADATA'
    if action=='LINK':return 'ALLOW_PUBLISHER_LINK'
    if action=='READ_AT_PUBLISHER':return 'ALLOW_PUBLISHER_LINK' if record.get('publisher_free_read') is True else 'UNKNOWN_BLOCK'
    if action not in ('RESHARE_UNADAPTED','SHARE_ADAPTATION'):return 'UNSUPPORTED_BLOCK'
    lic=record.get('license')
    if lic not in LICENSES or lic in ('UNKNOWN','ALL_RIGHTS_RESERVED'):return 'UNKNOWN_BLOCK'
    # Review is an external human input, not inferred from metadata or free access.
    if asset_reviewed is not True:return 'ASSET_REVIEW_REQUIRED'
    if '-NC-' in lic and commercial:return 'LICENSE_RESTRICTION'
    if '-ND-' in lic and action=='SHARE_ADAPTATION':return 'LICENSE_RESTRICTION'
    if '-BY-' in lic and not attribution:return 'ATTRIBUTION_REQUIRED'
    if '-SA-' in lic and action=='SHARE_ADAPTATION' and not share_alike:return 'SHAREALIKE_REQUIRED'
    return 'CONDITIONALLY_ELIGIBLE_FOR_HUMAN_REVIEW' # never automatically serves content

@dataclass(frozen=True)
class Support:
    reference:str
    source:str
    amount:int
    confirmed:bool
    restricted_to:str|None=None
    def validate(self):
        need(type(self.reference) is str and 0<len(self.reference)<=128,'reference')
        need(self.source in SOURCES,'source');integer(self.amount)
        need(type(self.confirmed) is bool,'confirmation')
        need(self.restricted_to is None or type(self.restricted_to) is str,'restriction')

@dataclass(frozen=True)
class Work:
    id:str
    review:int
    authoring:int
    editing:int
    accessibility:int
    hosting:int
    preservation:int
    governance:int
    reader_support_each:int
    readership:int
    rights_review:bool
    editorial_independence:bool
    transparent_budget:bool
    conflict_cleared:bool
    def cost(self):
        vals=[self.review,self.authoring,self.editing,self.accessibility,self.hosting,self.preservation,self.governance,self.reader_support_each,self.readership]
        for v in vals:integer(v)
        c=sum(vals[:7])+self.reader_support_each*self.readership
        integer(c);return c
    def eligible(self):
        fs=[self.rights_review,self.editorial_independence,self.transparent_budget,self.conflict_cleared]
        need(all(type(f) is bool for f in fs),'governance flags')
        return all(fs)

def simulate(works,supports):
    """Deterministic priority by approved input order; no financial execution.
    Costs include non-reader-side labour; prices are 0 only when budget and gates permit.
    Restricted funding cannot silently subsidize another work. Unconfirmed pledges excluded."""
    need(type(works) is list and type(supports) is list and len(works)<=100 and len(supports)<=100,'count cap')
    need(all(type(w) is Work and type(w.id) is str and w.id for w in works),'work schema')
    need(len({w.id for w in works})==len(works),'duplicate work')
    fund={};refs=set()
    for s in supports:
        need(type(s) is Support,'support schema');s.validate()
        need(s.reference not in refs,'duplicate funding reference');refs.add(s.reference)
        if s.confirmed and s.restricted_to is not None:need(s.restricted_to in {w.id for w in works},'unknown restriction')
        if s.confirmed:fund[s.reference]=[s.restricted_to,s.amount]
    opening=sum(v[1] for v in fund.values());integer(opening)
    out=[]
    for w in works:
        cost=w.cost();eligible=w.eligible()
        avail=sum(v[1] for v in fund.values() if v[0] is None or v[0]==w.id)
        approved=eligible and avail>=cost
        paid=0;alloc={}
        if approved:
            left=cost
            # earmarked before fungible; stable deterministic audit reference.
            for k,(restriction,balance) in sorted(fund.items(),key=lambda kv:(kv[1][0] is None,kv[0])):
                if restriction not in (None,w.id):continue
                use=min(balance,left);fund[k][1]-=use;left-=use
                if use:alloc[k]=use;paid+=use
            assert left==0
        out.append({'id':w.id,'cost':cost,'confirmed_available_before':avail,'funded':approved,
                    'reader_price':0 if approved else None,'mandatory_author_price':0 if approved else None,
                    'unmet_cost':max(0,cost-avail),'governance_pass':eligible,
                    'allocation':alloc,'paid_simulated_units':paid})
    spent=sum(x['paid_simulated_units'] for x in out);remaining=sum(v[1] for v in fund.values())
    assert opening==spent+remaining and remaining>=0
    return {'scope':'SYNTHETIC_ONLY','actual_payment':False,'opening_confirmed':opening,'spent':spent,'remaining':remaining,
            'unconfirmed_excluded':sum(s.amount for s in supports if not s.confirmed),'outcomes':out}
def examples():
    def w(id,r,gate=True):return Work(id,10,25,8,5,2,4,6,1,r,gate,True,True,True)
    return {
      'fully_funded':simulate([w('a',10)],[Support('g','PUBLIC_APPROPRIATION',70,True)]),
      'zero_cash':simulate([w('a',10)],[]),
      'funding_shortfall':simulate([w('a',10)],[Support('g','PUBLIC_APPROPRIATION',69,True)]),
      'rights_unclear':simulate([w('a',10,False)],[Support('g','PUBLIC_APPROPRIATION',100,True)]),
      'reader_growth':simulate([w('a',11)],[Support('g','PUBLIC_APPROPRIATION',70,True)]),
      'mixed':simulate([w('a',10),w('b',10)],[Support('g','PUBLIC_APPROPRIATION',60,True,'b'),Support('l','LIBRARY_CONSORTIUM',120,True),Support('p','PHILANTHROPY',500,False)]),
      'catalog':[{**b,'link_policy':rights(b,'READ_AT_PUBLISHER'),'asset_policy':rights(b,'SHARE_ADAPTATION')} for b in catalog()]
    }
if __name__=='__main__':print(json.dumps(examples(),ensure_ascii=False,sort_keys=True,indent=2))

# Standalone mathematical conditions; these are not charged user prices.
def price_gap(cost,confirmed_support):
    return max(0,integer(cost)-integer(confirmed_support))
def reserve_path(opening,funding,costs):
    integer(opening)
    need(type(funding) is list and type(costs) is list and len(funding)==len(costs)<=100,'horizon')
    balance=opening;path=[balance];running_net=0;min_net=0
    for f,k in zip(funding,costs):
        running_net+=integer(f)-integer(k)
        min_net=min(min_net,running_net)
        balance+=f-k;path.append(balance)
    minimum=max(0,-min_net)
    assert (all(x>=0 for x in path))==(opening>=minimum)
    return {'scope':'SYNTHETIC_ONLY','balance_path':path,'minimum_opening_reserve':minimum,'solvent_all_prefixes':opening>=minimum}
