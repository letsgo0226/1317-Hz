"""Bounded function-free positive Horn clauses, typed finite atoms and proof provenance.
No negation-as-failure, no untrusted text execution, no general first-order completeness claim."""
import re,itertools
CONST=re.compile(r"[A-Za-z0-9_\-]{1,40}")
VAR=re.compile(r"\?[A-Za-z][A-Za-z0-9_]{0,20}")
def atom(a,variables=True):
    if not isinstance(a,list) or not 2<=len(a)<=5 or not isinstance(a[0],str) or not CONST.fullmatch(a[0]):raise ValueError("Atom must be [predicate,arg,...]")
    for v in a[1:]:
        if not isinstance(v,str) or not (CONST.fullmatch(v) or variables and VAR.fullmatch(v)):raise ValueError("Invalid atom token")
    return tuple(a)
def var(x):return x.startswith("?")
def unify(pattern,ground,env):
    if len(pattern)!=len(ground) or pattern[0]!=ground[0]:return None
    out=dict(env)
    for x,y in zip(pattern[1:],ground[1:]):
        if var(x):
            if x in out and out[x]!=y:return None
            out[x]=y
        elif x!=y:return None
    return out
def instantiate(p,env):
    return (p[0],*(env[x] if var(x) else x for x in p[1:]))
def reason(spec):
    facts=spec.get("facts");rules=spec.get("rules");query=atom(spec.get("query"))
    if not isinstance(facts,list) or len(facts)>128 or not isinstance(rules,list) or len(rules)>24:raise ValueError("Horn budget")
    database={};compiled=[]
    for i,f in enumerate(facts):
        a=atom(f,False);database.setdefault(a,{"type":"USER_PROVIDED_UNVERIFIED","index":i})
    for i,r in enumerate(rules):
        if not isinstance(r,dict) or set(r)!={"head","body"} or not isinstance(r["body"],list) or not 1<=len(r["body"])<=4:raise ValueError("Rule schema")
        h=atom(r["head"]);body=[atom(b) for b in r["body"]]
        if {v for v in h[1:] if var(v)}-{v for b in body for v in b[1:] if var(v)}:raise ValueError("Unsafe rule")
        compiled.append((i,h,body))
    if len({x for a in database for x in a[1:]})>32:raise ValueError("Finite domain bound")
    attempts=0;fixed=False;rounds=0
    for rounds in range(1,9):
        old=dict(database)
        for i,h,body in compiled:
            candidates=[({},[])]
            for clause in body:
                new=[]
                for env,proof in candidates:
                    for known in old:
                        attempts+=1
                        if attempts>150000:raise ValueError("Join budget")
                        match=unify(clause,known,env)
                        if match is not None:new.append((match,proof+[known]))
                        if len(new)>4096:raise ValueError("Intermediate budget")
                candidates=new
            for env,proof in candidates:
                derived=instantiate(h,env)
                if derived not in database:
                    database[derived]={"type":"DERIVED_CONCLUSION","rule":i,"premises":proof}
                    if len(database)>512:raise ValueError("Closure budget")
        if len(old)==len(database):fixed=True;break
    matches=[]
    for a in database:
        e=unify(query,a,{})
        if e is not None:matches.append((a,e))
    proof_budget=160
    def proof_tree(a,seen,depth):
        nonlocal proof_budget
        proof_budget-=1
        if proof_budget<0 or depth>12 or a in seen:return {"atom":a,"status":"TRUNCATED"}
        proof=database[a]
        if proof["type"]!="DERIVED_CONCLUSION":return {"atom":a,"status":proof["type"],"input_index":proof["index"]}
        return {"atom":a,"rule":proof["rule"],"premises":[proof_tree(p,seen|{a},depth+1) for p in proof["premises"]]}
    return {"matches":[{"atom":a,"binding":e,"proof":proof_tree(a,set(),0)} for a,e in matches[:16]],
            "fixed_point":fixed,"rounds":rounds,"facts_in_closure":len(database),"joins":attempts,
            "status":"DERIVED_IN_FINITE_MODEL" if matches else "NOT_ENTAILED_IN_FINITE_CLOSURE" if fixed else "UNKNOWN_BUDGET",
            "execution":"HOST_HORN_FORWARD_CHAINING_AND_BACKWARD_PROOF_TRACE","fact_truth":"USER_PREMISES_UNVERIFIED"}
