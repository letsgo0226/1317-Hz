import json,sys,unittest,tempfile,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'src/timeline'))
sys.path.insert(0,str(P/'src/registry'))
from simulator import Timeline, PIN
from gvm.machine import Lab
from gvm.evolution import evaluate
from infinity_research import R1,C
from fractions import Fraction as F

class Integrated(unittest.TestCase):
    def test_original_and_vendor(self):
        a=(P.parent/'1317-Hz.sh').read_bytes()
        b=(P/'src/timeline/prior/1317-Hz.sh').read_bytes()
        self.assertEqual(a,b); self.assertEqual(hashlib.sha256(a).hexdigest(),PIN)
        self.assertEqual(len(a),1317)
    def test_persistent_gvm_and_signed_timeline(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'state.sqlite'
            with Lab(db) as vm:
                vm.create('U0',{'A':5,'B':0})
                sid=vm.snapshot('U0')
                vm.apply('U0',[{'op':'tick','delta':2},{'op':'mark','key':'m','p':3,'k':1}])
                self.assertEqual(vm.view('U0')['state']['memory']['m'],'9')
                vm.restore('U0',sid)
                self.assertEqual(vm.view('U0')['state']['time'],0)
            with Lab(db) as vm:
                self.assertEqual(vm.view('U0')['state']['core'],PIN)
                self.assertEqual(vm.view('U0')['state']['time'],0)
        t=Timeline({'A':5,'B':0},budget=8)
        t.move('root',-2,authorized=True)
        s=t.snapshot('root',authorized=True)
        t.fork('root',s,'future',authorized=True)
        t.move('future',4,authorized=True)
        self.assertEqual(t.view()['state']['time'],-2)
        self.assertEqual(t.view('future')['state']['time'],2)
        self.assertEqual(t.view()['state']['core'],t.view('future')['state']['core'])
        self.assertEqual(R1(F(-2)),R1(F(2)))
    def test_abstract_capacity_not_meter(self):
        t=Timeline({'A':0},budget=2)
        self.assertGreater(C(F(1),F(2),100),2**99)
        t.move('root',1,authorized=True)
        t.move('root',-1,authorized=True)
        self.assertEqual(t.view()['remaining'],0)
        with self.assertRaises(ValueError):t.move('root',1,authorized=True)
        self.assertEqual(t.view()['state']['time'],0)
    def test_review_only_repair(self):
        r=evaluate()
        self.assertEqual(r['candidates'],16)
        self.assertEqual(r['actual_G_checks'],8)
        self.assertFalse(r['installed'])
        self.assertEqual(r['ambiguous_partial_candidates'],2)


    def test_enriched_finite_roundtrip(self):
        for i in range(-100,101):
            for j in range(1,8):
                x=F(i,j)
                u=1/(1+x*x); v=x*u
                self.assertEqual(v/u,x)
                if x!=0:self.assertNotEqual((u,v),(u,-v))
        a=F(2**20)
        e=lambda x:(1/(1+x*x),x/(1+x*x))
        for x in (-a,a):
            self.assertLess(abs(e(x)[0]),F(1,10**5))
            self.assertLess(abs(e(x)[1]),F(1,10**5))
if __name__=='__main__': unittest.main()

