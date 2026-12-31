"""G–DIALOGUE 4.1 bounded symbolic dialogue. No model, no eval, no network in reasoner."""
import ast,itertools,json,re
from pathlib import Path
from dataclasses import dataclass,field
ROOT=Path(__file__).resolve().parent
MAX_FORM=160
def parse_formula(s):
    if not isinstance(s,str) or len(s)>MAX_FORM:raise ValueError("Formula limit")
    t=ast.parse(s,mode="eval").body
    if len(list(ast.walk(t)))>40:raise ValueError("Formula complexity limit")
    def check(n):
        if isinstance(n,ast.Name) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,15}",n.id):return
        if isinstance(n,ast.Constant) and type(n.value) is bool:return
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):check(n.operand);return
        if isinstance(n,ast.BoolOp) and isinstance(n.op,(ast.And,ast.Or)):
            for x in n.values:check(x)
            return
        raise ValueError("Only boolean variables, True/False, and/or/not")
    check(t);return t
def value(n,env,native=None):
    if isinstance(n,ast.Name):return env[n.id]
    if isinstance(n,ast.Constant):return n.value
    if isinstance(n,ast.UnaryOp):
        a=value(n.operand,env,native);return native("not",a) if native else not a
    a=value(n.values[0],env,native);op="and" if isinstance(n.op,ast.And) else "or"
    for x in n.values[1:]:
        b=value(x,env,native)
        a=native(op,a,b) if native else ((a and b) if op=="and" else (a or b))
    return a
def evaluate_argument(premises,conclusion,native=None):
    if not isinstance(premises,list) or len(premises)>5:raise ValueError("Max five premises")
    ts=[parse_formula(x) for x in [*premises,conclusion]]
    variables=sorted({n.id for t in ts for n in ast.walk(t) if isinstance(n,ast.Name)})
    if len(variables)>4:raise ValueError("Max four variables")
    # Native option bounded separately; exact enumeration without executing input code.
    if native and (len(variables)>3 or sum(len(list(ast.walk(t))) for t in ts)>45):raise ValueError("Native differential budget")
    counter=[];models=0;calls=0
    def gate(*args):
        nonlocal calls
        calls+=1
        if calls>240:raise ValueError("Native budget")
        return native(*args)
    for bits in itertools.product((False,True),repeat=len(variables)):
        env=dict(zip(variables,bits));row=[value(t,env) for t in ts]
        if native and row!=[value(t,env,gate) for t in ts]:raise ValueError("Native disagreement")
        if all(row[:-1]):
            models+=1
            if not row[-1]:counter.append(env)
    return {"valid":not counter,"premises_satisfiable":models>0,"models":models,"assignments":2**len(variables),"countermodels":counter,"native_calls":calls,"execution":"HOST_TRUTH_TABLE"+("+NATIVE_G_GATE_DIFFERENTIAL" if native else "")}
class Graph:
    def __init__(self,data):
        self.entities=data["entities"];self.facts=data["facts"];self.sources=data["sources"]
        if len(self.entities)>2000 or len(self.facts)>5000:raise ValueError("Graph budget")
        for f in self.facts:
            if f["s"] not in self.entities or isinstance(f["o"],str) and f["o"] not in self.entities or not f["sources"] or any(k not in self.sources for k in f["sources"]):raise ValueError("Bad reference")
        if len({f["id"] for f in self.facts})!=len(self.facts):raise ValueError("Duplicate fact")
    def label(self,entity,lang):return self.entities[entity][lang] if isinstance(entity,str) else entity[lang]
    def match(self,text):
        hits=[]
        for entity,r in self.entities.items():
            for alias in [r["zh"],r["en"],*r.get("aliases",[])]:
                pattern=re.escape(alias) if re.search(r"[\u3400-\u9fff]",alias) else r"(?<!\w)"+re.escape(alias)+r"(?!\w)"
                for m in re.finditer(pattern,text,re.I):hits.append((m.start(),m.end(),entity))
        hits.sort(key=lambda v:(v[0],-(v[1]-v[0])))
        out=[];end=-1
        for a,b,e in hits:
            if a>=end:out.append(e);end=b
        return list(dict.fromkeys(out))
    def get(self,s,p):return [f for f in self.facts if f["s"]==s and f["p"]==p]
    def lineage(self,entity):
        # Teacher edges only; derived reachability is not a new direct teacher fact.
        out=[];queue=[(entity,[],{entity})]
        while queue:
            e,path,seen=queue.pop(0)
            if len(path)>=6:continue
            for f in self.get(e,"teacher"):
                target=f["o"]
                if not isinstance(target,str) or target in seen:continue
                proof=path+[f]
                if len(out)>=100:raise ValueError("Inference budget")
                out.append((target,proof));queue.append((target,proof,seen|{target}))
        return out
