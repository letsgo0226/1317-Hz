"""G-AGI-Omega bounded symbolic prototype. No model, network, or generated code.

ST02/03/07/15/16 only: exact structured representation, conditional Horn
entailment, provenance, finite CNF search and independent testable claims.
"""
from __future__ import annotations
import argparse
from itertools import product
import json
import subprocess
from pathlib import Path
from typing import Iterable
import anamnesis_v020 as upstream

ROOT = Path(__file__).resolve().parent
CORE_SHA256 = upstream.SHA
MAX_ATOMS_CNF = 8
MAX_CLAUSES = 32
MAX_CHECKS = 2048
# A G.run call scans actual tape data; no precomputed truth table. States:
# q0 = current clause not yet true; q1 = clause true; q2 reject; q3 accept.
# symbols 0/1 encode literal truth, 2 marks clause end, 3 marks formula end.
# Empty clause rejected, empty formula accepted, halt state has no rules.
CNF_TM = [
    [0,0,0,0,1],[0,1,1,1,1],[0,2,2,2,0],[0,3,3,3,0],
    [1,0,1,0,1],[1,1,1,1,1],[1,2,0,2,1],
]
# A conjunction TM scans a bit vector; any zero rejects. Empty accepts.
# q0 scan; q1 reject; q2 accept.
AND_TM = [[0,0,1,0,0],[0,1,0,1,1],[0,2,2,2,0]]

def verify_core():
    data = upstream.check_g()
    if upstream.g("quine") != data or upstream.g("omega").strip() != b"True":
        raise ValueError("G identity mismatch")
    encoded=upstream.g("self").strip().decode("ascii")
    if upstream.g("decode", encoded)!=data:
        raise ValueError("G reversible core mismatch")
    if (ROOT/"1317-Hz.sh").read_bytes()!=data:
        raise ValueError("G copies differ")
    return {"bytes":len(data),"sha256":upstream.H(data),"quine":True,"omega":True,"self_decode":True}

class Backend:
    """Conjunction/CNF truth evaluation via actual G execution or Python reference.

    Local subprocess, fixed verified G script, JSON data only, no shell expansion.
    For repeated inputs cache completed G results; cap total input and call count.
    """
    def __init__(self, mode="g"):
        if mode not in {"g","python"}:
            raise ValueError("backend")
        self.mode=mode
        self.actual_g_calls=0
        self.cache_hits=0
        self._cache={}
    def _tm(self,name,tape,rules,terminal_accept):
        tup=(name,tuple(tape))
        if tup in self._cache:
            self.cache_hits+=1
            return self._cache[tup]
        if self.actual_g_calls>=MAX_CHECKS:
            raise RuntimeError("G call budget")
        if len(tape)>4096 or any(type(x) is not int or not 0<=x<=3 for x in tape):
            raise ValueError("tape bound")
        q,h,cells,halted=json.loads(upstream.g("run",json.dumps([0,0,tape,rules,len(tape)+1],separators=(",",":"))))
        self.actual_g_calls+=1
        rejects={"and":1,"cnf":2}
        if not halted or q not in (rejects[name],terminal_accept) or not 0<=h<len(tape):
            raise RuntimeError("unexpected machine end")
        # Tape must be unchanged because both machines are pure inspectors.
        if cells != [[i,x] for i,x in enumerate(tape)]:
            raise RuntimeError("machine modified tape")
        result=q==terminal_accept
        self._cache[tup]=result
        return result
    def conjunction(self,bits: Iterable[bool]):
        bits=tuple(bits)
        if len(bits)>8 or any(type(x) is not bool for x in bits):
            raise ValueError("conjunction bound")
        if self.mode=="python":
            return all(bits)
        return self._tm("and",[int(x) for x in bits]+[2],AND_TM,2)
    def cnf(self,clauses: Iterable[Iterable[bool]]):
        clauses=tuple(tuple(c) for c in clauses)
        if len(clauses)>MAX_CLAUSES or any(len(c)>MAX_ATOMS_CNF or any(type(x) is not bool for x in c) for c in clauses):
            raise ValueError("CNF size bound")
        if self.mode=="python":
            return all(any(c) for c in clauses)
        tape=[x for c in clauses for x in [*(int(v) for v in c),2]]+[3]
        return self._tm("cnf",tape,CNF_TM,3)
    def stats(self):
        return {"backend":self.mode,"actual_G_run_calls":self.actual_g_calls,"cache_hits":self.cache_hits}

def _budget(n,maximum=MAX_CHECKS):
    if type(n) is not int or not 0<=n<=maximum:
        raise ValueError("invalid budget")
    return n

