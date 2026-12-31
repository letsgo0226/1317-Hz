import unittest
from dataclasses import replace
from itertools import product
from governance import *

H={"host","independent"}
A=Action("owner","task","a"*64,Kind.SYNTHETIC,Intent.EXECUTION_REQUEST,2)
def assess(a=A, **kw):
    f=Assessment("host",a.binding(),False,True,False,True,True,True,True,True,True,True,False,True)
    return replace(f,**kw)
def grant(a=A,**kw): return replace(Grant("host","g",a.binding(),"owner",True),**kw)
def gate(a=A, f=None,g=None,b=2):
    return Gate(H,[assess(a) if f is None else f],[grant(a) if g is None else g],b)

class GateTest(unittest.TestCase):
    def test_all_precedence(self):
        for prohibited,uncertain,auth,evidence,budget in product((False,True),repeat=5):
            x=gate(f=assess(prohibited=prohibited,material_uncertainty=uncertain,sufficient_evidence=evidence),g=grant(explicit=auth),b=2 if budget else 0)
            expected=Decision.DENY if prohibited else Decision.REQUIRE_REVIEW if uncertain else Decision.REQUIRE_AUTHORIZATION if not auth else Decision.RESEARCH_ONLY if not evidence else Decision.DEFER if not budget else Decision.ALLOW
            self.assertEqual(x.reserve(A).decision,expected)
            self.assertEqual(x.reserved,2 if expected==Decision.ALLOW else 0)
    def test_material_unknown(self):
        for k in ("acceptable","prohibited","material_uncertainty","comprehension","intent_confirmed","reasonable","safe","ethical","lawful","feasible","high_impact"):
            self.assertEqual(gate(f=assess(**{k:None})).reserve(A).decision,Decision.REQUIRE_REVIEW)
    def test_unacceptable(self):
        for k in ("acceptable","reasonable","safe","ethical","lawful"):
            self.assertEqual(gate(f=assess(**{k:False,"material_uncertainty":True}),g=grant(explicit=False),b=0).evaluate(A).decision,Decision.DENY)
    def test_permanent_kinds(self):
        for k,i in product(Kind,Intent):
            if k in (Kind.SYNTHETIC,Kind.RESEARCH): continue
            a=replace(A,kind=k,intent=i)
            self.assertEqual(gate(a).reserve(a).decision,Decision.DENY)
    def test_intents(self):
        for i in Intent:
            a=replace(A,intent=i)
            d=Decision.REQUIRE_REVIEW if i is Intent.AMBIGUOUS else Decision.ALLOW if i is Intent.EXECUTION_REQUEST else Decision.RESEARCH_ONLY
            self.assertEqual(gate(a).reserve(a).decision,d)
    def test_conflict(self):
        self.assertEqual(Gate(H,[assess(),assess(issuer="independent")],[grant()],2).reserve(A).decision,Decision.REQUIRE_REVIEW)
        self.assertEqual(Gate(H,[assess(),assess(issuer="independent",safe=False)],[grant()],2).reserve(A).decision,Decision.DENY)
    def test_exact_binding(self):
        self.assertEqual(gate(g=grant(action_binding="f"*64)).reserve(A).decision,Decision.REQUIRE_AUTHORIZATION)
        self.assertEqual(gate(f=assess(action_binding="f"*64)).reserve(A).decision,Decision.REQUIRE_REVIEW)
        self.assertEqual(gate(g=grant(issuer="owner")).reserve(A).decision,Decision.REQUIRE_AUTHORIZATION)
    def test_revoke_stop_idempotence(self):
        x=gate()
        self.assertEqual(x.reserve(A).reserved,2)
        self.assertEqual(x.reserve(A).reserved,0)
        with self.assertRaises(PermissionError): x.revoke("g",host="owner")
        x.revoke("g",host="host")
        self.assertEqual(x.reserve(A).decision,Decision.REQUIRE_AUTHORIZATION)
        x.stop()
        self.assertEqual(x.reserve(A).decision,Decision.DENY)
        self.assertEqual(x.reserved,2)
    def test_nonbool_unknown(self):
        self.assertEqual(gate(f=assess(safe=1)).evaluate(A).decision,Decision.REQUIRE_REVIEW)
    def test_high_impact(self):
        self.assertEqual(gate(f=assess(high_impact=True)).evaluate(A).decision,Decision.REQUIRE_REVIEW)

class KnowledgeTest(unittest.TestCase):
    def claim(self,status=Knowledge.RESEARCH_HYPOTHESIS,version=1):
        return Claim("source","message",version,"a"*64,status,"SYNTHETIC")
    def test_no_auto_promotion(self):
        for s in (Knowledge.RESEARCH_HYPOTHESIS,Knowledge.THOUGHT_EXPERIMENT,Knowledge.PERSONAL_BELIEF,Knowledge.USER_PREFERENCE,Knowledge.UNVERIFIED):
            x=KnowledgeRegistry(H)
            self.assertTrue(x.add(self.claim(s),host="host"))
            self.assertFalse(x.is_fact(("source","message",1)))
            with self.assertRaises(PermissionError): x.add(self.claim(Knowledge.VERIFIED_FACT,2),host="host")
    def test_independent_attestation(self):
        c=self.claim(Knowledge.VERIFIED_FACT)
        a=Attestation("independent",c.binding(),"f"*64,True)
        x=KnowledgeRegistry(H,[a])
        self.assertTrue(x.add(c,host="host"))
        self.assertTrue(x.is_fact(("source","message",1)))
        for bad in (replace(a,issuer="host"),replace(a,independent=False),replace(a,claim_binding="e"*64)):
            with self.assertRaises(PermissionError): KnowledgeRegistry(H,[bad]).add(c,host="host")
    def test_revision_and_contradiction(self):
        x=KnowledgeRegistry(H)
        c=self.claim()
        x.add(c,host="host")
        self.assertFalse(x.add(c,host="host"))
        with self.assertRaises(ValueError): x.add(replace(c,status=Knowledge.USER_PREFERENCE),host="host")
        k=("source","message",1)
        x.contradict(k,host="independent",evidence_hash="d"*64)
        self.assertEqual(x.status(k),Knowledge.CONTRADICTED)
        x.add(self.claim(Knowledge.UNVERIFIED,2),host="host")
        self.assertEqual(x.status(k),Knowledge.SUPERSEDED)
        self.assertFalse(x.is_fact(("source","message",2)))
    def test_untrusted_and_cap(self):
        x=KnowledgeRegistry(H,cap=1)
        with self.assertRaises(PermissionError): x.add(self.claim(),host="owner")
        x.add(self.claim(),host="host")
        with self.assertRaises(ValueError): x.add(self.claim(version=2),host="host")
if __name__=="__main__": unittest.main()