@dataclass
class State:
    focus:str=None
    topic:str=None
    pair:list=field(default_factory=list)
    argument:dict=None
    last_plan:dict=None
    last_sources:list=field(default_factory=list)
    history:list=field(default_factory=list)
    lang:str="zh"
def language(text,default="zh"):
    if re.search(r"[\u3400-\u9fff]",text):return "zh"
    if re.search("[A-Za-z]",text):return "en"
    return default
def semantic(text,g,state,forced=None):
    if len(text)>2000:raise ValueError("Dialogue input limit")
    low=text.casefold();hits=g.match(text);lang=language(text,state.lang)
    # A finite grammar recognises constructions, not test sentences.
    patterns=[
     ("rebuild",r"重新建立.*論證|重新建立.*论证|rebuild.*argument"),
     ("objection",r"反對意見|反对意见|objection"),
     ("rewrite",r"重新整理|整理.*(繁體中文|英文)|rewrite|restate|summarize"),
     ("evaluate",r"否定.*前提|論證.*(有效|成立)|檢查.*有效性|检查.*有效性|argument.*valid|negat.*premise"),
     ("counterexample",r"反例|counterexample"),
     ("thought",r"思想實驗|思想实验|thought experiment"),
     ("compare",r"差異|差异|不同意|比較|比较|difference|compare|disagree"),
     ("teacher",r"老師|老师|teacher|mentor|師承"),
     ("example",r"為例|为例|例子|example|如何回答|如何理解|how.*understand"),
     ("argument",r"學術論證|学术论证|形式邏輯論證|形式逻辑论证|轉換.*論證|转换.*论证|構造.*論證|construct.*argument"),
     ("definition",r"什麼|什么|何謂|何谓|what is|define"),
     ("reason",r"為什麼|为什么|why|推理|lineage"),
    ]
    intent=forced or next((name for name,pat in patterns if re.search(pat,low)), "describe" if hits and (low.strip() in [g.label(h,"en").casefold() for h in hits]+[g.label(h,"zh") for h in hits] or "介紹" in low or "introduce" in low) else "unknown")
    prior=list(state.pair)
    if intent=="compare" and len(hits)==1 and state.focus and hits[0]!=state.focus:hits=[state.focus,*hits]
    if intent=="compare" and len(hits)<2:
        if len(prior)!=2 and state.focus and re.search(r"他的老師|他的老师|teacher",low):
            teachers=g.get(state.focus,"teacher")
            if len(teachers)==1 and isinstance(teachers[0]["o"],str):prior=[state.focus,teachers[0]["o"]]
        if re.search(r"兩者|两者|兩個人|两个人|both|they|二者|他的老師|他的老师|teacher",low) and len(prior)==2:hits=prior
        else:return {"intent":"clarify","language":lang,"entities":hits,"ambiguity":"comparison requires two entities","concepts":hits}
    if not hits and intent in ("teacher","describe","definition","example","reason") and state.focus and re.search(r"他|其|they|his|her|it|this|這|这|此",low):hits=[state.focus]
    return {"intent":intent,"language":lang,"entities":hits,"concepts":[e for e in hits if g.entities[e]["type"]=="concept"],"context_before":{"focus":state.focus,"topic":state.topic,"pair":prior},"negate_first":bool(re.search(r"否定.*(第一|一).*前提|negat.*first.*premise",low))}
