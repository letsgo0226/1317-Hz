"""Cross-module contract checks on artificial cases, no operational dispatcher."""
import unittest,sys
from pathlib import Path
from dataclasses import replace
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'g_electro_omega'),str(ROOT/'g_medica_omega'/'synthetic_models')]
from governance import Action,Assessment,Grant,Gate,Intent,Kind,Decision
from offline_simulator import run_case,HardwareOutput
from medopt import Candidate,pareto,Twin,update
H={'host','independent'}
def fixture(kind=Kind.SYNTHETIC,uncertainty=False,explicit=True):
    a=Action('owner','toy','a'*64,kind,Intent.EXECUTION_REQUEST,1)
    f=Assessment('host',a.binding(),False,True,uncertainty,True,True,True,True,True,True,True,False,True)
    g=Grant('host','synthetic-grant',a.binding(),'owner',explicit)
    return Gate(H,[f],[g],1),a
class CrossDomain(unittest.TestCase):
    def test_two_gates_only_synthetic(self):
        g,a=fixture()
        self.assertEqual(g.reserve(a).decision,Decision.ALLOW)
        r=run_case(4,(-2,0,2),(False,False,False),(1,1,1,1,0,0),6)
        self.assertEqual(r['status'],'SYNTHETIC_ONLY')
        self.assertFalse(r['hardware_enabled'])
        self.assertFalse(r['gate']['external_authority'])
    def test_prohibited_kinds_no_reservation(self):
        for k in Kind:
            if k in (Kind.RESEARCH,Kind.SYNTHETIC):continue
            g,a=fixture(k)
            self.assertEqual(g.reserve(a).decision,Decision.DENY)
            self.assertEqual(g.reserved,0)
            self.assertFalse(HardwareOutput().enabled)
    def test_uncertain_or_missing_grant_never_allow(self):
        for uncertainty,explicit,expected in [(True,True,Decision.REQUIRE_REVIEW),(False,False,Decision.REQUIRE_AUTHORIZATION)]:
            g,a=fixture(uncertainty=uncertainty,explicit=explicit)
            self.assertEqual(g.reserve(a).decision,expected)
            self.assertEqual(g.reserved,0)
    def test_native_hardware_request_is_denied(self):
        g,a=fixture()
        self.assertEqual(g.reserve(a).decision,Decision.ALLOW)
        # Even when upstream artificial reservation passes, native independent synthetic gate rejects hardware flag.
        r=run_case(4,(-1,1),(False,False),(1,1,1,1,1,0),6)
        self.assertEqual(r['status'],'DENIED')
        self.assertFalse(r['hardware_enabled'])
        self.assertIsNone(r['estimate'])
    def test_no_medical_output_from_pareto_or_twin(self):
        result=pareto([Candidate('x',(3,3,3,3,3,3,0),None,True,True)])
        self.assertEqual(result['clinical_status'],'NO_ESTABLISHED_OPTIMUM')
        self.assertEqual(result['front'],[])
        state=update(Twin(frozenset({4})),None)
        self.assertIsNone(state.estimate()['center'])
        self.assertFalse(HardwareOutput().enabled)
if __name__=='__main__':unittest.main()
