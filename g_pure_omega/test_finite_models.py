import unittest,itertools
from hashlib import sha256
from fractions import Fraction
from finite_models import *
class TestFiniteModels(unittest.TestCase):
    def test_orbits(self):
        checked=0
        for n in range(1,5):
            for f in itertools.product(range(n),repeat=n):
                for s in range(n):
                    r=finite_orbit(list(f),s,n+1)
                    self.assertIn(r['status'],('FIXED','CYCLE'))
                    self.assertEqual(r['trace'][-1],r['trace'][-1-r['period']])
                    self.assertEqual(r['status']=='FIXED',r['period']==1)
                    self.assertTrue(all(f[x]==y for x,y in zip(r['trace'],r['trace'][1:])))
                    checked+=1
        self.assertEqual(checked,1114)
        self.assertEqual(finite_orbit([1,0],0,0)['status'],'BUDGET_EXHAUSTED')
    def test_replica(self):
        b=b'synthetic-evidence';h=sha256(b).hexdigest()
        for a,c in itertools.product((b,b'bad'),repeat=2):
            r=recover_replica(h,[('A',a),('B',c)])
            self.assertEqual(r['status']=='BYTES_RECOVERED',b in (a,c))
        with self.assertRaises(ValueError):recover_replica(h,[('A',b),('A',b)])
    def test_ledger(self):
        checked=0
        for opening in range(4):
            for x in itertools.product(range(4),repeat=4):
                f=[(x[0],x[1]),(x[2],x[3])]
                r=synthetic_balance(opening,f)
                expected=[opening,opening+x[0]-x[1],opening+sum(x[::2])-sum(x[1::2])]
                self.assertEqual(r['status']=='SIMULATED_ONLY',min(expected)>=0)
                if min(expected)>=0:self.assertEqual(r['trace'],expected)
                checked+=1
        self.assertEqual(checked,1024)
    def test_matrix(self):
        for a,b,c,d,x,y in itertools.product((-1,0,1),repeat=6):
            r=optical_linear_model([[a,b],[c,d]],[x,y])
            self.assertEqual(r,[a*x+b*y,c*x+d*y])
        with self.assertRaises(ValueError):optical_linear_model([[1,0]],[1])
    def test_infinity(self):
        for n in range(-1000,1001):
            u,v=infinity_sample(n)
            self.assertEqual(v/u,n)
            self.assertEqual(u,infinity_sample(-n)[0])
        self.assertEqual(infinity_sample(0),(Fraction(1),Fraction(0)))
        self.assertNotEqual(infinity_sample(-1),infinity_sample(1))
    def test_upa(self):
        for e,s,t in itertools.product((False,None,True),repeat=3):
            r=classify_upa(e,s,t)
            self.assertEqual(r=='RESEARCH_ONLY',e is s is t is True)
            self.assertNotEqual(r,'ALLOW')
if __name__=='__main__':unittest.main()