def entail(kb, query, budget=MAX_CHECKS, mode="g", backend=None):
    """Least-model conditional inference. UNKNOWN iff work limit interrupts search.
    NOT_ENTAILED is finite closed-model result, not proof of the negated query.
    """
    upstream.validate(kb)
    if not upstream.atom(query):
        raise ValueError("query atom")
    _budget(budget)
    backend=Backend(mode) if backend is None else backend
    checks=0
    proof={}
    for fact in kb["facts"]:
        entry=proof.setdefault(fact["atom"],{"kind":"ASSUMED","sources":[]})
        if fact["source"] not in entry["sources"]:
            entry["sources"].append(fact["source"])
    def result(status):
        out={"status":status,"query":query,"assumptions_are_not_external_truth":True,
             "derived":sorted(proof),"proof":proof,"rule_checks":checks,**backend.stats()}
        if status=="NOT_ENTAILED":
            atoms={query,*[f["atom"] for f in kb["facts"]],*[r["then"] for r in kb["rules"]],
                   *[a for r in kb["rules"] for a in r["if"]]}
            out["countermodel"]={a:a in proof for a in sorted(atoms)}
        return out
    if query in proof:return result("ENTAILED")
    rules=sorted(kb["rules"],key=lambda r:r["id"])
    # Finite domain is bounded by upstream.validate (<=32 atoms).
    for _ in range(33):
        changed=False
        for rule in rules:
            if rule["then"] in proof:
                continue
            if checks>=budget:
                return result("UNKNOWN")
            checks+=1
            if backend.conjunction(tuple(a in proof for a in rule["if"])):
                proof[rule["then"]]={"kind":"DEDUCED","rule":rule["id"],
                                     "source":rule["source"],"premises":rule["if"]}
                changed=True
                if query in proof:return result("ENTAILED")
        if not changed:return result("NOT_ENTAILED")
    raise AssertionError("finite closure bound violated")

def validate_cnf(cnf):
    if type(cnf) is not dict or set(cnf)!={"atoms","clauses"}:
        raise ValueError("CNF schema")
    atoms,clauses=cnf["atoms"],cnf["clauses"]
    if type(atoms) is not list or len(atoms)>MAX_ATOMS_CNF or not all(upstream.atom(v) for v in atoms) or len(set(atoms))!=len(atoms):
        raise ValueError("CNF atoms")
    if type(clauses) is not list or len(clauses)>MAX_CLAUSES:
        raise ValueError("CNF clauses")
    for c in clauses:
        if type(c) is not list or len(c)>MAX_ATOMS_CNF:
            raise ValueError("clause length")
        for lit in c:
            if type(lit) is not dict or set(lit)!={"atom","positive"} or lit["atom"] not in atoms or type(lit["positive"]) is not bool:
                raise ValueError("literal schema")
    return cnf

def solve(cnf, budget=256, mode="g", backend=None):
    """Lexicographic finite search. SAT, exhaustive UNSAT, or budget UNKNOWN."""
    validate_cnf(cnf); _budget(budget,256)
    backend=Backend(mode) if backend is None else backend
    attempts=0
    def report(status,model=None):
        return {"status":status,"assignment":model,"assignments_checked":attempts,**backend.stats()}
    for bits in product((False,True),repeat=len(cnf["atoms"])):
        if attempts>=budget:return report("UNKNOWN")
        assignment=dict(zip(cnf["atoms"],bits))
        attempts+=1
        clauses=[[assignment[lit["atom"]]==lit["positive"] for lit in c] for c in cnf["clauses"]]
        if backend.cnf(clauses):return report("SAT",assignment)
    return report("UNSAT")

def request(obj):
    if type(obj) is not dict:raise ValueError("request")
    op=obj.get("op")
    if op=="verify-core" and set(obj)=={"op"}:return verify_core()
    allowed={"op","kb","query","budget","backend"} if op=="entail" else {"op","cnf","budget","backend"}
    if not set(obj)<=allowed:raise ValueError("unknown field")
    if op=="entail":return entail(obj["kb"],obj["query"],obj.get("budget",MAX_CHECKS),obj.get("backend","g"))
    if op=="solve":return solve(obj["cnf"],obj.get("budget",256),obj.get("backend","g"))
    raise ValueError("unknown operation")

if __name__=="__main__":
    import sys
    try:
        print(upstream.canonical(request(upstream.strict_json(sys.stdin.buffer.read(upstream.MAX_BYTES+1)))).decode("ascii"))
    except (ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"ERROR","error":str(e)}),file=sys.stderr)
        raise SystemExit(2)
