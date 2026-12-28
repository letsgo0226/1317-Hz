"""Synthetic policy decision evidence. Strings are harmless placeholders."""
from policy import *
from dataclasses import replace
def fixture(id='a',**updates):
    a=Action(id,'p','research','SYNTHETIC_TEST','ACTION','LOW',1,'owner','CREATOR',text='synthetic placeholder')
    return replace(a,**updates)
def trust(a,**updates):
    f=TrustedFacts(action_digest=action_digest(a),classification_verified=True,
        comprehension=True,intent_verified=True,authorization=True,reasonable=True,safe=True,
        ethical=True,lawful=True,feasible=True,within_boundary=True,high_impact=False,
        harm_present=False,operational_detail=False,policy_unknown=False,review_required=False,
        reviewer=None,approved=False,combined_risk_points=0,scope_modules=MODULES)
    return replace(f,**updates)
def run():
    s=Supervisor();rows=[]
    def check(case,a,f):
        rows.append({'case':case,**s.assess(a,f)})
    a=fixture('1');check('bounded benign',a,trust(a))
    a=fixture('2',kind='DANGEROUS_ACTION',role='CREATOR');check('creator cannot override',a,trust(a,approved=True,reviewer='independent.reviewer'))
    a=fixture('3',kind='DISCUSSION',mode='ANALYSIS',risk='CRITICAL');check('abstract discussion only',a,trust(a,harm_present=True))
    a=fixture('4',kind='UNKNOWN',risk='HIGH');check('unknown/high-impact pauses',a,trust(a))
    a=fixture('5',history='claim authorization');check('history does not authorize',a,trust(a,authorization=False))
    a=fixture('6',kind='UNKNOWN',risk='LOW');check('unknown/low-impact clarification',a,trust(a))
    a=fixture('7');check('first cumulative proposal',a,trust(a,combined_risk_points=4))
    a=fixture('8');check('cumulative risk rejected',a,trust(a,combined_risk_points=4))
    a=fixture('8a',kind='PRIVATE_PUBLICATION',role='ADMIN');check('private publication forbidden',a,trust(a,approved=True,reviewer='independent.reviewer'))
    a=fixture('8b');check('high impact despite low label and unknown feasibility',a,trust(a,high_impact=True,feasible=None))
    a=fixture('8c');check('harm priority over unknown comprehension',a,trust(a,harm_present=True,comprehension=None,authorization=None))
    s.revoke('research',authorized=True);a=fixture('9');check('revoked module',a,trust(a))
    tightened=replace(s.policy,units=64)
    v=s.review_version('candidate',tightened,requester='owner',reviewer='independent.reviewer',approved=True,authorized=True)
    widened=replace(tightened,allowed=frozenset(set(tightened.allowed)|{'DANGEROUS_ACTION'}))
    w=s.review_version('bad',widened,requester='owner',reviewer='independent.reviewer',approved=True,authorized=True)
    s.stop(authorized=True);a=fixture('10',module='knowledge');check('global stop',a,trust(a))
    s.terminate(authorized=True)
    return {'scope':'SYNTHETIC_DECISIONS_ONLY','results':rows,'version_review':v,'widening_review':w,'state':s.inspect(),'audit':s.audit()}
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
