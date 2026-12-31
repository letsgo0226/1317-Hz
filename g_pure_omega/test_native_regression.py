import itertools,json,pathlib,subprocess,unittest
from unittest.mock import patch
from gate_adapter import *

class NativeRegression(unittest.TestCase):
    def test_all_inputs_all_budgets(self):
        count=0
        for bits in itertools.product((0,1),repeat=6):
            for steps in range(7):
                r=evaluate(bits,steps,revoked=False)
                self.assertTrue(r["native_executed"])
                self.assertEqual(r["finite_accept"],all(bits) and steps==6)
                self.assertFalse(r["external_authority"])
                self.assertFalse(r["external_execution"])
                count+=1
        self.assertEqual(count,448)
    def test_revocation_and_unknown(self):
        with patch("gate_adapter.invoke_native") as invoke:
            for bits in itertools.product((0,1),repeat=6):
                for revoked in (True,None,"false",0):
                    self.assertFalse(evaluate(bits,6,revoked=revoked)["finite_accept"])
            invoke.assert_not_called()
    def test_malformed_rejected_without_native(self):
        invalid=[[],[1]*5,[1]*7,[True]*6,[1.0]*6,["1"]*6,[None]*6,[2]*6,[-1]*6,"111111",{},None]
        with patch("gate_adapter.invoke_native") as invoke:
            for flags in invalid:self.assertFalse(evaluate(flags,6,revoked=False)["finite_accept"])
            for steps in (-1,7,True,6.0,"6",None):
                self.assertFalse(evaluate([1]*6,steps,revoked=False)["finite_accept"])
            invoke.assert_not_called()
    def test_invalid_native_symbols(self):
        s=reference_spec()
        for pos in range(6):
            for sym in (2,9):
                bits=[1]*6;bits[pos]=sym
                q,h,t,halted=invoke_native([0,0,bits,s["transitions"],6])
                self.assertTrue(halted)
                self.assertEqual(q,pos)
                self.assertNotEqual(q,s["accept"])
    def test_native_invalid_payloads(self):
        s=reference_spec()
        for payload in ([0,0,[-1]*6,s["transitions"],6],[0,0,[True]*6,s["transitions"],6],
                        [0,0,[1]*6,s["transitions"],-1],[0,0,[1]*6,s["transitions"],True],[0,"0",[1]*6,s["transitions"],6],
                        [0,0,[1]*6,s["transitions"]+s["transitions"],6]):
            with self.assertRaises(subprocess.CalledProcessError):invoke_native(payload)
    def test_missing_cells_raw_and_wrapper(self):
        s=reference_spec()
        for n in range(6):
            q,_,_,halted=invoke_native([0,0,[1]*n,s["transitions"],6])
            self.assertEqual(q,s["reject"]);self.assertTrue(halted)
            self.assertFalse(evaluate([1]*n,6,revoked=False)["finite_accept"])
    def test_raw_boundary_counterexamples(self):
        # These are scope limitations of G API on unrestricted payloads, not permitted wrapper calls.
        s=reference_spec()
        q,_,_,h=invoke_native([0,0,[1]*6+[0],s["transitions"],6])
        self.assertEqual(q,6);self.assertTrue(h)
        q,_,_,h=invoke_native([6,0,[],s["transitions"],0])
        self.assertEqual(q,6);self.assertTrue(h)
        self.assertFalse(evaluate([1]*6+[0],6,revoked=False)["finite_accept"])
        with self.assertRaises(TypeError):evaluate([1]*6,6,revoked=False,initial_state=6)
    def test_fail_closed_on_native_error(self):
        with patch("gate_adapter.invoke_native",side_effect=subprocess.TimeoutExpired("G",10)):
            self.assertFalse(evaluate([1]*6,6,revoked=False)["finite_accept"])
        with patch("gate_adapter.reference_spec",side_effect=ValueError("pin")):
            self.assertFalse(evaluate([1]*6,6,revoked=False)["finite_accept"])
        with patch("gate_adapter.invoke_native",return_value=[6,0,[],True]):
            self.assertFalse(evaluate([1]*6,6,revoked=False)["finite_accept"])

if __name__=="__main__":unittest.main()
