import unittest
from gagi import guarded,demo,verbalize
class Test(unittest.TestCase):
 def test_actual(self):
  r=demo();self.assertEqual(r['status'],'ENTAILED');self.assertGreater(r['actual_G_run_calls'],0);self.assertTrue(r['executed'])
 def test_stop(self):self.assertEqual(guarded({'op':'invalid'},True),{'status':'STOPPED','executed':False})
 def test_reject(self):
  with self.assertRaises(ValueError):guarded({'op':'execute-arbitrary'})
 def test_unknown(self):
  self.assertIn('尚無結論',verbalize({'status':'UNKNOWN'}))
if __name__=='__main__':unittest.main()
