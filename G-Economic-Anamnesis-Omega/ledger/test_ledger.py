import unittest, hashlib, random, json
from ledger import Ledger, Event, ev, Violation, example, parse_strict, canonical
from reasoning import Rule,infer
from evolution import Candidate,rank
from bridge import bridge_prior,reconstruct,reasoning_compare,check_core

class LedgerTests(unittest.TestCase):
    def event(self,l,i,k,tx,a,ref=None):return l.apply(ev(i,k,tx,a,ref),authorized=True)
    def settled(self,amount=100,initial=0):
        l=Ledger(initial)
        self.event(l,1,'PENDING_PAYMENT','tx',amount)
        self.event(l,2,'SETTLED_REVENUE','tx',amount)
        return l
    def unchanged(self,l,e,outcome=None):
        before=l.export()
        if outcome is None:
            with self.assertRaises(Violation):l.apply(e,authorized=True)
        else:self.assertEqual(l.apply(e,authorized=(outcome!='REJECTED_UNAUTHORIZED')),outcome)
        self.assertEqual(before,l.export())
    def test_zero_initial_no_external_no_growth(self):
        l=Ledger()
        self.event(l,1,'POTENTIAL_VALUE','tx',1000)
        self.event(l,2,'PREDICTED_REVENUE','tx',1000)
        self.assertEqual((l.balance,l.net_profit),(0,0))
        self.unchanged(l,ev(3,'SETTLED_REVENUE','tx',1000))
        self.unchanged(l,ev(4,'COST','c',1))
    def test_pending_not_cash(self):
        l=Ledger()
        self.event(l,1,'PENDING_PAYMENT','tx',50)
        self.assertEqual(l.balance,0)
        self.assertEqual(l.net_profit,0)
    def test_matching_settlement(self):
        l=Ledger()
        self.event(l,1,'PENDING_PAYMENT','tx',50)
        self.unchanged(l,ev(2,'SETTLED_REVENUE','tx',49))
        self.event(l,3,'SETTLED_REVENUE','tx',50)
        self.assertEqual(l.balance,50)
    def test_duplicate_id_and_duplicate_credit(self):
        l=self.settled()
        old=l.export()
        self.assertEqual(self.event(l,2,'SETTLED_REVENUE','tx',100),'IDEMPOTENT_REPLAY')
        self.assertEqual(l.export(),old)
        self.unchanged(l,ev(2,'SETTLED_REVENUE','tx',101))
        self.unchanged(l,ev(3,'SETTLED_REVENUE','tx',100))
    def test_duplicate_evidence_not_rebooked(self):
        l=self.settled()
        self.event(l,3,'PENDING_PAYMENT','tx2',100)
        self.unchanged(l,ev(4,'SETTLED_REVENUE','tx2',100,'synthetic:r2'))
    def test_refund_bounds_and_idempotence(self):
        l=self.settled()
        self.event(l,3,'REFUND','tx',30)
        self.unchanged(l,ev(4,'REFUND','tx',71))
        self.event(l,5,'REFUND','tx',70)
        self.assertEqual((l.balance,l.net_profit),(0,0))
        self.unchanged(l,ev(6,'REFUND','tx',1))
        self.unchanged(l,ev(5,'REFUND','tx',70),'IDEMPOTENT_REPLAY')
    def test_cancel(self):
        l=Ledger();self.event(l,1,'PENDING_PAYMENT','tx',50);self.event(l,2,'CANCEL','tx',0)
        self.unchanged(l,ev(3,'SETTLED_REVENUE','tx',50))
    def test_negative_profit_and_overdraft(self):
        l=Ledger(100);self.event(l,1,'COST','cost',60)
        self.assertEqual((l.net_profit,l.balance),(-60,40))
        self.unchanged(l,ev(2,'COST','cost2',41))
    def test_own_transfer_no_income(self):
        l=Ledger();self.event(l,1,'OWN_TRANSFER_IN','one',90);self.event(l,2,'OWN_TRANSFER_OUT','two',90)
        self.assertEqual((l.net_profit,l.balance),(0,0))
    def test_dispute_not_resolved_profit(self):
        l=self.settled();self.event(l,3,'DISPUTE','tx',0);self.assertEqual(l.net_profit,100)
        self.assertTrue(l.snapshot()['transactions']['tx']['disputed'])
        self.unchanged(l,ev(4,'DISPUTE','tx',0))
    def test_unauthorized_and_stop(self):
        l=self.settled();self.unchanged(l,ev(3,'COST','c',30),'REJECTED_UNAUTHORIZED')
        self.event(l,4,'STOP','control',0);self.unchanged(l,ev(5,'REFUND','tx',10),'REJECTED_STOPPED')
    def test_cap(self):
        l=Ledger(0,1);self.event(l,1,'PENDING_PAYMENT','tx',50)
        self.unchanged(l,ev(2,'SETTLED_REVENUE','tx',50),'REJECTED_RESOURCE_CAP')
    def test_malformed_and_live(self):
        l=Ledger()
        for e in [ev(1,'SETTLED_REVENUE','t',True),ev(2,'PENDING_PAYMENT','t',0),ev(3,'PENDING_PAYMENT','t',100,'paypal-live:123'),ev(4,'UNKNOWN','t',100)]:
            self.unchanged(l,e)
    def test_recovery_truncation_and_tampering(self):
        l=self.settled();raw=l.export();digest=hashlib.sha256(raw).hexdigest()
        self.assertEqual(Ledger.recover(raw,expected_manifest_sha256=digest).export(),raw)
        for bad in (raw[:-1],raw.replace(b'"amount":100',b'"amount":101',1)):
            with self.assertRaises(Violation):Ledger.recover(bad,expected_manifest_sha256=digest)
        obj=json.loads(raw);obj['entries'][0]['event']['amount']=101;bad=canonical(obj)
        with self.assertRaises(Violation):Ledger.recover(bad,expected_manifest_sha256=hashlib.sha256(bad).hexdigest())
        with self.assertRaises(Violation):parse_strict(b'{"x":1,"x":2}')
    def test_example(self):self.assertEqual(example()['snapshot']['net_profit'],500)
    def test_exhaustive_small_ledger(self):
        # 216 cases incl zero cost/refunds omitted, with model-independent oracle.
        for initial in range(6):
            for sale in range(1,7):
                for cost in range(6):
                    l=self.settled(sale,initial)
                    if cost>initial+sale:self.unchanged(l,ev(3,'COST','c',cost));continue
                    if cost:self.event(l,3,'COST','c',cost)
                    self.assertEqual(l.net_profit,sale-cost)
                    self.assertEqual(l.balance,initial+sale-cost)
                    raw=l.export()
                    self.assertEqual(Ledger.recover(raw,expected_manifest_sha256=hashlib.sha256(raw).hexdigest()).snapshot(),l.snapshot())

