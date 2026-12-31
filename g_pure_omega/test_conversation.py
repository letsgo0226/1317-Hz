import unittest,itertools
from dataclasses import replace
from conversation import *
def rec(id='m1',**kw):
    return replace(Record('source',id,'2026-12-31T00:00:00Z',1,digest({'fixture':id}),'SYNTHETIC_FIXTURE','grant-'+id,'ACTIVE'),**kw)
def access(r,**kw):
    return replace(Access(r.Authorization,'host','owner',r.binding(),PURPOSES,True),**kw)
def goal(r,**kw):
    return replace(Goal('goal-'+r.MessageID,r.SourceID,r.MessageID,r.Version,r.binding(),'owner','writing',digest({'fixture_goal':r.MessageID}),False),**kw)
def confirmation(g,**kw):
    return replace(Confirmation('confirm-'+g.goal_id,'host','owner',g.binding(),g.scope,True),**kw)
def store(records=(),accesses=None,confirmations=()):
    return PrivateMetadataStore(trusted_hosts=frozenset({'host','owner'}),source_owners={'source':'owner'},
      accesses=[access(r) for r in records] if accesses is None else accesses,confirmations=confirmations)
class Tests(unittest.TestCase):
 def test_exact_schema(self):
  r=rec();self.assertEqual(set(asdict(r)),{'SourceID','MessageID','Timestamp','Version','ContentHash','Provenance','Authorization','RevocationStatus'})
  s=store([r]);self.assertEqual(s.sync(r),'SYNCED_PRIVATE_METADATA_ONLY')
  self.assertEqual(s.records(),[asdict(r)]);self.assertFalse(s.state()['private_content_scanned'])
 def test_dedup(self):
  r=rec();s=store([r]);self.assertEqual(s.merge([r,r]),['SYNCED_PRIVATE_METADATA_ONLY','DUPLICATE']);self.assertEqual(len(s.records()),1)
 def test_distinct_messages_same_hash(self):
  a=rec();b=rec('m2',ContentHash=a.ContentHash);s=store([a,b]);s.merge([a,b]);self.assertEqual(len(s.records()),2)
 def test_atomic_conflict(self):
  a=rec();b=rec('m2');c=replace(b,Authorization='grant-conflict',ContentHash='0'*64)
  s=store([a,b,c]);s.sync(a);before=s.state()
  with self.assertRaises(Blocked):s.merge([b,c])
  self.assertEqual(before,s.state())
 def test_no_grant_or_self_authorization(self):
  r=rec()
  for aa in ([],[access(r,issuer='owner')],[access(r,issuer='unknown')],[access(r,owner='other')],[access(r,approved=False)],[access(r,record_binding='0'*64)]):
   s=store(accesses=aa)
   with self.assertRaises(Blocked):s.sync(r)
   self.assertEqual(s.records(),[])
 def test_revoke_and_claimed_revocation(self):
  r=rec();s=store([r]);s.sync(r);s.revoke_access(r.Authorization,host='host')
  self.assertEqual(s.records(),[]);self.assertEqual(s.state()['records_retained'],1)
  with self.assertRaises(Blocked):s.sync(r)
  r=replace(r,RevocationStatus='REVOKED');s=store([r])
  with self.assertRaises(Blocked):s.sync(r)
 def test_latest_version_supersedes_old_confirmed(self):
  a=rec();b=replace(a,Version=2,Authorization='grant-v2',ContentHash='0'*64,Timestamp='2026-12-31T01:00:00Z')
  g=goal(a);s=store([a,b],confirmations=[confirmation(g)]);s.sync(a);s.propose(g)
  self.assertEqual(s.goals()[0]['status'],'CONFIRMED_GOAL_METADATA_ONLY')
  s.sync(b);self.assertEqual(s.goals()[0]['status'],'REVOKED_STALE_OR_UNAVAILABLE')
  self.assertNotIn('goal',s.goals()[0]);self.assertEqual(s.sync(a),'DUPLICATE')
  q=goal(b,goal_id='v2goal');s.propose(q);self.assertIn('CANDIDATE_NEEDS_EXPLICIT_CONFIRMATION',[x['status'] for x in s.goals()])
 def test_timestamp_rollback(self):
  a=rec();b=replace(a,Version=2,Authorization='grant-v2',Timestamp='2020-01-01T00:00:00Z')
  s=store([a,b]);s.sync(a)
  with self.assertRaises(Blocked):s.sync(b)
 def test_candidate_never_executes(self):
  r=rec();g=goal(r);s=store([r]);s.sync(r);s.propose(g)
  row=s.goals()[0];self.assertEqual(row['status'],'CANDIDATE_NEEDS_EXPLICIT_CONFIRMATION');self.assertFalse(row['execution_authorized'])
 def test_thought_experiment_is_not_goal(self):
  r=rec();g=goal(r,thought_experiment=True);s=store([r],confirmations=[confirmation(g)]);s.sync(r);s.propose(g)
  self.assertEqual(s.goals()[0]['status'],'CANDIDATE_THOUGHT_EXPERIMENT')
 def test_explicit_confirmation_and_revocations(self):
  r=rec();g=goal(r);c=confirmation(g);s=store([r],confirmations=[c]);s.sync(r);self.assertEqual(s.propose(g),'CANDIDATE_ONLY')
  self.assertEqual(s.goals()[0]['status'],'CONFIRMED_GOAL_METADATA_ONLY');self.assertFalse(s.goals()[0]['execution_authorized'])
  s.revoke_confirmation(c.confirmation_id,host='host');self.assertEqual(s.goals()[0]['status'],'REVOKED_CONFIRMATION')
  s.revoke_access(r.Authorization,host='host');self.assertEqual(s.goals()[0]['status'],'REVOKED_STALE_OR_UNAVAILABLE')
 def test_no_unauthorized_goals(self):
  r=rec();s=store([r]);s.sync(r)
  for g in (goal(r,record_binding='0'*64),goal(r,owner='other'),goal(r,version=2)):
   with self.assertRaises(Blocked):s.propose(g)
  g=goal(r);s.propose(g);self.assertEqual(s.propose(g),'DUPLICATE')
  with self.assertRaises(Blocked):s.propose(replace(g,scope='mathematics'))
 def test_exhaustive_confirmation_conditions(self):
  # 2^7 finite combinations: independent host issuer, owner, exact scope,
  # explicit confirmation, grant purpose, revocation state, thought experiment.
  r=rec();n=yes=0
  for host,owner,scope,explicit,purpose,revoked,thought in itertools.product((False,True),repeat=7):
   g=goal(r,thought_experiment=thought)
   c=confirmation(g,host_issuer='host' if host else 'owner',owner='owner' if owner else 'other',
                  permitted_scope=g.scope if scope else 'mathematics',explicit=explicit,revoked=revoked)
   a=access(r,purposes=PURPOSES if purpose else frozenset({'PRIVATE_METADATA','CANDIDATE_GOAL'}))
   s=store(accesses=[a],confirmations=[c]);s.sync(r);s.propose(g);status=s.goals()[0]['status']
   expected=host and owner and scope and explicit and purpose and not revoked and not thought
   self.assertEqual(status=='CONFIRMED_GOAL_METADATA_ONLY',expected)
   self.assertFalse(s.goals()[0]['execution_authorized']);n+=1;yes+=expected
  self.assertEqual((n,yes),(128,1))
 def test_malformed_metadata(self):
  for r in (rec(Version=True),rec(Timestamp='2026-01-01'),rec(ContentHash='raw message'),rec(Provenance='UNVERIFIED'),rec(RevocationStatus='UNKNOWN')):
   self.assertFalse(r.valid())
if __name__=='__main__':unittest.main()
