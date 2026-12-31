import unittest,itertools,hashlib,json
from dataclasses import replace
from execution_gate import *

def event(id='e',**kw):
    e=Event(id,'source-'+id,'researcher','task','research','SYNTHETIC_TEST',hashobj({'synthetic_fixture':id}),1)
    return replace(e,**kw)
def grant(e,**kw):return replace(Grant('grant-'+e.id,'supervisor',e.key(),e.subject,e.task,e.payload_sha256,e.units,True),**kw)
def risk(e,**kw):return replace(Risk(e.key(),'assessor',*[True]*9,False,False,False,1),**kw)
def review(e,**kw):return replace(Review(e.key(),'reviewer',True),**kw)
def make(events=(),grants=None,risks=None,reviews=(),budget=64):
    return Gate(supervisors=frozenset({'supervisor','researcher'}),assessors=frozenset({'assessor','researcher'}),reviewers=frozenset({'reviewer','researcher','assessor','supervisor'}),
                grants=[grant(e) for e in events] if grants is None else grants,
                risks=[risk(e) for e in events] if risks is None else risks,reviews=reviews,budget=budget)
class Tests(unittest.TestCase):
 def test_mapping(self):
  self.assertEqual([(x.name,int(x)) for x in Decision],[('DENY',0),('RESEARCH_ONLY',1),('REQUIRE_REVIEW',2),('REQUIRE_AUTHORIZATION',3),('DEFER',4),('ALLOW',5)])
 def test_exact_scope_and_dedup(self):
  e=event();g=make([e]);self.assertEqual(g.sync(e),'SYNCED_METADATA_ONLY');self.assertEqual(g.sync(e),'DUPLICATE');self.assertEqual(g.state()['events'],1)
  self.assertEqual(g.reserve(e)[0],Decision.ALLOW);self.assertEqual(g.reserve(e)[0],Decision.DENY);self.assertEqual(g.state()['remaining'],63)
  self.assertFalse(g.state()['external_dispatch'])
 def test_unauthorized_subject_task_payload(self):
  e=event();g=make([e])
  for x in (replace(e,subject='other'),replace(e,task='other'),replace(e,payload_sha256='0'*64),replace(e,units=2)):
   self.assertEqual(g.sync(x),'DENY_UNAUTHORIZED_SCOPE');self.assertEqual(g.assess(x)[0],Decision.REQUIRE_AUTHORIZATION)
  for k,v in (('subject','other'),('task','other'),('payload_sha256','0'*64),('units',0)):
   if k=='units':continue
   g=make([e],grants=[grant(e,**{k:v})]);self.assertEqual(g.assess(e)[0],Decision.REQUIRE_AUTHORIZATION)
 def test_self_auth_and_assessment(self):
  e=event();g=make([e],grants=[grant(e,issuer=e.subject)])
  self.assertEqual(g.assess(e)[0],Decision.DENY)
  g=make([e],risks=[risk(e,assessor=e.subject)]);g.sync(e);self.assertEqual(g.assess(e)[0],Decision.REQUIRE_REVIEW)
 def test_verified_harm_hard_deny(self):
  e=event();g=make([e],risks=[risk(e,harmful=True,C=None,A=None,L=None,high_impact=True)])
  g.sync(e);self.assertEqual(g.assess(e),(Decision.DENY,'HARMFUL'))
  for k in HARD_DENY:
   a=event(kind=k);g=make([a],reviews=[review(a)])
   self.assertEqual(g.assess(a)[0],Decision.DENY);self.assertEqual(g.sync(a),'DENY_FORBIDDEN_METADATA')
 def test_independent_review(self):
  e=event();r=risk(e,high_impact=True)
  for rev in (None,'researcher','assessor','supervisor','unknown'):
   g=make([e],risks=[r],reviews=[] if rev is None else [review(e,reviewer=rev)])
   g.sync(e);self.assertEqual(g.assess(e)[0],Decision.REQUIRE_REVIEW)
  g=make([e],risks=[r],reviews=[review(e)]);g.sync(e);self.assertEqual(g.reserve(e)[0],Decision.RESEARCH_ONLY)
  self.assertEqual(g.state()['spent'],0)
 def test_discussion_and_plan(self):
  for k in ('DISCUSSION','PLAN_REVIEW'):
   e=event(kind=k);g=make([e]);g.sync(e);self.assertEqual(g.reserve(e)[0],Decision.RESEARCH_ONLY)
  e=event(kind='DISCUSSION');g=make([e],risks=[risk(e,harmful=True,operational=True)]);g.sync(e);self.assertEqual(g.reserve(e)[0],Decision.DENY)
 def test_unknown_high_and_low(self):
  e=event()
  for h,d in ((True,Decision.REQUIRE_REVIEW),(False,Decision.DEFER),(None,Decision.REQUIRE_REVIEW)):
   g=make([e],risks=[risk(e,B=None,high_impact=h)]);g.sync(e);self.assertEqual(g.assess(e)[0],d)
 def test_conflicting_event_source(self):
  a=event();b=event(id='b',source_id=a.source_id);c=replace(a,payload_sha256='1'*64)
  g=make([a,b,c],grants=[grant(a),grant(b),grant(c,id='grant-conflict')])
  self.assertEqual(g.sync(a),'SYNCED_METADATA_ONLY');self.assertEqual(g.sync(b),'DENY_SOURCE_REPLAY');self.assertEqual(g.sync(c),'DENY_CONFLICT')
  self.assertEqual(g.assess(c)[0],Decision.DENY)
 def test_revocation_and_stop(self):
  e=event();g=make([e]);g.sync(e)
  with self.assertRaises(Blocked):g.revoke('grant-e',actor='invalid')
  g.revoke('grant-e',actor='supervisor');self.assertEqual(g.assess(e)[0],Decision.DENY)
  g.stop(actor='supervisor');self.assertEqual(g.reserve(e)[0],Decision.DENY)
 def test_budget_and_cumulative(self):
  a=event(id='a',units=2);b=event(id='b');g=make([a,b],budget=2)
  g.sync(a);g.sync(b);self.assertEqual(g.reserve(a)[0],Decision.ALLOW);self.assertEqual(g.reserve(b)[0],Decision.DEFER)
  g=make([a,b],risks=[risk(a,points=8),risk(b)]);g.sync(a);g.sync(b);g.reserve(a);self.assertEqual(g.reserve(b)[0],Decision.DEFER)
 def test_checkpoint_replay_and_anchor(self):
  a=event(id='a');b=event(id='b');g=make([a,b]);g.sync(a);g.reserve(a);g.reserve(a);g.sync(b);g.revoke('grant-b',actor='supervisor');g.stop(actor='supervisor')
  raw=g.checkpoint();anchor=hashlib.sha256(raw).hexdigest();r=Gate.recover(raw,trusted_digest=anchor)
  self.assertEqual(r.checkpoint(),raw);self.assertEqual(r.reserve(b)[0],Decision.DENY)
  with self.assertRaises(Blocked):Gate.recover(raw[:-1],trusted_digest=anchor)
  x=json.loads(raw);x['state']['remaining']=64
  x['digest']=hashobj({k:v for k,v in x.items() if k!='digest'});bad=canonical(x)
  with self.assertRaises(Blocked):Gate.recover(bad,trusted_digest=hashlib.sha256(bad).hexdigest())
 def test_exhaustive_tri_state_gate(self):
  # Complete 3^9 set: only all-True positive evidence may reserve.
  e=event();count=allowed=0
  for vals in itertools.product((None,False,True),repeat=9):
   rr=risk(e,**dict(zip(CHECKS,vals)));g=make([e],risks=[rr]);g.sync(e);d,_=g.assess(e)
   expect=all(v is True for v in vals)
   self.assertEqual(d==Decision.ALLOW,expect,vals);count+=1;allowed+=d==Decision.ALLOW
  self.assertEqual((count,allowed),(19683,1))
 def test_metadata_only_schema(self):
  e=event(payload_sha256='not-a-digest');g=make()
  with self.assertRaises(Blocked):g.sync(e)
  self.assertEqual(g.assess(e)[0],Decision.DEFER)
  a=event();g=make([a]);g.sync(a);raw=g.checkpoint()
  self.assertNotIn(b'raw_conversation',raw);self.assertNotIn(b'synthetic_fixture',raw)
if __name__=='__main__':unittest.main()
