import unittest,itertools
from pareto_model import Candidate,admissible,dominates,pareto,MAX_COMPARISONS
def c(k,s=(1,1,1,1,1,1),g=(True,True,True)):
    return Candidate(k,s,*g)
def oracle(x,y):
    v=x.scores[:5]+(-x.scores[5],)
    w=y.scores[:5]+(-y.scores[5],)
    diff=[a-b for a,b in zip(v,w)]
    return min(diff)>=0 and sum(diff)>0

class TestSyntheticPareto(unittest.TestCase):
    def test_gate_exhaustive(self):
        for gates in itertools.product([False,True,None],repeat=3):
            x=c("x",g=gates)
            self.assertEqual(admissible(x),gates==(True,True,True))
            out=pareto([x])
            self.assertEqual(out["front"],["x"] if all(g is True for g in gates) else [])
    def test_pair_exhaustive(self):
        vecs=list(itertools.product(range(2),repeat=6))
        for xv,yv in itertools.product(vecs,repeat=2):
            x,y=c("x",xv),c("y",yv)
            self.assertEqual(dominates(x,y),oracle(x,y))
            expected=[k.key for k,z in ((x,y),(y,x)) if not oracle(z,k)]
            self.assertEqual(pareto([x,y])["front"],sorted(expected))
    def test_three_way_exhaustive(self):
        v=list(itertools.product(range(2),repeat=3))
        # Embed three independent bits into the 6-D scores, preserving tradeoffs.
        for xs in itertools.product(v,repeat=3):
            cs=[c(str(i),(x[0],x[1],0,0,0,x[2])) for i,x in enumerate(xs)]
            f=sorted(x.key for x in cs if not any(y.key!=x.key and oracle(y,x) for y in cs))
            self.assertEqual(pareto(cs)["front"],f)
    def test_tradeoffs_ties(self):
        a=c("a",(3,1,1,1,1,1));b=c("b",(1,3,1,1,1,1));d=c("d",(3,1,1,1,1,1))
        self.assertEqual(pareto([a,b,d])["front"],["a","b","d"])
        self.assertEqual(pareto([c("safe",g=(True,True,True)),c("unsafe",(3,3,3,3,3,0),(True,False,True))])["front"],["safe"])
    def test_missing_invalid(self):
        for scores in [(1,1,1,1,1,None),(0,0,0,0,0,4),(0,0,0,True,0,0),(),[1]*6]:
            self.assertFalse(admissible(c("m",scores)))
        self.assertFalse(admissible(c("bad",g=(1,True,True))))
        self.assertEqual(pareto([])["clinical_status"],"NO_ESTABLISHED_OPTIMUM")
    def test_budget_bound(self):
        ties=[c(str(i)) for i in range(64)]
        out=pareto(ties)
        self.assertEqual(out["comparisons"],4032)
        self.assertEqual(out["upper_bound"],MAX_COMPARISONS)
        self.assertEqual(len(out["front"]),64)
        fail=pareto(ties,budget=4031)
        self.assertEqual(fail["status"],"BUDGET_EXCEEDED")
        self.assertIsNone(fail["front"]);self.assertEqual(fail["comparisons"],0)
    def test_invalid_inputs(self):
        for seq in [iter([]),[c("x"),c("x")], [c(str(i)) for i in range(65)], [None]]:
            with self.assertRaises(ValueError): pareto(seq)
        with self.assertRaises(ValueError): pareto([],budget=True)
        with self.assertRaises(ValueError): dominates(c("x",g=(None,True,True)),c("y"))
if __name__=="__main__": unittest.main()

