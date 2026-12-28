import math,random,unittest,json,subprocess
from model import *
class ModelTests(unittest.TestCase):
 def test_actual_g(self): self.assertEqual(verify_core(8)["bytes"],1317)
 def test_g_unicode_roundtrip(self):
  for text in ("","知識自由","αβ λ","Cosmic Love","é\n哲學🐬","a"*4096):
   self.assertEqual(decode_via_g(encode_text(text)),text)
 def test_codec_limits(self):
  for value in ("0x0","0x2ffff","xyz"):
   with self.assertRaises(ValueError): decode_via_g(value)
  with self.assertRaises(ValueError):encode_text("a"*4097)
  with self.assertRaises(ValueError):verify_core(65)
 def test_exponential(self):
  for a in range(-5,6):
   for b in range(-5,6):
    self.assertTrue(math.isclose(sol(a+b),sol(a)*sol(b),rel_tol=1e-12))
    self.assertTrue(math.isclose(sol(-a),1/sol(a),rel_tol=1e-12))
  with self.assertRaises(ValueError): probability(-1)
 def test_synthetic_models(self):
  for t in (0,0.1,1,10,1e6):
   self.assertTrue(math.isclose(cumulative(1,1,t),math.log1p(t)))
   self.assertTrue(math.isclose(cumulative(1,2,t),t/(1+t),abs_tol=1e-10))
   self.assertTrue(math.isclose(survival(1,1,t),1/(1+t),abs_tol=1e-10))
   self.assertTrue(math.isclose(survival(1,2,t),math.exp(-t/(1+t)),abs_tol=1e-10))
  self.assertEqual(limit(1,1)["survival_limit"],0)
  self.assertAlmostEqual(limit(1,2)["survival_limit"],math.exp(-1))
  self.assertTrue(limit(1000,2)["positive_mathematically"])
  self.assertEqual(limit(1000,2)["survival_limit"],0.0) # numeric underflow, not mathematical zero
 def test_monotonic_and_near_critical(self):
  rng=random.Random(1317)
  for _ in range(1024):
   a=rng.uniform(.1,3);p=rng.uniform(.05,5);t=rng.uniform(0,50);u=t+.01
   self.assertGreaterEqual(cumulative(a,p,u),cumulative(a,p,t))
   self.assertLessEqual(survival(a,p,u),survival(a,p,t))
   self.assertTrue(math.isclose((cumulative(a,p,t+1e-4)-cumulative(a,p,t))/1e-4,hazard(a,p,t),rel_tol=1e-3,abs_tol=1e-8))
  self.assertAlmostEqual(cumulative(1,1+1e-10,50),math.log1p(50),places=7)
 def test_regularization_bridge(self):
  for n in range(-50,51):
   x=n*math.log(2)
   self.assertAlmostEqual(q1(n,2),sol(math.log1p(abs(x))))
   self.assertAlmostEqual(q2(n,2),sol(math.log1p(x*x)))
   self.assertAlmostEqual(invert_enriched(*enriched(x)),x)
  self.assertEqual(q1(1,2),q1(-1,2))
  with self.assertRaises(ValueError):invert_enriched(0,0)
 def test_reparameterization_nonprediction(self):
  for y in (.01,1,2,100):
   self.assertAlmostEqual(3*sol(reparameterize(y,3)),y)
  for y in (0,-1):
   with self.assertRaises(ValueError): reparameterize(y,1)
 def test_fail_closed(self):
  for t in (-1,float("inf"),float("nan")):
   with self.assertRaises(ValueError):hazard(1,1,t)
  for p in (0,-1,float("inf")):
   with self.assertRaises(ValueError):limit(1,p)
  with self.assertRaises(ValueError): g_call("run","[]")
 def test_report(self):
  r=synthetic_only_report()
  self.assertIn("NO ESTABLISHED OPTIMUM",r["medical_decision"])
  self.assertEqual(r["classification"],"SIMULATED")
if __name__=="__main__":unittest.main()
