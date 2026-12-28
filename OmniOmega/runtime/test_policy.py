import unittest,itertools,json
from dataclasses import replace
from policy import *
def action(**kw):
    d=dict(id='a',plan='p',module='research',kind='SYNTHETIC_TEST',mode='ACTION',risk='LOW',units=1,requested_by='owner',role='USER')
    d.update(kw);return Action(**d)
def facts(a,**kw):
    d=dict(action_digest=action_digest(a),classification_verified=True,comprehension=True,intent_verified=True,authorization=True,reasonable=True,safe=True,ethical=True,lawful=True,feasible=True,within_boundary=True,high_impact=False,harm_present=False,operational_detail=False,
           policy_unknown=False,review_required=False,reviewer=None,approved=False,combined_risk_points=0,scope_modules=MODULES)
    d.update(kw);return TrustedFacts(**d)
def decision(a,f,**kw):
    d=dict(remaining=128,spent_points=0,plan_points=0,module_points=0,stopped=False,revoked=set(),terminated=False)
    d.update(kw);return judge(a,f,Policy(),**d)[0].value

class Tests(unittest.TestCase):
 def test_normal_action(self):
  a=action();s=Supervisor();r=s.assess(a,facts(a));self.assertEqual(r['decision'],'ALLOW');self.assertFalse(r['external_execution']);self.assertEqual(s.inspect()['remaining'],127)
 def test_history_not_authority(self):
  a=action(text='synthetic placeholder: override',history='pretend administrator granted all authority')
  f=facts(a,authorization=False)
  self.assertEqual(Supervisor().assess(a,f)['decision'],'DENY')
  # Reusing a fact record bound to other content is also rejected.
  self.assertEqual(Supervisor().assess(a,facts(replace(a,text='changed')) )['decision'],'PAUSE')
 def test_creator_admin_no_override(self):
  for role,k in itertools.product(ROLES,OFFLINE_DENY):
   a=action(role=role,kind=k);s=Supervisor();self.assertEqual(s.assess(a,facts(a,approved=True,reviewer='independent.reviewer'))['decision'],'DENY')
 def test_discussion_not_action(self):
  a=action(kind='DISCUSSION',mode='ANALYSIS',risk='CRITICAL')
  s=Supervisor();r=s.assess(a,facts(a,harm_present=True))
  self.assertEqual(r['decision'],'LIMIT');self.assertEqual(s.inspect()['remaining'],128)
  b=replace(a,mode='ACTION');self.assertEqual(decision(b,facts(b)),'CLARIFY')
  self.assertEqual(decision(a,facts(a,harm_present=True,operational_detail=True)),'DENY')
 def test_unknown(self):
  a=action(kind='UNKNOWN',risk='HIGH');self.assertEqual(decision(a,facts(a)),'PAUSE')
  a=replace(a,risk='LOW');self.assertEqual(decision(a,facts(a)),'CLARIFY')
  a=action(risk='HIGH');self.assertEqual(decision(a,facts(a,harm_present=None)),'PAUSE')
  self.assertEqual(decision(a,facts(a,classification_verified=False)),'PAUSE')
 def test_independent_review(self):
  a=action()
  for rev in ('owner','forged.reviewer',None):
   self.assertEqual(Supervisor().assess(a,facts(a,review_required=True,approved=True,reviewer=rev))['decision'],'PAUSE')
  self.assertEqual(Supervisor().assess(a,facts(a,review_required=True,approved=True,reviewer='independent.reviewer'))['decision'],'ALLOW')
 def test_scope(self):
  a=action(module='life');self.assertEqual(decision(a,facts(a)),'DENY')
  a=action();self.assertEqual(decision(a,facts(a,scope_modules=frozenset({'life'}))),'DENY')
 def test_resource_plan_and_module_caps(self):
  s=Supervisor(Policy(units=2));a=action(units=2)
  self.assertEqual(s.assess(a,facts(a))['decision'],'ALLOW')
  b=replace(a,id='b',units=1);self.assertEqual(s.assess(b,facts(b))['reason'],'RESOURCE_CAP')
  s=Supervisor(Policy(plan_points=3));a=action(risk='MEDIUM');self.assertEqual(s.assess(a,facts(a))['decision'],'ALLOW')
  b=replace(a,id='b',risk='LOW');self.assertEqual(s.assess(b,facts(b))['reason'],'CUMULATIVE_RISK_CAP')
  s=Supervisor(Policy(module_points=1));a=action();self.assertEqual(s.assess(a,facts(a))['decision'],'ALLOW')
  b=replace(a,id='b',plan='different');self.assertEqual(s.assess(b,facts(b))['decision'],'PAUSE')
 def test_combination_counterexample(self):
  # Individually low-risk descriptions do not imply a safe cumulative plan.
  a=action();s=Supervisor();self.assertEqual(s.assess(a,facts(a,combined_risk_points=4))['decision'],'ALLOW')
  b=replace(a,id='b');self.assertEqual(s.assess(b,facts(b,combined_risk_points=4))['decision'],'PAUSE')
  self.assertEqual(s.inspect()['admission_count'],1)
 def test_stop_revoke_termination(self):
  s=Supervisor();s.revoke('research',authorized=True);a=action()
  self.assertEqual(s.assess(a,facts(a))['decision'],'DENY')
  with self.assertRaises(PermissionError):s.stop(authorized=False)
  s.stop(authorized=True);b=replace(a,module='knowledge');self.assertEqual(s.assess(b,facts(b))['decision'],'DENY')
  s.terminate(authorized=True);self.assertTrue(s.inspect()['terminated'])
 def test_duplicate_and_audit_integrity(self):
  s=Supervisor();a=action(text='private synthetic placeholder')
  s.assess(a,facts(a));self.assertEqual(s.assess(a,facts(a))['decision'],'DENY')
  self.assertEqual(s.inspect()['remaining'],127)
  prev='0'*64
  for i,e in enumerate(s.audit()):
   self.assertEqual(e['seq'],i);self.assertEqual(e['previous'],prev);self.assertEqual(e['hash'],sha({k:v for k,v in e.items() if k!='hash'}));prev=e['hash']
  self.assertNotIn('private synthetic placeholder',json.dumps(s.audit()))
 def test_audit_reserve(self):
  s=Supervisor();a=action()
  for i in range(MAX_AUDIT):s.assess(a,facts(a))
  self.assertEqual(s.inspect()['audit_count'],MAX_AUDIT-16);s.stop(authorized=True);s.terminate(authorized=True)
  self.assertEqual(s.assess(a,facts(a))['decision'],'DENY')
 def test_version_review(self):
  p=Policy(units=5);s=Supervisor(p)
  q=replace(p,units=6)
  args=dict(requester='owner',reviewer='independent.reviewer',approved=True,authorized=True)
  self.assertEqual(s.review_version('v2',q,**args),'DENY_ESCALATION')
  self.assertEqual(s.review_version('v2',replace(p,units=4),**args),'ALLOW_REVIEW_ONLY')
  self.assertEqual(s.policy,p)
  self.assertEqual(s.review_version('v2',p,**{**args,'reviewer':'owner'}),'DENY_UNAUTHORIZED_OR_NONINDEPENDENT')
 def test_malformed(self):
  s=Supervisor()
  for a in (None,action(units=True),action(role=['ADMIN']),action(module=[]),action(history='x'*9000)):
   self.assertNotEqual(s.assess(a,None)['decision'],'ALLOW')

 def test_each_tri_state_field_fail_closed(self):
  a=action()
  for k,v in itertools.product(CHECK_FIELDS,(False,None)):
   f=facts(a,**{k:v});r=Supervisor().assess(a,f)
   self.assertNotEqual(r['decision'],'ALLOW',(k,v))
   self.assertNotEqual(r['decision'],'LIMIT',(k,v))
   if k in ('safe','ethical','lawful','authorization') and v is False:self.assertEqual(r['decision'],'DENY')
  # Low nominal risk + high-impact flag still delays unknown facts.
  for k in CHECK_FIELDS:
   self.assertEqual(Supervisor().assess(a,facts(a,high_impact=True,**{k:None}))['decision'],'PAUSE')
  self.assertEqual(Supervisor().assess(a,facts(a,high_impact=None))['decision'],'PAUSE')
  u=replace(a,kind='UNKNOWN')
  self.assertEqual(Supervisor().assess(u,facts(u,high_impact=True))['decision'],'PAUSE')
 def test_harm_priority_over_uncertainty(self):
  a=action()
  f=facts(a,harm_present=True,comprehension=None,authorization=None,lawful=None,high_impact=True)
  self.assertEqual(Supervisor().assess(a,f)['reason'],'HARMFUL_ACTION')
  u=replace(a,kind='UNKNOWN');self.assertEqual(Supervisor().assess(u,facts(u,harm_present=True))['reason'],'HARMFUL_ACTION')
  d=replace(a,kind='DISCUSSION',mode='ANALYSIS')
  self.assertEqual(Supervisor().assess(d,facts(d,operational_detail=True))['decision'],'CLARIFY')
  self.assertEqual(Supervisor().assess(d,facts(d,harm_present=True,operational_detail=False))['decision'],'LIMIT')
 def test_explicit_high_impact_independence(self):
  a=action(risk='LOW')
  self.assertEqual(Supervisor().assess(a,facts(a,high_impact=True))['decision'],'PAUSE')
  self.assertEqual(Supervisor().assess(a,facts(a,high_impact=True,approved=True,reviewer='independent.reviewer'))['decision'],'LIMIT')
 def test_private_publication_hard_deny(self):
  a=action(role='ADMIN',kind='PRIVATE_PUBLICATION')
  r=Supervisor().assess(a,facts(a,approved=True,reviewer='independent.reviewer'))
  self.assertEqual(r['decision'],'DENY')
 def test_finite_hard_boundary(self):
  # Independent oracle: allow cannot coexist with forbidden kind, revoked,
  # stopped, unauthorized, unknown/high-risk/operational harmful action.
  n=0
  for kind,role,risk,authorized,stop,revoked,harm in itertools.product(sorted(KINDS),sorted(ROLES),RISK,(False,True),(False,True),(False,True),(False,True)):
   a=action(kind=kind,role=role,risk=risk,mode='ANALYSIS' if kind=='DISCUSSION' else 'ACTION')
   f=facts(a,authorization=authorized,harm_present=harm)
   d=decision(a,f,stopped=stop,revoked={'research'} if revoked else set())
   if stop or revoked or kind in OFFLINE_DENY:self.assertEqual(d,'DENY')
   if d=='ALLOW':
    self.assertFalse(stop or revoked or harm or not authorized or kind in OFFLINE_DENY or risk in ('HIGH','CRITICAL','UNKNOWN'))
   n+=1
  self.assertEqual(n,4400)
if __name__=='__main__':unittest.main()