def make_abstract_argument(concept,compare):
    # Rule chosen from a general conceptual-inquiry schema, with variable meanings explicit.
    return {"premises":["not p or q","p"],"conclusion":"q",
            "variables":{"p":{"zh":"受試者的規則通過既定案例的檢驗","en":"the participant's rule passes the stipulated cases"},"q":{"zh":"受試者真正理解所問概念","en":"the participant understands the concept"}},
            "concept":concept,"contrast":list(compare),"status":"HYPOTHETICAL_ARGUMENT"}
def fact_text(g,f,lang):
    subj=g.label(f["s"],lang);obj=g.label(f["o"],lang);p=f["p"]
    if lang=="zh":
        forms={"definition":f"{subj}可理解為{obj}。","teacher":f"{subj}的老師是{obj}。","field":f"{subj}從事{obj}。","method":f"{subj}的研究方法可概括為{obj}。","concern":f"{subj}探討{obj}。","qualification":obj+"。"}
    else:forms={"definition":f"{subj.capitalize()} may be understood as {obj}.","teacher":f"{subj}'s teacher is {obj}.","field":f"{subj} works in {obj}.","method":f"{subj}'s approach involves {obj}.","concern":f"{subj} investigates {obj}.","qualification":obj+"."}
    return forms.get(p,subj+" — "+p+" — "+obj)
