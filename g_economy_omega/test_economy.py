import unittest,itertools
from fractions import Fraction as F
from cost_model import Cost,CATEGORIES
from revenue_simulator import simulate,pareto
def d(v):return {c:v for c in CATEGORIES}
def run(c,n,price=300,free=0,fr=F(44,1000),rf=0,res=0,withdrawal=0):
    return simulate(c,free,n,price,fr,30,rf,res,withdrawal)
class Tests(unittest.TestCase):
 def test_accounting_bounded(self):
    for fixed,fu,pu,n,fr,refund,res in itertools.product((0,1),(0,1),(0,1),(0,1,10),(0,F(1,10)),(0,F(1,10)),(0,F(1,10))):
        c=Cost(d(fixed),d(fu),d(pu));r=run(c,n,free=5,fr=fr,rf=refund,res=res)
        self.assertEqual(r["net_after_reserve"],300*n*(1-fr-refund-res)-30*n-c.cost(5,n))
        b=r["break_even_paid_units"]
        self.assertGreaterEqual(run(c,b,free=5,fr=fr,rf=refund,res=res)["net_after_reserve"],0)
        if b:self.assertLess(run(c,b-1,free=5,fr=fr,rf=refund,res=res)["net_after_reserve"],0)
 def test_zero_and_negative(self):
    c=Cost(d(1),d(2),d(3))
    self.assertLess(run(c,0)["net_after_reserve"],0)
    self.assertIsNone(run(c,20,price=1)["break_even_paid_units"])
    self.assertIsNone(run(c,20)["actual_settled_revenue"])
    self.assertIsNone(run(c,0)["unit_cost_all"])
 def test_exact(self):
    c=Cost(d(0),d(0),d(0))
    self.assertEqual(run(c,1)["fees_assumed"],F(216,5))
 def test_malformed(self):
    with self.assertRaises(ValueError):Cost({},d(0),d(0))
    with self.assertRaises(ValueError):Cost(d(-1),d(0),d(0))
    c=Cost(d(0),d(0),d(0))
    for n in (-1,True):
        with self.assertRaises(ValueError):run(c,n)
    with self.assertRaises(ValueError):run(c,1,fr=F(11,10))
 def test_pareto(self):
    vs=list(itertools.product(range(2),repeat=5))
    for x,y in itertools.product(vs,repeat=2):
        diff=[a-b for a,b in zip(x,y)]
        expected=["x"] if min(diff)>=0 and sum(diff)>0 else ["y"] if max(diff)<=0 and sum(diff)<0 else ["x","y"]
        self.assertEqual(pareto({"x":x,"y":y}),expected)
    with self.assertRaises(ValueError):pareto({"x":(None,0,0,0,0)})
if __name__=="__main__":unittest.main()
