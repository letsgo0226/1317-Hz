import unittest,json,itertools
from pathlib import Path
from model import *
class Tests(unittest.TestCase):
 def test_evidence_schema(self):
    db=json.loads(Path(__file__).with_name("evidence.json").read_text());rs=db["records"]
    self.assertEqual(len(rs),16);self.assertEqual(len({r["pmid"] for r in rs}),16)
    for r in rs:
        self.assertTrue(all(k in r for k in ("doi","pmid","year","design","n","followup","population","comparator","primary_results","effect_size","confidence_interval","adverse_events","limitations","funding_COI","certainty")))
        self.assertFalse(r["survival_endpoint_verified"])
    self.assertEqual(real_gate(db)["status"],"NO ESTABLISHED OPTIMUM")
 def test_hard_safety_gate(self):
    c=fixture();self.assertEqual(safe_set(c,2),["A","B"])
    c["A"]["authorized"]=False;self.assertEqual(safe_set(c,2),["B"])
 def test_all_corners(self):
    c=fixture();n=0
    for w in itertools.product(range(3),repeat=4):
        if not sum(w):continue
        for a in ("A","B"):
            vals=[sum(s*F(z)*w[i] for i,(s,z) in enumerate(zip((1,1,-1,-1),v))) for v in itertools.product(*(c[a][k] for k in FIELDS))]
            self.assertEqual(score_interval(c[a],w),(min(vals),max(vals)));n+=1
    self.assertEqual(n,160)
 def test_robust_pareto(self):
    c=fixture(); self.assertEqual(robust_pareto(c,safe_set(c,2)),["A","B"])
    self.assertFalse(robust_dom(c["A"],c["B"]));self.assertFalse(robust_dom(c["B"],c["A"]))
 def test_unsigned_risk_uncertainty(self):
    c=fixture();c["A"]["R"]=None;self.assertEqual(safe_set(c,2),["B"])
    self.assertIsNone(score_interval(c["A"],[1,1,1,1]))
    with self.assertRaises(ValueError):score_interval(c["B"],[1,-1,1,1])
if __name__=="__main__":unittest.main(verbosity=2)
