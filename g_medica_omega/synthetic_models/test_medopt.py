import unittest,itertools
from medopt import *
def c(k,s=(1,)*7,g=(True,True,True)):return Candidate(k,s,*g)
def oracle(x,y):
    d=[a-b for a,b in zip(x.scores[:6],y.scores[:6])]+[y.scores[-1]-x.scores[-1]]
    return min(d)>=0 and sum(d)>0
class Tests(unittest.TestCase):
    def test_all_binary_vectors(self):
        vs=list(itertools.product(range(2),repeat=7))
        for a,b in itertools.product(vs,repeat=2):
            x,y=c("x",a),c("y",b)
            self.assertEqual(dominates(x,y),oracle(x,y))
            self.assertEqual(pareto([x,y])["front"],sorted(z.key for z,w in ((x,y),(y,x)) if not oracle(w,z)))
    def test_all_gates(self):
        for g in itertools.product([True,False,None],repeat=3):
            self.assertEqual(pareto([c("x",g=g)])["front"],["x"] if g==(True,True,True) else [])
        self.assertEqual(pareto([c("x",g=(1,True,True))])["front"],[])
    def test_three_way(self):
        vs=list(itertools.product(range(2),repeat=3))
        for ts in itertools.product(vs,repeat=3):
            cs=[c(str(i),(a,b,0,0,0,0,u)) for i,(a,b,u) in enumerate(ts)]
            self.assertEqual(pareto(cs)["front"],sorted(x.key for x in cs if not any(y.key!=x.key and oracle(y,x) for y in cs)))
    def test_budget_and_unknown(self):
        cs=[c(str(i)) for i in range(64)]
        self.assertEqual(pareto(cs)["comparisons"],4032)
        self.assertEqual(pareto(cs,4031)["front"],None)
        self.assertEqual(pareto([c("bad",(1,1,None,1,1,1,1))])["front"],[])
        self.assertEqual(pareto([c("safe"),c("unsafe",(3,3,3,3,3,3,0),(True,False,True))])["front"],["safe"])
        self.assertEqual(pareto([])["clinical_status"],CLINICAL_STATUS)
        for seq in ([c("x"),c("x")],iter([]),[c(str(i)) for i in range(65)]):
            with self.assertRaises(ValueError):pareto(seq)
    def test_twin_exhaustive(self):
        n=0
        for x in COUNTER_DOMAIN:
            for y in COUNTER_DOMAIN:
                if abs(x-y)>1:continue
                for err in (-1,0,1):
                    t=update(Twin(frozenset([x])),y+err)
                    self.assertIn(y,t.possible)
                    e=t.estimate()
                    self.assertLessEqual(abs(y-e["center"]),e["error_upper_bound"]);n+=1
        self.assertEqual(n,75)
    def test_twin_two_step(self):
        n=0
        for x,y,z in itertools.product(COUNTER_DOMAIN,repeat=3):
            if abs(x-y)>1 or abs(y-z)>1:continue
            for e1,e2 in itertools.product((-1,0,1),repeat=2):
                t=update(update(Twin(frozenset([x])),y+e1),z+e2)
                self.assertIn(z,t.possible)
                est=t.estimate()
                self.assertLessEqual(abs(z-est["center"]),est["error_upper_bound"]);n+=1
        self.assertEqual(n,639)
    def test_missing_conflict_budget(self):
        t=update(Twin(frozenset([0])),None)
        self.assertEqual(t.status,"UNKNOWN");self.assertIsNone(t.estimate()["center"])
        self.assertEqual(t.possible,frozenset([0,1]))
        bad=update(Twin(frozenset([0])),9)
        self.assertEqual(bad.status,"CONTRADICTED");self.assertIsNone(bad.estimate()["center"])
        self.assertEqual(update(bad,0).status,"CONTRADICTED")
        with self.assertRaises(ValueError):update(Twin(COUNTER_DOMAIN,time=64),0)
        with self.assertRaises(ValueError):update(Twin(COUNTER_DOMAIN),True)
if __name__=="__main__":unittest.main()

