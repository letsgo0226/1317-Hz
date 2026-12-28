import unittest,itertools
from knowledge import *
class TestKnowledge(unittest.TestCase):
 def test_verified_metadata(self):
  data=catalog();self.assertEqual(len(data),3)
  for x in data:self.assertEqual(rights(x,'READ_AT_PUBLISHER'),'ALLOW_PUBLISHER_LINK');self.assertEqual(rights(x,'SHARE_ADAPTATION'),'ASSET_REVIEW_REQUIRED')
 def test_unknown_fail_closed(self):
  b=dict(catalog()[0],verified_metadata=False);self.assertEqual(rights(b,'METADATA'),'UNKNOWN_BLOCK')
  self.assertEqual(rights(dict(catalog()[0],url='http://x'),'LINK'),'UNKNOWN_BLOCK')
  self.assertEqual(rights(dict(catalog()[0],license='UNKNOWN'),'RESHARE_UNADAPTED',asset_reviewed=True),'UNKNOWN_BLOCK')
 def test_nc_nd(self):
  b=catalog()[1];self.assertEqual(rights(b,'RESHARE_UNADAPTED',commercial=True,asset_reviewed=True,attribution=True),'LICENSE_RESTRICTION')
  b=catalog()[2];self.assertEqual(rights(b,'SHARE_ADAPTATION',asset_reviewed=True,attribution=True),'LICENSE_RESTRICTION')
 def test_attribution_sa(self):
  b=catalog()[0];self.assertEqual(rights(b,'RESHARE_UNADAPTED',asset_reviewed=True),'ATTRIBUTION_REQUIRED')
  b=dict(b,license='CC-BY-SA-4.0');self.assertEqual(rights(b,'SHARE_ADAPTATION',asset_reviewed=True,attribution=True),'SHAREALIKE_REQUIRED')
  self.assertEqual(rights(b,'SHARE_ADAPTATION',asset_reviewed=True,attribution=True,share_alike=True),'CONDITIONALLY_ELIGIBLE_FOR_HUMAN_REVIEW')
 def test_funding(self):
  x=examples();self.assertTrue(x['fully_funded']['outcomes'][0]['funded'])
  self.assertEqual(x['fully_funded']['outcomes'][0]['reader_price'],0)
  self.assertEqual(x['fully_funded']['outcomes'][0]['cost'],70)
  for k in ('zero_cash','funding_shortfall','rights_unclear','reader_growth'):self.assertFalse(x[k]['outcomes'][0]['funded'])
  self.assertEqual(x['mixed']['opening_confirmed'],180);self.assertEqual(x['mixed']['spent'],140)
  self.assertEqual(x['mixed']['unconfirmed_excluded'],500)
 def test_duplicate_funding(self):
  with self.assertRaises(Blocked):simulate([],[Support('same','PUBLIC_APPROPRIATION',2,True),Support('same','UNIVERSITY',5,True)])
 def test_restricted_aid(self):
  w=lambda id:Work(id,2,0,0,0,0,0,0,0,0,True,True,True,True)
  x=simulate([w('a'),w('b')],[Support('s','PUBLIC_APPROPRIATION',2,True,'b')])
  self.assertFalse(x['outcomes'][0]['funded']);self.assertTrue(x['outcomes'][1]['funded'])
 def test_price_gap_exhaustive(self):
  for c,s in itertools.product(range(41),repeat=2):
   p=price_gap(c,s);self.assertEqual(p==0,s>=c)
   self.assertLessEqual(price_gap(c,s+1),p)
 def test_reserve_exhaustive(self):
  for b,*x in itertools.product(range(5),repeat=5):
   f=x[:2];k=x[2:];r=reserve_path(b,f,k)
   oracle=[b,b+f[0]-k[0],b+sum(f)-sum(k)]
   self.assertEqual(r['balance_path'],oracle)
   self.assertEqual(r['solvent_all_prefixes'],min(oracle)>=0)
   self.assertEqual(r['minimum_opening_reserve'],max(0,b-min(oracle)))
 def test_negative_inputs(self):
  for a in (-1,True,1.1):
   with self.assertRaises(Blocked):price_gap(a,0)
if __name__=='__main__':unittest.main()
