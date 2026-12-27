"""Small finite oracle checks. Deliberately do not call solver implementation."""
from itertools import product

def satisfying_assignments(kb, query):
    atoms=sorted({query,*[f["atom"] for f in kb["facts"]],
                  *[r["then"] for r in kb["rules"]],
                  *[a for r in kb["rules"] for a in r["if"]]})
    if len(atoms)>8:raise ValueError("oracle bound")
    for bits in product((False,True),repeat=len(atoms)):
        v=dict(zip(atoms,bits))
        if any(not v[f["atom"]] for f in kb["facts"]):continue
        # Formula (~p1 or ~p2 or ... or conclusion) for each implication.
        if any(not (v[r["then"]] or any(not v[a] for a in r["if"])) for r in kb["rules"]):continue
        yield v

def horn_entails(kb,query):
    return all(v[query] for v in satisfying_assignments(kb,query))

def verify_horn_result(kb,result):
    proof=result["proof"]
    facts={}
    rules={r["id"]:r for r in kb["rules"]}
    for f in kb["facts"]:
        facts.setdefault(f["atom"],set()).add(f["source"])
    valid=set()
    for a,p in proof.items():
        if p["kind"]=="ASSUMED":
            if a not in facts or set(p["sources"])!=facts[a]:return False
            valid.add(a)
        elif p["kind"]=="DEDUCED":
            r=rules.get(p["rule"])
            if r is None or r["then"]!=a or r["if"]!=p["premises"] or r["source"]!=p["source"]:return False
        else:return False
    if not set(facts)<=valid:return False
    # Independent topological replay, excludes circular self-support.
    while True:
        new={a for a,p in proof.items() if p["kind"]=="DEDUCED" and all(b in valid for b in p["premises"])}
        if new<=valid:break
        valid|=new
    if valid!=set(proof) or sorted(valid)!=result["derived"]:return False
    query=result["query"]
    if result["status"]=="ENTAILED":
        return query in valid and horn_entails(kb,query)
    if result["status"]=="NOT_ENTAILED":
        # Least model provides an explicit countermodel; all facts true and
        # each implication holds under truth assignment valid.
        atoms={query,*[f["atom"] for f in kb["facts"]],*[r["then"] for r in kb["rules"]],
               *[a for r in kb["rules"] for a in r["if"]]}
        model=result.get("countermodel")
        return model=={a:a in valid for a in atoms} and query not in valid and all((r["then"] in valid) or any(a not in valid for a in r["if"]) for r in kb["rules"]) and not horn_entails(kb,query)
    if result["status"]=="UNKNOWN":
        return query not in valid
    return False

def cnf_model_valid(cnf,assignment):
    return set(assignment)==set(cnf["atoms"]) and all(type(v) is bool for v in assignment.values()) and all(
        any(assignment[lit["atom"]] is lit["positive"] for lit in c)
        for c in cnf["clauses"])

def cnf_oracle(cnf):
    atoms=cnf["atoms"]
    return any(cnf_model_valid(cnf,dict(zip(atoms,bits))) for bits in product((True,False),repeat=len(atoms)))
