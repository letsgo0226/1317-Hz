"""Finite independent generated fixtures. Counts reflect scenarios, not general accuracy."""
import random,itertools,json,time,tracemalloc,resource,operator
from fractions import Fraction
import assistant,dialogue
import semantic_router as sr
import native_subset as ns
from network_diagnostics import Diagnostics
DIG="零一二三四五六七八九"
F=Fraction
def zh(n):
    if n<10:return DIG[n]
    return (DIG[n//10] if n>=20 else "")+"十"+(DIG[n%10] if n%10 else "")
def fraction_text(a,b):return zh(b)+"分之"+zh(a)
def random_unique(rng,n,low,high,used):
    while True:
        t=tuple(rng.randrange(low,high) for _ in range(n))
        if t not in used:used.add(t);return t
def suite():
    rng=random.Random(4201317);counts={};failures=[];timings={}
    def group(name,total,fn):
        t=time.perf_counter();passed=0
        for i in range(total):
            try:fn(i);passed+=1
            except Exception as exc:
                if len(failures)<50:failures.append({"category":name,"index":i,"error":type(exc).__name__+": "+str(exc)[:300]})
        counts[name]={"passed":passed,"total":total};timings[name]=round(time.perf_counter()-t,3)
    used=set();ops=[("+",operator.add,"加","plus"),("-",operator.sub,"減","minus"),("*",operator.mul,"乘以","times"),("/",operator.truediv,"除以","divided by")]
    def arithmetic(i):
        a,b,c,d=random_unique(rng,4,1,5000,used);op,f,_,_=ops[i%4]
        expression=f"({a}/{b}){op}({c}/{d})"
        expected=f(F(a,b),F(c,d));r=sr.MathSession(assistant.calculate).handle("/calc "+expression)
        assert F(r["exact"])==expected and not r["network_requests"],expression
    group("Arithmetic",1000,arithmetic)
    used=set()
    def nl(i,equiv=False):
        a,b,c,d=random_unique(rng,4,1,100,used);op,f,z,en=ops[i%4]
        if i%3==0:q="請計算"+fraction_text(a,b)+z+fraction_text(c,d)+"。"
        elif i%3==1:q="请计算"+fraction_text(a,b)+z.replace("減","减").replace("兩","两")+fraction_text(c,d)+"。"
        else:q=f"calculate {a} over {b} {en} {c} over {d}"
        r=sr.MathSession(assistant.calculate).handle(q)
        expected=f(F(a,b),F(c,d));assert F(r["exact"])==expected,q
        if equiv:
            compare=sr.MathSession(assistant.calculate).handle(f"/calc ({a}/{b}){op}({c}/{d})")
            assert r["exact"]==compare["exact"],q
    group("NaturalLanguageArithmetic",500,nl)
    group("SemanticEquivalence",500,lambda i:nl(i,True))
    worlds=list(itertools.product((False,True),repeat=3));universe=set(range(8))
    truth={v:{j for j,x in enumerate(worlds) if x[n]} for n,v in enumerate("pqr")}
    def formula(depth):
        if depth==0:
            v=rng.choice("pqr");return v,truth[v]
        op=rng.choice(["not","and","or"]);a,x=formula(depth-1)
        if op=="not":return "not ("+a+")",universe-x
        b,y=formula(depth-1);return "("+a+" "+op+" "+b+")",x&y if op=="and" else x|y
    used=set()
    def logic(i):
        while True:
            p,px=formula(rng.randrange(1,3));q,qx=formula(rng.randrange(0,3));c,cx=formula(rng.randrange(0,3));key=(p,q,c)
            if key not in used:used.add(key);break
        tested=dialogue.evaluate_argument([p,q],c);expected=px&qx
        assert tested["valid"]==(not (expected-cx)) and tested["premises_satisfiable"]==bool(expected)
        for m in tested["countermodels"]:
            assert all(j in expected-cx for j,w in enumerate(worlds) if all(w["pqr".index(k)]==v for k,v in m.items()))
    group("FormalLogic",500,logic)
    used=set()
    def multiturn(i):
        a,b,c,d,k=random_unique(rng,5,1,40,used);m=sr.MathSession(assistant.calculate)
        r1=m.handle("請計算"+fraction_text(a,b)+"加"+fraction_text(c,d))
        r2=m.handle("再乘以"+zh(k),True);r3=m.handle("為什麼",True);r4=m.handle("換算成小數",True);r5=m.handle("原來第一個問題的答案是多少",True);r6=m.handle("這個計算是否需要上網",True)
        x=F(a,b)+F(c,d);y=x*k
        assert F(r1["exact"])==x and F(r2["exact"])==y and r3["previous"]["exact"]==str(y) and F(r5["exact"])==x and r6["local_only"] is True
        if r4["exact_decimal"]:assert F(r4["decimal"])==y
        assert all(r["network_requests"]==0 for r in [r1,r2,r3,r4,r5,r6])
    group("MultiTurnDialogue",200,multiturn)
    used=set()
    def context(i):
        ids=random_unique(rng,3,10000,99999,used);names=["Teacher"+str(x) for x in ids]
        ents={str(j):{"zh":n,"en":n,"aliases":[],"type":"person"} for j,n in enumerate(names)}
        facts=[{"id":str(j),"s":str(j),"p":"teacher","o":str(j+1),"sources":["s"]} for j in range(2)]
        d=dialogue.Dialogue(dialogue.Graph({"entities":ents,"facts":facts,"sources":{"s":{"title":"Synthetic","url":"https://example.org/"}}}))
        r=d.process("Who is the teacher of "+names[0]+"?")
        r2=d.process("His teacher?")
        assert r2["IR"]["entities"]==["0"] and r2["plan"]["facts"][0]["o"]=="1"
        assert [e for e,p in d.graph.lineage("0")]==["1","2"]
    group("ContextResolution",200,context)
    templates=[
      ("請計算{}加三","ARITHMETIC"),("/run return {}","EXPLICIT"),
      ("請翻譯第{}句","TRANSLATION_CLARIFY"),("請寫程式任務{}","PROGRAMMING_CLARIFY"),
      ("請求真值表 p{}","FORMAL_LOGIC"),("請記住第{}項","LOCAL_MEMORY"),
      ("分析文件{}","DOCUMENT_CLARIFY"),("接案報酬{}","ECONOMIC_CLARIFY"),
      ("請撰寫第{}篇","WRITING_CLARIFY"),("搜尋哲學書{}","RETRIEVAL")]
    def selection(i):
        t,expected=templates[i%len(templates)]
        assert sr.select(t.format(i+1))==expected
    group("ToolSelection",500,selection)
    # Finite seed philosophy tests vary entity, language, grammar and test case reference.
    people=[("柏拉圖","Plato","socrates"),("亞里斯多德","Aristotle","plato")]
    def philo(i):
        g=dialogue.Dialogue();zhname,enname,target=people[i%2]
        if i%4<2:q=f"請問，{zhname}的老師是誰（問題{i}）？"
        else:q=f"Who was {enname}'s teacher in question {i}?"
        r=g.process(q);assert r["plan"]["facts"][0]["o"]==target and r["plan"]["sources"]
        if i%5==0:
            # Same entities compared from verified graph; no challenge to human authorship.
            r=g.process("比較柏拉圖與蘇格拉底")
            assert r["IR"]["intent"]=="compare" and r["plan"]["derived"]
    group("Philosophy",100,philo)
    def network(i):
        calls=[]
        class Web:
            def fetch(self,url):
                calls.append("ddg")
                if i%4==0:raise ValueError("HTTP status 429")
                if i%4==1:raise OSError("simulated failure")
                return url,"text/html","synthetic response"
            class SearchLinks:
                def __init__(self):self.rows=[]
                def feed(self,body):
                    if i%4==2:self.rows=[{"source":f"https://example.org/{i}","title":"result","text":"Search result link; not independently read"}]
        def wiki(*a):calls.append("wiki");return [{"source":f"https://example.org/wiki/{i}","title":"synthetic fallback","text":"sample"}]
        d=Diagnostics(Web(),wiki)
        if i%4==0:
            try:d.search("subject "+str(i),"en");raise AssertionError("429 accepted")
            except ValueError:assert calls==["ddg"]
        else:
            r=d.search("subject "+str(i),"en")
            assert ("DuckDuckGo" in r["provider"])==(i%4==2)
            assert ("wiki" in calls)==(i%4!=2)
    group("NetworkRouting",100,network)
    def privacy(i):
        # Consent gating only; independent truth table; no actual external requests.
        opts=[True,False,None,"yes",1]
        online=opts[i%5];ready=opts[(i//5)%5];consent=opts[(i//25)%4]
        expected=all(type(x) is bool and x for x in (online,ready,consent))
        assert sr.external_gate(online,ready,consent)==expected
        local=sr.MathSession(assistant.calculate).handle(f"/calc {i+1}/3")
        assert local["network_requests"]==0
    group("PrivacyProtection",100,privacy)
    native_calls=0
    for i in range(20):
        length=1+i*17;s="1"*length if i%2==0 else "10"*(length//2)+"1"
        got=ns.increment(s,assistant.invoke);native_calls+=1
        assert int(got["bits"],2)==int(s,2)+1
    return counts,failures,timings,native_calls
def main():
    assistant.verify_base();tracemalloc.start();start=time.perf_counter()
    counts,failures,timing,native_calls=suite();peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    allpass=sum(v["passed"] for v in counts.values());total=sum(v["total"] for v in counts.values())
    result={"counts":counts,"passed":allpass,"total":total,"failures_first50":failures,"timings_seconds":timing,"total_seconds":round(time.perf_counter()-start,3),"peak_python_traced_bytes":peak,"peak_RSS_KiB_Linux_excluding_children":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"native_binary_increment_cases":{"passed":native_calls,"total":20},"accuracy_scope":"finite generated assertions only","coverage":"bounded grammar, small curated philosophy graph, synthetic provider/consent paths, not open-domain","native_execution_ratio":"not defined for heterogeneous cases; 20 actual native increment calls separately; arithmetic and routing host","unsupported_claim_rate":"UNVERIFIED over open-domain; no automated factual truth measurement","natural_language_quality":"requires independent human review"}
    print(json.dumps(result,indent=2));open("semantic-evaluation.json","w").write(json.dumps(result,indent=2)+"\n")
    if allpass!=total:raise SystemExit(1)
if __name__=="__main__":main()