class InterfaceTests(unittest.TestCase):
    def test_upstream_bridge(self):
        self.assertTrue(check_core()['quine_exact'])
        r=bridge_prior();self.assertEqual(r['USD']['modeled_bank_receipts'],200)
        self.assertEqual(r['USD']['incremental_profit_from_withdrawal'],0)
        self.assertFalse(r['USD']['actual_settlement_proven'])
    def test_reconstruction(self):self.assertTrue(reconstruct()['roundtrip'])
    def test_reasoning(self):
        r=reasoning_compare();self.assertEqual(r['current']['VERIFICATION STATUS'],'DEDUCED_CONDITIONALLY')
        self.assertIsNotNone(r['positive_revenue_not_entailed']['EVIDENCE']['countermodel'])
    def test_missing_no_entailment(self):
        result=infer({'A':{'status':'ASSUMED_PREMISE','source':'synthetic'}},[Rule(('A','B'),'C','r')],'C')
        self.assertEqual(result['VERIFICATION STATUS'],'UNKNOWN')
        self.assertFalse(result['EVIDENCE']['countermodel']['C'])
    def test_evolution(self):
        r=rank([Candidate('good',100,50,True,True,True),Candidate('loss',50,100,True,True,True),Candidate('unknown',None,100,True,True,True),Candidate('noresource',100,1,True,True,False),Candidate('revoked',100,1,True,False,True)])
        self.assertEqual(r[0]['candidate'],'good')
        self.assertEqual(sum(x['eligible_for_simulated_review'] for x in r),1)
        self.assertTrue(all(x['settled_revenue']==0 and x['action']=='NONE' for x in r))
if __name__=='__main__': unittest.main()
