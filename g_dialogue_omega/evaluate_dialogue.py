"""Independent finite fixtures: randomized grammar trees vs bitset semantics, synthetic KG,
arithmetic and native parser; no LLM or network needed. Fixed seed for reproducibility."""
import itertools,json,random,time,tracemalloc,resource
from fractions import Fraction
from dialogue import Dialogue,Graph,evaluate_argument
from deterministic_tools import chinese_calculation
from native_subset import run_tokens
import assistant
def run():
    rng=random.Random(41031);counts={"logic":0,"context_graph":0,"math":0,"native_parser":0}
    # Independent truth-set oracle (not production AST evaluator).
    worlds=list(itertools.product((False,True),repeat=3));universe=set(range(8))
    truth={v:{i for i,x in enumerate(worlds) if x[n]} for n,v in enumerate("pqr")}
    def formula(depth):
        if depth==0:
            v=rng.choice("pqr");return v,truth[v]
        op=rng.choice(["not","and","or"])
        a,x=formula(depth-1)
        if op=="not":return "not ("+a+")",universe-x
        b,y=formula(depth-1)
        return "("+a+" "+op+" "+b+")",x&y if op=="and" else x|y
    for _ in range(60):
        p,px=formula(rng.randrange(0,3));q,qx=formula(rng.randrange(0,3));c,cx=formula(rng.randrange(0,3))
        tested=evaluate_argument([p,q],c);expected=px&qx
        assert tested["valid"]==(not (expected-cx))
        assert tested["premises_satisfiable"]==bool(expected)
        # Independently extend omitted variables; compare countermodel projection.
        assert all(i in expected-cx for i,w in enumerate(worlds) if any(all(w["pqr".index(var)]==v for var,v in m.items()) for m in tested["countermodels"]))
        counts["logic"]+=1
    # Generate unseen entity names and relation chains; expected results from separate edge map.
    for n in range(30):
        names=["Subject"+str(rng.randrange(100000,999999)) for _ in range(4)]
        if len(set(names))!=4:raise AssertionError("fixture collision")
        ents={str(i):{"zh":name,"en":name,"aliases":[],"type":"person"} for i,name in enumerate(names)}
        facts=[{"id":str(i),"s":str(i),"p":"teacher","o":str(i+1),"sources":["s"]} for i in range(3)]
        d=Dialogue(Graph({"entities":ents,"facts":facts,"sources":{"s":{"title":"Synthetic reference","url":"https://example.org/"}}}))
        d.process("Introduce "+names[0])
        # Directly establish a topic using a permitted explicit question.
        d.process("Who is the teacher of "+names[0]+"?")
        r=d.process("他的老師是誰？")
        assert r["plan"]["facts"][0]["o"]=="1" and r["IR"]["entities"]==["0"]
        assert "example.org" in r["response"] and names[1] in r["response"]
        proof=d.graph.lineage("0")
        assert [p[0] for p in proof]==["1","2","3"] and [len(p[1]) for p in proof]==[1,2,3]
        counts["context_graph"]+=1
    for _ in range(20):
        a,b,c,d=[rng.randrange(1,10) for _ in range(4)]
        s="零一二三四五六七八九"
        q="請計算"+s[b]+"分之"+s[a]+"加"+s[d]+"分之"+s[c]+"。"
        assert chinese_calculation(q)["exact"]==str(Fraction(a,b)+Fraction(c,d))
        counts["math"]+=1
    for n in range(16):
        length=rng.randrange(0,12);v=rng.randrange(0,2)
        tokens=[3]*length+[v+1]
        if n%4==0:tokens.append(1);expected=None
        else:expected=bool(v^(length%2))
        r=run_tokens(tokens,assistant.invoke)
        assert r["accepted"]==(expected is not None) and r["value"]==expected
        counts["native_parser"]+=1
    return counts
DIALOGUE=["What is philosophy?","請以柏拉圖為例。","他的老師是誰？","兩者的思想有何差異？","請為此構造一則新的思想實驗。","如果否定第一項前提，論證是否仍然成立？","請以繁體中文重新整理，並註明資料來源。"]
def conversation():
    d=Dialogue(native=assistant.native_bool);results=[];lat=[]
    for q in DIALOGUE:
        t=time.perf_counter();r=d.process(q);lat.append(round((time.perf_counter()-t)*1000,3));results.append(r)
    assert [r["IR"]["intent"] for r in results]==["definition","example","teacher","compare","thought","evaluate","rewrite"]
    assert results[2]["IR"]["entities"]==["plato"] and results[2]["plan"]["facts"][0]["o"]=="socrates"
    assert results[3]["IR"]["entities"]==["plato","socrates"]
    assert results[4]["plan"]["evaluation"]["valid"]
    assert results[5]["plan"]["evaluation"]["countermodels"]==[{"p":True,"q":False}]
    assert results[6]["plan"]["evaluation"]["valid"] is False
    assert all(r["verification"]["citation_ids_valid"] for r in results)
    return results,lat
def main():
    assistant.verify_base();tracemalloc.start()
    t=time.perf_counter();counts=run();generated_sec=time.perf_counter()-t
    results,lat=conversation()
    peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    metrics={"cases":counts,"total_independent_generated_cases":sum(counts.values()),"generated_case_correctness":"126/126 finite specified cases","seven_turn_intent_and_required_checkpoints":"PASS",
             "relevance":"fixture assertions only; no independent human/open-domain evaluation",
             "coherence":"sequence and reference assertions only; human linguistic grading UNVERIFIED",
             "context_retention":"7 specified turns and 30 generated graph cases PASS",
             "citation_accuracy":"source identifier resolution and fixture URLs PASS; semantic citation review only seed source spot-check, general accuracy UNVERIFIED",
             "unsupported_claim_rate":"not measured over open domain; machine-check schema/provenance, not truth",
             "latency_ms_by_dialogue_turn":lat,"generated_suite_seconds":round(generated_sec,3),"peak_traced_python_bytes":peak,
             "process_peak_rss_kib_linux":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"memory_excludes_subprocesses":True,
             "native_execution_calls_dialogue":sum(r["plan"].get("evaluation",{}).get("native_calls",0) for r in results[:6]),
             "scope":"bounded independent generated fixtures; not general ChatGPT equivalence"}
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
    Path=None
    with open("dialogue-evidence.json","w",encoding="utf-8") as f:json.dump({"metrics":metrics,"transcript":[dict(question=q,**r) for q,r in zip(DIALOGUE,results)]},f,ensure_ascii=False,indent=2)
if __name__=="__main__":main()
