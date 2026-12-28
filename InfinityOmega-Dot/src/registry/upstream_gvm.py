
"""GVM ST06–ST08 bounded offline knowledge and production pilot.

No external resources, financial operations, LLM inference or network services.
Entropy is a numerical Shannon statistic; logic and probability masses are exact.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import csv, hashlib, io, json, math, resource, subprocess, time
from pathlib import Path
G_SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MAX_WORLDS=64
MAX_QUERIES=8
MAX_TEXT=8192

def entropy_mass(masses):
    masses=[F(p) for p in masses]
    if any(p<0 for p in masses) or sum(masses)!=1: raise ValueError("normalized masses required")
    return -sum(float(p)*math.log2(float(p)) for p in masses if p)

def distribution(rows, indices, field):
    """Input: (world dict, strictly positive rational weight). Exact normalization."""
    masses=Counter()
    total=sum((rows[i][1] for i in indices),F(0))
    if not total: raise ValueError("empty support")
    for i in indices: masses[rows[i][0][field]]+=rows[i][1]/total
    return dict(masses)

def rows_checked(rows,fields):
    if not 1<=len(rows)<=MAX_WORLDS:raise ValueError("world bound")
    out=[]
    for w,p in rows:
        p=F(p)
        if p<=0 or any(k not in w for k in fields):
            raise ValueError("positive support and required fields")
        if any(type(w[k]) not in (str,int,bool) for k in fields):raise ValueError("scalar fields")
        out.append((dict(w),p))
    if any(len({type(w[k]) for w,p in out})!=1 for k in fields):raise ValueError("mixed field types")
    if sum(p for _,p in out)!=1:raise ValueError("normalized prior")
    return out

def partition(rows, ids, fields):
    groups={}
    for i in ids:
        key=tuple(rows[i][0][f] for f in fields)
        groups.setdefault(key,[]).append(i)
    return groups

def h_cond(rows,target,given=()):
    rows=rows_checked(rows,[target,*given]);ids=tuple(range(len(rows)))
    groups=partition(rows,ids,given)
    return sum(float(sum(rows[i][1] for i in group))*entropy_mass(distribution(rows,group,target).values()) for group in groups.values())

def conditional_mutual_information(rows,target,query,given=()):
    """I(T;Q|Z) = H(T|Z)-H(T|Z,Q). No causal interpretation."""
    return h_cond(rows,target,given)-h_cond(rows,target,(*given,query))

def posterior(rows,target,observed):
    rows=rows_checked(rows,[target,*observed])
    ids=tuple(i for i,(w,p) in enumerate(rows) if all(w[k]==v for k,v in observed.items()))
    if not ids:return {"status":"CONTRADICTED","worlds":[],"reason":"zero prior support under evidence"}
    dist=distribution(rows,ids,target)
    return {"status":"DEDUCED_CONDITIONALLY" if len(dist)==1 else "UNKNOWN",
            "worlds":list(ids),"distribution":{str(k):str(v) for k,v in dist.items()},
            "value":next(iter(dist)) if len(dist)==1 else None,
            "entropy_bits":entropy_mass(dist.values())}

def minimum_sufficient_sets(rows,target,queries,cost):
    """Enumerate static subsets; return all min-cost exact-identification sets."""
    if len(queries)>MAX_QUERIES or len(set(queries))!=len(queries):raise ValueError("query bound")
    rows=rows_checked(rows,[target,*queries])
    if any(type(cost[q]) is not int or cost[q]<0 for q in queries):raise ValueError("integer nonnegative costs")
    best=None;sets=[]
    for mask in range(1<<len(queries)):
        q=tuple(x for j,x in enumerate(queries) if mask>>j&1)
        ps=partition(rows,range(len(rows)),q)
        if any(len({rows[i][0][target] for i in g})!=1 for g in ps.values()):continue
        val=sum(cost[x] for x in q)
        if best is None or val<best:best=val;sets=[q]
        elif val==best:sets.append(q)
    return {"status":"UNKNOWN" if best is None else "DEDUCED_CONDITIONALLY","cost":best,"sets":sets}

def adaptive_tree(rows,target,queries,cost):
    """Exact finite-support decision tree minimizing worst-case summed query cost.
    All possible branches must identify target. No query beyond supplied options.
    """
    if len(queries)>MAX_QUERIES or len(set(queries))!=len(queries):raise ValueError("query bound")
    rows=rows_checked(rows,[target,*queries])
    if any(type(cost[q]) is not int or cost[q]<0 for q in queries):raise ValueError("integer nonnegative costs")
    @lru_cache(None)
    def solve(ids,available):
        d=distribution(rows,ids,target)
        if len(d)==1:return 0,{"value":next(iter(d)),"worlds":list(ids)}
        best=None
        for q in available:
            branches=partition(rows,ids,[q])
            if len(branches)==1:continue
            sub=[]
            av=tuple(v for v in available if v!=q)
            for key,g in sorted(branches.items(),key=lambda x:repr(x[0])):
                r=solve(tuple(g),av)
                if r is None:break
                sub.append((key[0],*r))
            if len(sub)!=len(branches):continue
            v=cost[q]+max(x[1] for x in sub)
            tree={"query":q,"branches":[{"answer":k,"next":t} for k,_,t in sub]}
            if best is None or v<best[0]:best=(v,tree)
        return best
    best=solve(tuple(range(len(rows))),tuple(queries))
    if best is None:return {"status":"UNKNOWN","cost":None,"tree":None,"reason":"given queries cannot possibly identify all supported worlds"}
    return {"status":"DEDUCED_CONDITIONALLY","cost":best[0],"tree":best[1],"evaluated_states":solve.cache_info().currsize}

def horn(facts,rules,goal):
    """Restricted positive propositional Horn closure, no closed-world negation."""
    if len(facts)>128 or len(rules)>128:raise ValueError("bound")
    proofs={}
    for f,s in facts:
        if f not in proofs:proofs[f]={"kind":"ASSUMED_PREMISE","source":s}
    change=True
    while change:
        change=False
        for rule_id,antecedents,head,source in rules:
            if head not in proofs and all(x in proofs for x in antecedents):
                proofs[head]={"kind":"DEDUCED_CONDITIONALLY","rule":rule_id,"premises":list(antecedents),"source":source}
                change=True
    return {"status":"DEDUCED_CONDITIONALLY" if goal in proofs else "UNKNOWN","goal":goal,"proofs":proofs}

def finite_entailment(variables,clauses,goal):
    """CNF clause as [(atom,bool)] literals, goal a literal. Independent truth table."""
    if len(variables)>10 or len(variables)!=len(set(variables)):raise ValueError("atom bound")
    if len(clauses)>128:raise ValueError("clause bound")
    if any(a not in variables or type(s) is not bool for cl in [*clauses,[goal]] for a,s in cl):raise ValueError("unknown literal")
    models=0;counter=None
    for values in product((False,True),repeat=len(variables)):
        w=dict(zip(variables,values))
        if all(any(w[a]==s for a,s in cl) for cl in clauses):
            models+=1
            if w[goal[0]]!=goal[1] and counter is None:counter=w
    # Inconsistency is reported separately, not as ordinary entitlement proof.
    return {"status":"CONTRADICTED" if not models else ("DEDUCED_CONDITIONALLY" if counter is None else "UNKNOWN"),
            "satisfying_worlds":models,"countermodel":counter,"checked_assignments":1<<len(variables)}

FIELDS=("id","title","body")
def canonical(rows):
    if type(rows) is not list or len(rows)>1000:raise ValueError("list bound")
    seen=set()
    for w in rows:
        if type(w) is not dict or set(w)!=set(FIELDS) or any(type(x) is not str for x in w.values()):raise ValueError("schema")
        if not w["id"] or w["id"] in seen:raise ValueError("unique id")
        if any(x.lstrip().startswith(("=","+","-","@")) for x in w.values()):raise ValueError("potential spreadsheet formula")
        if any(any(ord(c)<32 and c not in "\n\r\t" for c in x) for x in w.values()):raise ValueError("control character")
        seen.add(w["id"])
    out=json.dumps(rows,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode("utf-8")
    if len(out)>MAX_TEXT:raise ValueError("byte bound")
    return out
def to_csv(rows):
    canonical(rows);s=io.StringIO(newline="")
    wr=csv.DictWriter(s,fieldnames=FIELDS,quoting=csv.QUOTE_ALL,lineterminator="\r\n")
    wr.writeheader();wr.writerows(rows);return s.getvalue().encode()
def from_csv(data):
    if len(data)>MAX_TEXT*8:raise ValueError("byte bound")
    r=csv.DictReader(io.StringIO(data.decode(),newline=""),strict=True)
    if r.fieldnames!=list(FIELDS):raise ValueError("header")
    rows=list(r);canonical(rows);return rows
def sha(b):return hashlib.sha256(b).hexdigest()
def gcheck(path):
    p=Path(path).resolve();raw=p.read_bytes()
    if len(raw)!=1317 or sha(raw)!=G_SHA:raise ValueError("core integrity failed")
    from .core import invoke
    def call(*args):return invoke(raw,*args)
    if call("quine")!=raw or call("omega").strip()!=b"True" or call("decode",call("self").decode().strip())!=raw:raise ValueError("G inconsistency")
    return call
def produce(path,rows):
    """Actual G.decode on input canonical UTF-8 data; Python provides adapter and CSV."""
    call=gcheck(path);start=time.perf_counter();cpu0=time.process_time();cu0=resource.getrusage(resource.RUSAGE_CHILDREN)
    raw=canonical(rows);output=to_csv(rows);back=canonical(from_csv(output))
    envelope=hex(int.from_bytes(b"\1"+back,"big"));decoded=call("decode",envelope)
    if decoded!=back or back!=raw:raise ValueError("not reversible")
    cu1=resource.getrusage(resource.RUSAGE_CHILDREN)
    evidence={"level":"COMPUTATIONALLY_TESTED","records":len(rows),"input_bytes":len(raw),"output_bytes":len(output),
              "input_sha256":sha(raw),"output_sha256":sha(output),"recovered_sha256":sha(decoded),"core_sha256":G_SHA,
              "parent_cpu_seconds":time.process_time()-cpu0,"child_cpu_seconds":cu1.ru_utime+cu1.ru_stime-cu0.ru_utime-cu0.ru_stime,
              "wall_seconds":time.perf_counter()-start,"new_cash_spend_observed":0,
              "resource_cost":"UNKNOWN including power, labor and maintenance","market_demand":"NOT_TESTED",
              "revenue":"NOT_OBSERVED","settlement":"NONE","economic_net":"UNKNOWN",
              "quality":"exact bytes of canonical supported text fields, not OCR or general file preservation"}
    return output,envelope,evidence
def recover(path,envelope,expected_sha):
    if type(envelope) is not str or len(envelope)>2*MAX_TEXT+4 or not envelope.startswith("0x"):raise ValueError("envelope")
    if any(c not in "0123456789abcdef" for c in envelope[2:]):raise ValueError("hex")
    if not envelope[2:]:raise ValueError("empty")
    decoded=gcheck(path)("decode",envelope)
    if sha(decoded)!=expected_sha:raise ValueError("digest")
    return json.loads(decoded)

def run_tests(gpath=None):
    import unittest,itertools
    class T(unittest.TestCase):
        def worlds(self):
            return [({"a":a,"b":b,"c":c,"y":b if a else c},F(1,8)) for a,b,c in product((0,1),repeat=3)]
        def test_entropy_posterior(self):
            w=self.worlds();self.assertEqual(h_cond(w,"y"),1)
            self.assertEqual(posterior(w,"y",{"a":1,"b":0})["value"],0)
            self.assertEqual(posterior(w,"y",{"a":1})["status"],"UNKNOWN")
            self.assertEqual(posterior(w,"y",{"a":2})["status"],"CONTRADICTED")
            self.assertAlmostEqual(conditional_mutual_information(w,"y","b",("a",)),0.5)
        def test_static_vs_adaptive(self):
            w=self.worlds();q=("a","b","c");cost={v:1 for v in q}
            self.assertEqual(minimum_sufficient_sets(w,"y",q,cost)["cost"],3)
            r=adaptive_tree(w,"y",q,cost);self.assertEqual(r["cost"],2)
            for world,_ in w:
                node=r["tree"];n=0
                while "query" in node:
                    n+=1;node=next(x["next"] for x in node["branches"] if x["answer"]==world[node["query"]])
                self.assertEqual(node["value"],world["y"]);self.assertLessEqual(n,2)
            self.assertEqual(adaptive_tree(w,"y",("b","c"),cost)["status"],"UNKNOWN")
        def test_weighted_entropy(self):
            w=[({"a":0,"y":0},F(1,4)),({"a":1,"y":1},F(3,4))]
            self.assertAlmostEqual(h_cond(w,"y"),0.8112781244591328)
            self.assertEqual(h_cond(w,"y",("a",)),0)
            with self.assertRaises(ValueError):posterior([(w[0][0],F(1,2))],"y",{})
        def test_logic_differential(self):
            vs=("a","b","c");rs=[("r1",("a",),"b","fixture"),("r2",("a","b"),"c","fixture")]
            implication=[[("a",False),("b",True)],[("a",False),("b",False),("c",True)]]
            n=0
            for k in range(8):
                fs=[(a,"assumed") for i,a in enumerate(vs) if k>>i&1]
                cl=implication+[[(a,True)] for a,_ in fs]
                for goal in vs:
                    h=horn(fs,rs,goal);t=finite_entailment(vs,cl,(goal,True))
                    self.assertEqual(h["status"],t["status"]);n+=1
            self.assertEqual(n,24)
            self.assertEqual(finite_entailment(vs,[[("a",False)],[("a",True)]],("b",True))["status"],"CONTRADICTED")
        def test_reversible_csv_unicode(self):
            for b in ["", "漢字🙂", 'a,b\n"quoted"', "line\r\nwith tab\t"]:
                x=[{"id":"1","title":"sample","body":b}]
                self.assertEqual(canonical(from_csv(to_csv(x))),canonical(x))
            for b in ["=1+1"," +A1","-10","@foo"]:
                with self.assertRaises(ValueError):to_csv([{"id":"x","title":"doc","body":b}])
        def test_actual_core(self):
            if gpath is None:self.skipTest("core not available")
            x=[{"id":"1","title":"哲學","body":"一行\n二行, abc"},{"id":"2","title":"Test","body":"🙂"}]
            out,envelope,r=produce(gpath,x)
            self.assertEqual(recover(gpath,envelope,r["input_sha256"]),x)
            self.assertEqual(r["input_sha256"],r["recovered_sha256"])
            self.assertEqual(r["revenue"],"NOT_OBSERVED")
            self.assertEqual(from_csv(out),x)
            with self.assertRaises(ValueError):recover(gpath,envelope,"0"*64)
            print(json.dumps(r,ensure_ascii=False))
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(T))
    if not result.wasSuccessful():raise SystemExit(1)
if __name__=="__main__":
    import sys
    run_tests(sys.argv[1] if len(sys.argv)>1 else None)

