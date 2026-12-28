import unittest,sys,json,itertools
from fractions import Fraction as F
from math import isclose
from pathlib import Path
from infinity_research import *
G=sys.argv.pop(1) if len(sys.argv)>1 else str(Path(__file__).parent.parent/"gvm-final/1317-Hz.sh")
class Tests(unittest.TestCase):
    def test_collisions_and_recovery(self):
        n=0
        for i in range(-100,101):
            for j in range(1,8):
                x=F(i,j);sign=(x>0)-(x<0)
                self.assertEqual(R1(x),R1(-x));self.assertEqual(R2(x),R2(-x))
                self.assertEqual(R1_inverse(R1(x),sign),x);self.assertEqual(R2_inverse(R2(x),sign),x);n+=1
        self.assertEqual(n,1407)
        self.assertEqual(H([-3,3]),1);self.assertEqual(H([R1(-3),R1(3)]),0)
        self.assertEqual(H([R2(-3),R2(3)]),0)
        for f in (R1_inverse,R2_inverse):
            with self.assertRaises(ValueError):f(0,1)
    def test_geometric_exact(self):
        nchecks=0
        for c,g,n in itertools.product((F(1,3),F(7)),(F(3,2),F(2),F(4)),range(-64,64)):
            self.assertEqual(C(c,g,n+1)/C(c,g,n),g);nchecks+=1
        self.assertEqual(nchecks,768)
        self.assertGreater(C(1,2,64),2**63);self.assertLess(C(1,2,-64),F(1,2**63))
    def test_q_observed_finite(self):
        for g in (F(3,2),F(2),F(4)):
            values=[q(g,n) for n in range(1025)]
            self.assertEqual(values[0],1)
            self.assertTrue(all(0<v<u for u,v in zip(values,values[1:])))
            for n in range(1025):
                self.assertTrue(isclose(q(g,n),q(g,-n),abs_tol=0,rel_tol=0))
        self.assertNotEqual(q(2,1),0)
    def test_policy(self):
        r=Registry(G,())
        self.assertEqual(r.run("future_information")["status"],"UNKNOWN")
        self.assertEqual(r.run("quine_chain",1)["status"],"DENIED")
        self.assertEqual(r.calls,0)
        r.stop();self.assertEqual(r.run("quine_chain",1)["status"],"STOPPED")
        r=Registry(G,("quine_chain",),max_calls=1)
        self.assertEqual(r.run("quine_chain",2)["status"],"UNKNOWN")
        self.assertEqual(r.calls,0);self.assertEqual(r.run("quine_chain",1)["status"],"COMPUTATIONALLY_TESTED")
        self.assertEqual(r.run("quine_chain",1)["status"],"UNKNOWN")
        self.assertEqual(r.calls,1)
    def test_core_separate_state_tm(self):
        r=Registry(G,("quine_chain","finite_tm"),max_calls=64)
        a=r.run("quine_chain",8);self.assertEqual(a["status"],"COMPUTATIONALLY_TESTED")
        self.assertEqual(set(a["result"]["hashes"]),{G_HASH})
        rows=0
        for x,k in itertools.product(range(4),range(6)):
            spec=[0,0,[x],[[0,x,0,(x+1)%4,1]],k]
            a=r.run("finite_tm",spec);self.assertEqual(a["status"],"COMPUTATIONALLY_TESTED")
            self.assertEqual(a["result"]["state"],independent_tm(spec));rows+=1
        self.assertEqual(rows,24)
        a=r.run("finite_tm",[0,0,[1],[],1]);b=r.run("finite_tm",[0,0,[2],[],1])
        self.assertNotEqual(a["result"]["state"],b["result"]["state"])
        self.assertEqual(sha(Path(G).read_bytes()),G_HASH)
    def test_production(self):
        r=Registry(G,("document_conversion",),max_calls=1)
        a=r.run("document_conversion",[{"id":"1","title":"測試","body":"a,b\n中文🙂"}])
        self.assertEqual(a["status"],"COMPUTATIONALLY_TESTED")
        self.assertEqual(a["result"]["input_sha256"],a["result"]["recovered_sha256"])
        self.assertEqual(a["result"]["net_profit"],"UNKNOWN")
        self.assertEqual(a["result"]["financial_settlement"],"NONE")
        self.assertEqual(a["calls_this_run"],1)
        self.assertEqual(r.run("document_conversion",[])["status"],"UNKNOWN")
if __name__=="__main__":unittest.main(verbosity=2)
