import hashlib,hmac,unittest
from itertools import product
from gvm.ledger import *
from gvm.mock_payment import MockPaymentAPI,FIXTURE_HMAC_KEY
from gvm.wheel import experiments
class LedgerTests(unittest.TestCase):
 def new(self):return Ledger({'A':20,'B':10,'C':0})
 def tr(self,l,id='t',a='A',b='B',v=5,src='sim:r',kind='TRANSFER',parent=None):
  return l.transfer(id,a,b,v,src,kind,parent)
 def unchanged(self,l,f):
  before=l.to_dict()
  with self.assertRaises(Rejected):f()
  self.assertEqual(l.to_dict(),before)
 def test_double_entry(self):
  l=self.new();self.tr(l);self.assertEqual(l.balances,{'A':15,'B':15,'C':0});self.assertEqual(l.total,30)
 def test_overspend(self):
  l=self.new();self.unchanged(l,lambda:self.tr(l,v=21))
 def test_duplicate(self):
  l=self.new();self.tr(l);before=l.to_dict();self.assertEqual(self.tr(l),'DUPLICATE');self.assertEqual(before,l.to_dict())
 def test_collision(self):
  l=self.new();self.tr(l);self.unchanged(l,lambda:self.tr(l,v=6))
 def test_provenance(self):
  l=self.new();self.tr(l);self.unchanged(l,lambda:self.tr(l,id='t2'));self.unchanged(l,lambda:self.tr(l,id='t2',src='real:r'))
 def test_refund(self):
  l=self.new();self.tr(l,kind='PAYMENT');self.tr(l,'r1','B','A',2,'sim:r1','REFUND','t')
  before=l.to_dict();self.assertEqual(self.tr(l,'r1','B','A',2,'sim:r1','REFUND','t'),'DUPLICATE');self.assertEqual(before,l.to_dict())
  self.unchanged(l,lambda:self.tr(l,'r2','B','A',4,'sim:r2','REFUND','t'))
  self.tr(l,'r3','B','A',3,'sim:r3','REFUND','t');self.assertEqual(l.balances,{'A':20,'B':10,'C':0})
 def test_invalid_refund(self):
  l=self.new();self.tr(l);self.unchanged(l,lambda:self.tr(l,'r1','B','A',1,'sim:r1','REFUND','t'))
 def test_malformed(self):
  l=self.new()
  for v in (0,-1,True,1.0,10**13):self.unchanged(l,lambda:self.tr(l,v=v))
  self.unchanged(l,lambda:self.tr(l,a='A',b='A'));self.unchanged(l,lambda:self.tr(l,b='unknown'))
 def test_copy_and_replay(self):
  l=self.new();self.tr(l);s=l.to_dict();r=Ledger.from_dict(s);self.assertEqual(s,r.to_dict());s['balances']['A']=99;self.assertEqual(l.balances['A'],15)
  with self.assertRaises(Rejected):Ledger.from_dict(s)
  s['sha256']=digest({k:v for k,v in s.items() if k!='sha256'})
  with self.assertRaises(Rejected):Ledger.from_dict(s)
 def test_merge(self):
  l=self.new();s=l.to_dict();self.tr(l);a=l.to_dict();self.assertEqual(Ledger.merge(a,a).total,30);self.assertEqual(Ledger.merge(s,a).to_dict(),a)
  r=Ledger.from_dict(s);self.tr(r,b='C')
  with self.assertRaises(Rejected):Ledger.merge(a,r.to_dict())
  with self.assertRaises(Rejected):Ledger.merge(a,Ledger({'A':31,'B':0,'C':0}).to_dict())
 def test_finite_transfers(self):
  for a,b,v in product(range(11),range(11),range(1,12)):
   l=Ledger({'A':a,'B':b})
   if v<=a:
    self.tr(l,v=v);self.assertEqual(l.balances,{'A':a-v,'B':b+v});self.assertEqual(l.total,a+b);self.assertEqual(Ledger.from_dict(l.to_dict()).to_dict(),l.to_dict())
   else:self.unchanged(l,lambda:self.tr(l,v=v))
