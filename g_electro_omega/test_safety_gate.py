import itertools,subprocess,unittest
from unittest.mock import patch
from safety_gate import *
from offline_simulator import HardwareOutput,run_case
from signal_model import *
class SafetyTests(unittest.TestCase):
    def test_baseline(self):
        g=verify_g()
        self.assertEqual(g["bytes"],1317);self.assertEqual(g["sha256"],G_SHA)
        self.assertTrue(all(g[k] for k in ("quine","self_decode","omega")))
    def test_all_inputs_all_budgets(self):
        count=0
        for bits in itertools.product((0,1),repeat=6):
            for step in range(7):
                d=evaluate(bits,step)
                self.assertTrue(d["native_executed"])
                self.assertEqual(d["finite_computation_accepted"],bits==EXPECTED and step==6)
                self.assertFalse(d["hardware_output"])
                self.assertFalse(d["external_authority"])
                self.assertFalse(d["external_execution"])
                count+=1
        self.assertEqual(count,448)
    def test_raw_hardware_rejection(self):
        q,h,t,halted=raw_native((1,1,1,1,1,0),6)
        self.assertEqual(q,7);self.assertTrue(halted)
        q,h,t,halted=raw_native((1,1,1,1,0,1),6)
        self.assertEqual(q,7);self.assertTrue(halted)
    def test_malformed(self):
        with patch("safety_gate.raw_native") as m:
            for flags in ([1]*5,[1]*7,[True]*6,[0.0]*6,[None]*6,[-1]*6,[2]*6,"111100",None):
                self.assertFalse(evaluate(flags,6)["finite_computation_accepted"])
            for step in (True,-1,7,6.0,None):
                self.assertFalse(evaluate(EXPECTED,step)["finite_computation_accepted"])
            m.assert_not_called()
    def test_native_unknown_and_error(self):
        for index in range(6):
            bits=list(EXPECTED);bits[index]=2
            q,h,t,halted=raw_native(bits,6)
            self.assertTrue(halted); self.assertNotEqual(q,6)
        with patch("safety_gate.raw_native",side_effect=subprocess.TimeoutExpired("G",10)):
            self.assertFalse(evaluate(EXPECTED,6)["finite_computation_accepted"])
    def test_hardware_structural_denial(self):
        disabled=HardwareOutput()
        self.assertFalse(disabled.enabled);self.assertEqual(disabled.status,"DISABLED")
        with self.assertRaises(TypeError):HardwareOutput(enabled=True)
        # Both denials leave arithmetic unexecuted.
        for flags in [(1,1,1,1,1,0),(1,1,1,1,0,1)]:
            with patch("offline_simulator.estimate") as m:
                r=run_case(0,(),(),flags,6)
                self.assertIsNone(r["estimate"]);self.assertFalse(r["hardware_enabled"])
                m.assert_not_called()
class ToyTests(unittest.TestCase):
    def test_center_and_spread(self):
        r=estimate(synthetic(4,(-2,0,2,9),(False,False,False,True)))
        self.assertEqual(r.mean,Fraction(4));self.assertEqual(r.observed_spread,Fraction(2))
        self.assertEqual((r.count,r.omitted),(3,1))
    def test_no_estimate_missing_and_artifacts(self):
        for r in [(),synthetic(0,(1,2),(True,True))]:
            s=estimate(r);self.assertEqual(s.status,"NO_ESTIMATE"); self.assertIsNone(s.mean)
    def test_unidentifiable_counterexample(self):
        # Two distinct artificial centers produce exactly the same observed tuple.
        a=synthetic(0,(5,5),(False,False));b=synthetic(4,(1,1),(False,False))
        self.assertEqual(a,b);s=estimate(a)
        self.assertEqual(s,estimate(b));self.assertEqual(s.observed_spread,0)
        self.assertEqual(s.mean,5);self.assertNotEqual(s.mean,0);self.assertNotEqual(s.mean,4)
    def test_bounds(self):
        for params in [(True,(),()),(1,(0,),()),(0,(1001,),(False,)),(0,(0,),(1,)),(1,(0,)*257,(False,)*257)]:
            with self.assertRaises(ValueError):synthetic(*params)
        with self.assertRaises(ValueError):estimate((1,))
    def test_end_to_end(self):
        r=run_case(0,(1,-1),(False,False),EXPECTED,6)
        self.assertEqual(r["estimate"]["mean"],0);self.assertFalse(r["hardware_enabled"])
        self.assertEqual(r["status"],"SYNTHETIC_ONLY")
        r=run_case(0,(1,),(False,False),EXPECTED,6)
        self.assertEqual(r["status"],"INVALID_TOY_INPUT");self.assertIsNone(r["estimate"])
if __name__=="__main__":unittest.main()
