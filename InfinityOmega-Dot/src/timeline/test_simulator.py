import unittest
from itertools import product
from simulator import Timeline,PIN,Rejected,label
from experiment import run
class Tests(unittest.TestCase):
 def test_negative_and_positive_labels(self):
  for x,y in product(range(-3,4),repeat=2):
   t=Timeline({'x':0},budget=4)
   if x:t.move('root',x,authorized=True)
   if y:t.move('root',y,authorized=True)
   self.assertEqual(t.view()['state']['time'],x+y)
   self.assertEqual(t.remaining+t.spent,4)
 def test_restore_spends_not_replenishes(self):
  t=Timeline({'x':0},budget=4);s=t.snapshot('root',authorized=True)
  t.move('root',-1,authorized=True);t.restore('root',s,authorized=True)
  self.assertEqual(t.remaining,1);self.assertEqual(t.view()['state']['time'],0)
  t.restore('root',s,authorized=True)
  with self.assertRaises(Rejected):t.restore('root',s,authorized=True)
 def test_fork_global_budget(self):
  t=Timeline({'x':0},budget=4);s=t.snapshot('root',authorized=True)
  t.fork('root',s,'alt',authorized=True);self.assertEqual(t.view('alt')['remaining'],2)
  t.move('alt',1,authorized=True);t.move('root',-1,authorized=True)
  self.assertEqual(t.view('root')['remaining'],0)
  with self.assertRaises(Rejected):t.move('alt',1,authorized=True)
 def test_unauthorized(self):
  t=Timeline({'x':0},budget=4);before=t.view()
  with self.assertRaises(PermissionError):t.move('root',1,authorized=False)
  with self.assertRaises(PermissionError):t.snapshot('root',authorized=False)
  with self.assertRaises(PermissionError):t.schedule([{'id':'z','op':'omega'}],authorized=False)
  self.assertEqual(before,t.view())
 def test_merge_identity(self):
  t=Timeline({'x':10},budget=4);s=t.snapshot('root',authorized=True)
  t.fork('root',s,'alt',authorized=True);self.assertEqual(t.merge('root','alt',authorized=True)['state']['ledger']['balances'],{'x':10})
  self.assertEqual(t.remaining,1)
 def test_merge_divergent(self):
  t=Timeline({'x':10},budget=4);s=t.snapshot('root',authorized=True)
  t.fork('root',s,'alt',authorized=True);t.move('alt',-1,authorized=True)
  with self.assertRaises(Rejected):t.merge('root','alt',authorized=True)
 def test_no_repeated_credit_or_conflicting_source(self):
  t=Timeline({'x':5,'y':0},budget=10);s=t.snapshot('root',authorized=True)
  e=dict(txid='t',payer='x',payee='y',amount=3,source='sim:r')
  t.transfer('root',authorized=True,**e);self.assertEqual(t.transfer('root',authorized=True,**e),'DUPLICATE')
  self.assertEqual(t.view()['state']['ledger']['balances'],{'x':2,'y':3})
  t.restore('root',s,authorized=True)
  with self.assertRaises(Rejected):t.transfer('root',authorized=True,**dict(e,amount=4))
  with self.assertRaises(Rejected):t.transfer('root',authorized=True,**dict(e,txid='z'))
  t.transfer('root',authorized=True,**e);self.assertEqual(t.view()['state']['ledger']['balances'],{'x':2,'y':3})
 def test_unknown_job_and_cap(self):
  t=Timeline({'x':0},budget=1)
  with self.assertRaises(Rejected):t.schedule([{'id':'x','op':'shell'}],authorized=True)
  with self.assertRaises(Rejected):t.schedule([{'id':'q','op':'quine','n':2}],authorized=True)
  self.assertEqual(t.remaining,1)
 def test_process_results_and_replay(self):
  t=Timeline({'x':0},budget=4);jobs=[{'id':'a','op':'mark','p':3,'k':1},{'id':'b','op':'omega'}]
  a=t.schedule(jobs,authorized=True,workers=2)
  self.assertEqual([r['result'] for r in a],[9,'True']);self.assertTrue(all(r['core_sha256']==PIN for r in a))
  self.assertEqual(t.schedule(jobs,authorized=True,workers=2),a);self.assertEqual(t.remaining,2)
  with self.assertRaises(Rejected):t.schedule([{'id':'a','op':'mark','p':4,'k':1}],authorized=True)
 def test_stop_irreversible(self):
  t=Timeline({'x':0},budget=4);s=t.snapshot('root',authorized=True);t.stop(authorized=True)
  with self.assertRaises(PermissionError):t.restore('root',s,authorized=True)
  with self.assertRaises(PermissionError):t.fork('root',s,'alt',authorized=True)
 def test_scenario(self):
  r=run();self.assertEqual(r['counterexamples']['negative_net'],-1);self.assertEqual(r['counterexamples']['settled_revenue'],0)
  self.assertEqual(r['remaining']+r['spent'],r['initial_budget']);self.assertEqual(r['labels'],{'past':-3,'future':4,'restored':0})
if __name__=='__main__':unittest.main()