class APITests(unittest.TestCase):
 def setUp(self):self.l=Ledger({'buyer':15,'merchant':0});self.api=MockPaymentAPI(self.l)
 def order(self):return self.api.order('fixture:buyer','o1','order','buyer','merchant',10)
 def capture(self):return self.api.capture('fixture:merchant','c1','order')
 def test_order_no_credit(self):self.order();self.assertEqual(self.l.balances['merchant'],0)
 def test_capture_duplicate(self):
  self.order();c=self.capture();self.assertEqual(c,self.capture());self.assertEqual(self.l.balances['merchant'],10)
  with self.assertRaises(Rejected):self.api.capture('fixture:merchant','c2','order')
 def test_auth_scope(self):
  with self.assertRaises(Rejected):self.api.order('actual-provider-token','o1','order','buyer','merchant',10)
  self.order()
  with self.assertRaises(Rejected):self.api.capture('fixture:buyer','c1','order')
  self.assertEqual(self.l.balances['merchant'],0)
 def test_request_collision(self):
  self.order()
  with self.assertRaises(Rejected):self.api.order('fixture:buyer','o1','other','buyer','merchant',5)
 def test_refunds(self):
  self.order();self.capture();r=self.api.refund('fixture:merchant','r1','order',4);self.assertEqual(r,self.api.refund('fixture:merchant','r1','order',4))
  with self.assertRaises(Rejected):self.api.refund('fixture:merchant','r2','order',7)
  self.assertEqual(self.l.balances['merchant'],6)
 def test_subscription_cycle_cancel(self):
  self.api.subscription('fixture:merchant','s1','sub','buyer','merchant',5)
  q=self.api.invoice('fixture:merchant','i1','sub','cycle0');self.assertEqual(q,self.api.invoice('fixture:merchant','i1','sub','cycle0'))
  with self.assertRaises(Rejected):self.api.invoice('fixture:merchant','i2','sub','cycle0')
  self.api.cancel('fixture:merchant','x1','sub')
  with self.assertRaises(Rejected):self.api.invoice('fixture:merchant','i3','sub','cycle1')
  self.assertEqual(self.l.balances['merchant'],5)
 def test_webhook_not_payment(self):
  self.order();self.capture();n=self.api.notifications()['webhook:c1'];before=self.l.to_dict()
  self.assertEqual(self.api.webhook('fixture:auditor',n),'ACKNOWLEDGED_SYNTHETIC')
  self.assertEqual(self.api.webhook('fixture:auditor',n),'DUPLICATE_NOTIFICATION')
  self.assertEqual(before,self.l.to_dict())
  n['body']['payload']['amount']=11;n['signature']=hmac.new(FIXTURE_HMAC_KEY,canon(n['body']),hashlib.sha256).hexdigest()
  with self.assertRaises(Rejected):self.api.webhook('fixture:auditor',n)
 def test_insufficient_capture(self):
  self.api.order('fixture:buyer','o1','order','buyer','merchant',20)
  before=self.l.to_dict()
  with self.assertRaises(Rejected):self.capture()
  self.assertEqual(self.l.to_dict(),before)
class WheelTests(unittest.TestCase):
 def test_A_to_J(self):
  v=experiments();self.assertEqual(list(v),list('ABCDEFGHIJ'));self.assertEqual(v['A']['balances'],{f'U{i}':100 for i in range(6)})
  self.assertEqual(v['B']['balances']['U0'],120);self.assertEqual(v['G']['total'],0);self.assertEqual(v['H']['entropy_bits'],1)
  self.assertEqual(v['I']['merge'],'REJECTED_DIVERGENT');self.assertEqual(v['J']['exhaustion']['accepted'],15)
if __name__=='__main__':unittest.main()
