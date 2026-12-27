import copy
import itertools
import random
import unittest
import reasoning as R
import independent_checks as O

def kb(facts, rules):
    return {"schema":1,"facts":[{"atom":a,"source":s} for a,s in facts],
            "rules":[{"id":f"r{i}","if":ls,"then":h,"source":f"S{i}"} for i,(ls,h) in enumerate(rules)]}
def lit(a,positive=True):return {"atom":a,"positive":positive}
def cnf(atoms,clauses):return {"atoms":atoms,"clauses":clauses}

class Reasoning(unittest.TestCase):
    def test_core(self):
        self.assertEqual(R.verify_core()["sha256"],R.CORE_SHA256)
    def test_and_complete_input_space(self):
        b=R.Backend()
        for n in range(5):
            for bits in itertools.product((False,True),repeat=n):
                self.assertEqual(b.conjunction(bits),all(bits))
        self.assertEqual(b.actual_g_calls,31)
    def test_cnf_complete_small_boolean_tapes(self):
        b=R.Backend()
        # all formula tapes: <=2 clauses, each <=2 literals, 7 options.
        c=[(),(False,),(True,),*(itertools.product((False,True),repeat=2))]
        total=0
        for n in range(3):
            for clauses in itertools.product(c,repeat=n):
                self.assertEqual(b.cnf(clauses),all(any(x) for x in clauses))
                total+=1
        self.assertEqual(total,57);self.assertEqual(b.actual_g_calls,total)
    def test_chain_and_duplicates(self):
        k=kb([("A","Text1"),("A","Text2")],[(["A"],"B"),(["A","B"],"C")])
        out=R.entail(k,"C")
        self.assertEqual(out["status"],"ENTAILED")
        self.assertEqual(out["proof"]["A"]["sources"],["Text1","Text2"])
        self.assertTrue(O.verify_horn_result(k,out))
        self.assertGreater(out["actual_G_run_calls"],0)
        archived=R.upstream.archive(k)
        self.assertEqual(R.upstream.restore(archived,archived["sha256"]),k)
        with self.assertRaises(ValueError):R.upstream.restore(archived,"0"*64)
    def test_circular_non_entailment(self):
        k=kb([],[(["A"],"B"),(["B"],"A")])
        out=R.entail(k,"A")
        self.assertEqual(out["status"],"NOT_ENTAILED")
        self.assertTrue(O.verify_horn_result(k,out))
        self.assertEqual(out["derived"],[])
    def test_unknown_is_not_false(self):
        k=kb([("A","Text")],[(["A"],"B"),(["B"],"C")])
        out=R.entail(k,"C",budget=1)
        self.assertEqual(out["status"],"UNKNOWN")
        self.assertTrue(O.horn_entails(k,"C"))
        self.assertTrue(O.verify_horn_result(k,out))
    def test_forged_proof_rejected(self):
        k=kb([],[(["A"],"B"),(["B"],"A")])
        o=R.entail(k,"A")
        forgery=copy.deepcopy(o)
        forgery.update(status="ENTAILED",derived=["A","B"],proof={
            "A":{"kind":"DEDUCED","rule":"r1","source":"S1","premises":["B"]},
            "B":{"kind":"DEDUCED","rule":"r0","source":"S0","premises":["A"]}})
        self.assertFalse(O.verify_horn_result(k,forgery))
    def test_cnf_sat_unsat_unknown(self):
        unsat=cnf(["A"],[[lit("A")],[lit("A",False)]])
        sat=cnf(["A","B"],[[lit("A")],[lit("B")]])
        self.assertEqual(R.solve(unsat)["status"],"UNSAT")
        s=R.solve(sat)
        self.assertEqual(s["status"],"SAT")
        self.assertTrue(O.cnf_model_valid(sat,s["assignment"]))
        self.assertEqual(R.solve(sat,budget=2)["status"],"UNKNOWN")
        self.assertEqual(R.solve(cnf([],[]))["status"],"SAT")
        self.assertEqual(R.solve(cnf([], [[]]))["status"],"UNSAT")
    def test_schema_bounds_and_no_code(self):
        for bad in (True,-1,2049):
            with self.assertRaises(ValueError):R.entail(kb([],[]),"A",budget=bad)
        with self.assertRaises(ValueError):R.entail(kb([("$(ls)","X")],[]),"A")
        with self.assertRaises(ValueError):R.solve(cnf(["A"],[[lit("B")]]))
        with self.assertRaises(ValueError):R.upstream.strict_json(b'{"x":1,"x":2}')
    def test_random_horn_against_truth_table(self):
        # Fixed synthetic evaluation seed, generated independently of model;
        # no training or tuning. Exhaustively check 32 valuations per query.
        rng=random.Random(20261227); atoms=list("ABCDE"); backend=R.Backend()
        for _ in range(96):
            facts=[(a,"Synthetic") for a in atoms if rng.randrange(4)==0]
            rules=[(rng.sample(atoms,rng.randint(1,3)),rng.choice(atoms)) for _ in range(rng.randint(0,9))]
            k=kb(facts,rules)
            for q in atoms:
                out=R.entail(k,q,backend=backend)
                self.assertEqual(out["status"],"ENTAILED" if O.horn_entails(k,q) else "NOT_ENTAILED")
                self.assertTrue(O.verify_horn_result(k,out))
                self.assertEqual(out["status"]=="ENTAILED",q in R.upstream.infer(k)["derived"])
        self.assertGreater(backend.actual_g_calls,0)
    def test_random_cnf_against_truth_table(self):
        rng=random.Random(9317); atoms=list("ABCD"); backend=R.Backend()
        for _ in range(48):
            clauses=[[lit(a,rng.choice([True,False])) for a in rng.sample(atoms,rng.randint(0,3))]
                     for _ in range(rng.randint(0,6))]
            c=cnf(atoms,clauses)
            s=R.solve(c,backend=backend)
            self.assertEqual(s["status"],"SAT" if O.cnf_oracle(c) else "UNSAT")
            if s["status"]=="SAT":self.assertTrue(O.cnf_model_valid(c,s["assignment"]))
            else:self.assertEqual(s["assignments_checked"],16)
        self.assertGreater(backend.actual_g_calls,0)

if __name__=="__main__":
    unittest.main(verbosity=2)