class Dialogue:
    def __init__(self,graph=None,native=None):
        self.graph=graph or Graph(json.loads((ROOT/"knowledge.json").read_text()))
        self.state=State();self.native=native
    def plan(self,ir):
        g=self.graph;s=self.state;i=ir["intent"];es=ir["entities"];plan={"intent":i,"facts":[],"derived":[],"hypothesis":None,"unknown":None,"entities":es}
        def add(fs):plan["facts"].extend(f for f in fs if f["id"] not in {x["id"] for x in plan["facts"]})
        if i=="clarify":plan["unknown"]=ir["ambiguity"]
        elif i=="rewrite":
            if s.history:
                for prior in s.history:
                    add(prior["facts"])
                    plan["derived"].extend(prior["derived"])
                plan["hypothesis"]=s.argument
                for prior in reversed(s.history):
                    if "evaluation" in prior:
                        plan["evaluation"]=prior["evaluation"]
                        if "variation" in prior:plan["variation"]=prior["variation"]
                        break
            else:plan["unknown"]="no prior context"
        elif i in ("definition","describe","example","teacher","reason") and es:
            e=es[0];s.focus=e
            if i=="definition":
                s.topic=e;add(g.get(e,"definition") or g.get(e,"method")+g.get(e,"concern"))
            elif i=="teacher":
                ff=g.get(e,"teacher");add(ff)
                if ff and isinstance(ff[0]["o"],str):s.pair=[e,ff[0]["o"]]
            elif i=="reason":
                for target,proof in g.lineage(e):
                    add(proof);plan["derived"].append({"relation":"intellectual_lineage","target":target,"chain":[e]+[f["o"] for f in proof],"proof":[f["id"] for f in proof]})
            else:
                add(g.get(e,"field")+g.get(e,"method")+g.get(e,"concern")+g.get(e,"qualification"))
            if not plan["facts"]:plan["unknown"]="no matching fact"
        elif i=="compare" and len(es)==2:
            s.pair=list(es);s.focus=es[0]
            for e in es:add(g.get(e,"method")+g.get(e,"concern")+g.get(e,"qualification"))
            common=set(f["o"] for f in g.get(es[0],"concern") if isinstance(f["o"],str)) & set(f["o"] for f in g.get(es[1],"concern") if isinstance(f["o"],str))
            for c in sorted(common):
                fs=[f["id"] for f in plan["facts"] if f["p"]=="concern" and f["o"]==c]
                plan["derived"].append({"relation":"shared_concern","target":c,"proof":fs})
            for e in es:
                own={f["o"] for f in g.get(e,"concern") if isinstance(f["o"],str)}-common
                for c in sorted(own):
                    plan["derived"].append({"relation":"distinct_indexed_concern","entity":e,"target":c,"proof":[f["id"] for f in g.get(e,"concern") if f["o"]==c]})
            if not plan["facts"]:plan["unknown"]="no comparable evidence"
        elif i=="objection":
            if not s.argument:plan["unknown"]="no argument to object to"
            else:
                plan["hypothesis"]=s.argument
                if s.argument["premises"]:
                    plan["variation"]="negated_first_premise"
                    plan["evaluation"]=evaluate_argument(["not ("+s.argument["premises"][0]+")",*s.argument["premises"][1:]],s.argument["conclusion"],self.native)
                plan["objection"]="bounded countermodel to sufficiency premise; strongest among this model's tested changes only"
                s.last_plan=plan
        elif i=="rebuild":
            if not s.argument:plan["unknown"]="no earlier argument"
            else:
                old=s.argument
                s.argument=make_abstract_argument(old["concept"],old["contrast"])
                s.argument["variables"]["q"]={"zh":"受試者的規則在既定測試範圍內表現一致","en":"the participant's rule is consistent within the stipulated tests"}
                s.argument["status"]="REVISED_HYPOTHETICAL_ARGUMENT"
                plan["hypothesis"]=s.argument
                plan["evaluation"]=evaluate_argument(s.argument["premises"],s.argument["conclusion"],self.native)
                plan["revision"]="weaker conclusion, not full understanding"
        elif i=="argument" and s.argument:
            plan["hypothesis"]=s.argument
            plan["evaluation"]=evaluate_argument(s.argument["premises"],s.argument["conclusion"],self.native)
        elif i in ("thought","argument"):
            pair=es or s.pair
            shared=[]
            if len(pair)==2:
                for p in pair:add(g.get(p,"method")+g.get(p,"concern"))
                shared=sorted(set(f["o"] for f in g.get(pair[0],"concern") if isinstance(f["o"],str)) & set(f["o"] for f in g.get(pair[1],"concern") if isinstance(f["o"],str)))
            concept=shared[0] if shared else s.topic or (es[0] if es else None)
            if not concept:plan["unknown"]="please specify a concept"
            else:
                s.argument=make_abstract_argument(concept,pair);plan["hypothesis"]=s.argument
                plan["evaluation"]=evaluate_argument(s.argument["premises"],s.argument["conclusion"],self.native)
        elif i in ("evaluate","counterexample"):
            if not s.argument:plan["unknown"]="no argument to evaluate; provide /evaluate JSON"
            else:
                arg=s.argument;plan["hypothesis"]=arg
                premises=list(arg["premises"])
                # Explicit negation is different from simply dropping a premise.
                if ir["negate_first"] and premises:
                    premises=["not ("+premises[0]+")",*premises[1:]]
                    plan["variation"]="negated_first_premise"
                plan["evaluation"]=evaluate_argument(premises,arg["conclusion"],self.native)
        else:plan["unknown"]="no supported intent or entity"
        plan["sources"]=list(dict.fromkeys(k for f in plan["facts"] for k in f["sources"]))
        return plan
    def render(self,plan,lang):
        g=self.graph;zh=lang=="zh";ids=plan["sources"];parts=[]
        if plan["facts"]:
            parts.append("有來源的知識：" if zh else "Source-supported knowledge:")
            for f in plan["facts"][:18]:
                cite=" ".join("["+str(ids.index(k)+1)+"]" for k in f["sources"])
                parts.append(fact_text(g,f,lang)+" "+cite)
        for d in plan["derived"]:
            if d["relation"]=="shared_concern":parts.append(("由上述知識推得：共同關注" if zh else "Derived shared concern: ")+g.label(d["target"],lang)+("，不表示觀點完全相同。" if zh else "; this does not establish agreement."))
            elif d["relation"]=="distinct_indexed_concern":
                parts.append((g.label(d["entity"],lang)+"的本索引另收錄："+g.label(d["target"],lang)+"；不代表另一方未研究此題。") if zh else (g.label(d["entity"],lang)+" also has the indexed concern "+g.label(d["target"],lang)+"; omission is not evidence the other neglected it."))
            elif d["relation"]=="intellectual_lineage":
                parts.append(("師承鏈（非直接師生推斷）：" if zh else "Teacher-edge chain (not a new direct teacher claim): ")+" → ".join(g.label(x,lang) for x in d["chain"]))
        a=plan["hypothesis"]
        if a:
            c=g.label(a["concept"],lang);vs=a["variables"]
            parts.append(("新構造的思想實驗（虛構、非歷史事實）：" if zh else "Constructed thought experiment (fictional): ")+c)
            subjects=[g.label(e,lang) for e in a["contrast"] if e in g.entities]
            frame=("參考 "+ "、".join(subjects)+" 的議題，並非替其代言。" if zh else "Inspired by the indexed concerns of "+", ".join(subjects)+", not an attribution.") if subjects else ""
            # Parameterised scenario: a concept, an examiner's rule, an unseen case and its hypothetical consequence.
            parts.append((f"{frame} 想像一座研究「{c}」的概念實驗室。受試者用一條規則判別案例：甲只檢查已見案例，乙再提出一個從未見過卻可能符合規則表面的案例。兩人都不訴諸權威。通過有限案例，是否足以證明對「{c}」的理解？" if zh else f"{frame} Imagine a laboratory studying {c}. A participant proposes a rule. One examiner checks familiar cases; another supplies an unseen case that may satisfy its surface criteria. Does passing finite tests establish understanding of {c}?"))
            if zh:parts.append("前提一：若"+vs["p"]["zh"]+"，則"+vs["q"]["zh"]+"。\n前提二："+vs["p"]["zh"]+"。\n結論："+vs["q"]["zh"]+"。前提只是待檢驗假說。")
            else:parts.append("P1: If "+vs["p"]["en"]+", then "+vs["q"]["en"]+".\nP2: "+vs["p"]["en"]+".\nConclusion: "+vs["q"]["en"]+". These are stipulated hypotheses.")
        ev=plan.get("evaluation")
        if a:
            parts.append(("形式表示（命題邏輯）：" if zh else "Propositional form: ")+json.dumps({"premises":a["premises"],"conclusion":a["conclusion"]},ensure_ascii=False))
        if plan.get("objection"):parts.append("候選反對意見：通過有限測試仍可能未真正理解；下面是反模型。此項反對意見僅就本形式模型，不保證是所有哲學觀點中最強。" if zh else "Candidate objection: finite success may not establish understanding; a model follows. Not a universal ranking of objections.")
        if plan.get("revision"):parts.append("修正：將結論限為既定測試範圍內的一致性，不再推出完整理解。" if zh else "Revision: weaken the conclusion to consistency within the stipulated tests, not complete understanding.")
        if ev:
            if plan.get("variation"):parts.append("已將第一項前提替換為其否定，而非保留原論證。" if zh else "The first premise is replaced with its negation.")
            if ev["valid"]:
                parts.append(("在所列形式化前提下結論有效；不等於前提真實。" if zh else "Valid under the formal premises; not proof that the premises are true.") if ev["premises_satisfiable"] else ("前提不相容，形式有效僅為空泛有效。" if zh else "Inconsistent premises; validity is vacuous."))
            else:
                parts.append(("結論不必然成立。反模型：" if zh else "Conclusion is not entailed. Countermodel: ")+json.dumps(ev["countermodels"][0],ensure_ascii=False))
        if plan["unknown"]:parts.append(("目前證據或語義不足；請明確補充所指對象。" if zh else "Insufficient evidence or unsupported grammar; please clarify the subject.")+" ["+plan["unknown"]+"]")
        if ids:
            parts.append("資料來源：" if zh else "Sources:")
            parts.extend(f"[{n+1}] {g.sources[k]['title']} — {g.sources[k]['url']}" for n,k in enumerate(ids))
        return "\n".join(parts)
    def process(self,text,forced=None):
        ir=semantic(text,self.graph,self.state,forced)
        if ir["intent"]=="unknown":return None
        plan=self.plan(ir);out=self.render(plan,ir["language"])
        # Machine-check citations anchored to graph records; not semantic truth verification.
        if any(k not in self.graph.sources for k in plan["sources"]):raise ValueError("Citation integrity")
        self.state.lang=ir["language"];self.state.last_plan=plan;self.state.last_sources=plan["sources"]
        if ir["intent"]!="rewrite":
            self.state.history=(self.state.history+[plan])[-8:]
        return {"response":out,"IR":ir,"plan":plan,"verification":{"citation_ids_valid":True,"semantic_truth":"NOT_AUTOMATICALLY_VERIFIED","execution":"HOST_SYMBOLIC + NATIVE_G_WHEN_REPORTED"}}
