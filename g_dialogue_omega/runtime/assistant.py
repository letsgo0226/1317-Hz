"""G–ASSIST: non-LLM terminal tools, bounded host operations + native G boolean inference."""
import ast,csv,hashlib,io,itertools,json,os,re,stat,subprocess,sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT/"base"
CORE=BASE/"1317-Hz.sh"
CORE_HASH="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
MANIFEST_HASH="dbcfe66721257eae9f16776d6de52085d0aab262319df20cf602b64a8c3c65a2"
VERSION="4.2.0"
MAX_FILE=2*1024*1024
def sha(data):return hashlib.sha256(data).hexdigest()
def verify_base():
    if BASE.is_symlink() or not BASE.is_dir():raise ValueError("Invalid base")
    m=BASE/"SHA256SUMS"
    if m.is_symlink() or sha(m.read_bytes())!=MANIFEST_HASH:raise ValueError("Base manifest mismatch")
    expected={"SHA256SUMS"}
    for line in m.read_text().splitlines():
        digest,name=line.split("  ",1)
        if not re.fullmatch(r"[A-Za-z0-9_.-]+",name) or name in expected:raise ValueError("Invalid manifest")
        p=BASE/name
        if p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=digest:raise ValueError("Base integrity failure: "+name)
        expected.add(name)
    if {p.name for p in BASE.iterdir()}!=expected:raise ValueError("Unexpected base files; refuse import")
    if CORE.stat().st_size!=1317 or sha(CORE.read_bytes())!=CORE_HASH:raise ValueError("Core mismatch")
    return True
def invoke(*args):
    return subprocess.run(["sh",str(CORE),*args],check=True,timeout=5,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
def verify_core():
    original=CORE.read_bytes()
    if invoke("quine")!=original or invoke("decode",invoke("self").decode().strip())!=original:raise ValueError("Core reconstruction failed")
    return {"bytes":len(original),"sha256":sha(original),"quine":True,"codec":True}
def compact(x):
    if x.numerator.bit_length()>1024 or x.denominator.bit_length()>1024:raise ValueError("Arithmetic size limit")
    return x
def calculate(expr):
    if len(expr)>200:raise ValueError("Expression too long")
    tree=ast.parse(expr,mode="eval")
    if sum(1 for _ in ast.walk(tree))>60:raise ValueError("Expression too complex")
    def work(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            raw=ast.get_source_segment(expr,n)
            if not raw or not re.fullmatch(r"[0-9]+(?:\.[0-9]*)?|\.[0-9]+",raw):raise ValueError("Use ordinary decimal integers/fractions")
            return compact(Fraction(raw))
        if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub):
            v=work(n.operand);return compact(v if isinstance(n.op,ast.UAdd) else -v)
        if isinstance(n,ast.BinOp) and type(n.op) in (ast.Add,ast.Sub,ast.Mult,ast.Div):
            a,b=work(n.left),work(n.right)
            if isinstance(n.op,ast.Add):return compact(a+b)
            if isinstance(n.op,ast.Sub):return compact(a-b)
            if isinstance(n.op,ast.Mult):return compact(a*b)
            if not b:raise ValueError("Division by zero")
            return compact(a/b)
        raise ValueError("Only decimal constants, + - * / and parentheses")
    return {"exact":str(work(tree.body)),"execution":"HOST_EXACT_RATIONAL","source":"user expression"}
# Fixed operator machines; symbol 1=false, 2=true, 0=blank. Tables independent of values at run.
def native_bool(op,a,b=None):
    if op=="not":table=[[0,1,10,2,0],[0,2,10,1,0]];t=[1+int(a)];position=0
    elif op in ("and","or"):
        # state 1 or 2 stores first operand; second transitions encode boolean gate.
        table=[[0,1,1,1,1],[0,2,2,2,1]]
        for q in (1,2):
            for x in (1,2):
                value=(q==2 and x==2) if op=="and" else (q==2 or x==2)
                table.append([q,x,10,1+int(value),0])
        t=[1+int(a),1+int(b)];position=1
    else:raise ValueError("Unknown gate")
    state,head,tape,halted=json.loads(invoke("run",json.dumps([0,0,t,table,4],separators=(",",":"))))
    data=dict(tape)
    if state!=10 or head!=position or halted is not True or data.get(head) not in (1,2):raise ValueError("Native invalid result")
    return data[head]==2
def logic(expr):
    if len(expr)>180:raise ValueError("Formula too long")
    tree=ast.parse(expr,mode="eval")
    nodes=list(ast.walk(tree))
    if len(nodes)>40:raise ValueError("Formula too complex")
    names=sorted({n.id for n in nodes if isinstance(n,ast.Name)})
    if len(names)>3 or any(not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,15}",x) for x in names):raise ValueError("At most three simple proposition names")
    calls=0
    def evaluate(n,env,native):
        nonlocal calls
        if isinstance(n,ast.Name):return env[n.id]
        if isinstance(n,ast.Constant) and type(n.value) is bool:return n.value
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):
            a=evaluate(n.operand,env,native)
            if native:calls+=1;return native_bool("not",a)
            return not a
        if isinstance(n,ast.BoolOp) and type(n.op) in (ast.And,ast.Or):
            op="and" if isinstance(n.op,ast.And) else "or"
            v=evaluate(n.values[0],env,native)
            for z in n.values[1:]:
                b=evaluate(z,env,native)
                if native:
                    calls+=1
                    if calls>96:raise ValueError("Native call budget exceeded")
                    v=native_bool(op,v,b)
                else:v=(v and b) if op=="and" else (v or b)
            return v
        raise ValueError("Use names, True/False, and/or/not and parentheses")
    rows=[]
    for values in itertools.product((False,True),repeat=len(names)):
        env=dict(zip(names,values));ref=evaluate(tree.body,env,False);got=evaluate(tree.body,env,True)
        if ref is not got:raise ValueError("Native/reference disagreement")
        rows.append({"input":env,"output":got})
    return {"classification":"TAUTOLOGY" if all(r["output"] for r in rows) else "CONTRADICTION" if not any(r["output"] for r in rows) else "CONTINGENT","rows":rows,"native_calls":calls,"execution":"HOST_ENUMERATION + NATIVE_G_BOOLEAN_GATES","reference_match":True}
def workspace():
    p=Path.home()/"G-workspace"
    if p.is_symlink():raise ValueError("Workspace symlink rejected")
    p.mkdir(mode=0o700,exist_ok=True)
    if not p.is_dir():raise ValueError("Workspace not a directory")
    return p
def read_file(name):
    if not name or len(name)>160 or name in (".","..") or "/" in name or "\\" in name or "\x00" in name:raise ValueError("Use a single filename in ~/G-workspace")
    p=workspace()/name
    if p.suffix.lower() not in (".txt",".md",".csv",".json"):raise ValueError("Only UTF-8 TXT/MD/CSV/JSON")
    if p.is_symlink() or not p.is_file():raise ValueError("Regular file required")
    fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as f:
        st=os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size>MAX_FILE:raise ValueError("File size/type limit")
        raw=f.read(MAX_FILE+1)
    if len(raw)>MAX_FILE:raise ValueError("File size limit")
    return raw.decode("utf-8-sig"),sha(raw)
def tokenize(s):
    words=re.findall(r"[a-zA-Z0-9_]+|[\u3400-\u9fff]+",s.casefold())
    out=set()
    for w in words:
        if re.fullmatch(r"[\u3400-\u9fff]+",w):
            out.update(w[i:i+2] for i in range(len(w)-1));out.update(w)
        else:out.add(w)
    return out
def find_lines(name,query):
    if not query or len(query)>500:raise ValueError("Query required and limited to 500 chars")
    data,digest=read_file(name);terms=tokenize(query)
    if not terms:raise ValueError("Use Latin alphanumeric or CJK query")
    scored=[]
    for n,line in enumerate(data.splitlines(),1):
        score=len(terms & tokenize(line))
        if score:scored.append((score,n,line[:500]))
    scored.sort(key=lambda x:(-x[0],x[1]))
    return {"source":name,"sha256":digest,"method":"literal token overlap; excerpts not verified facts","matches":[{"line":n,"overlap":s,"excerpt":v} for s,n,v in scored[:5]],"matching_lines":len(scored),"execution":"HOST_LOCAL_RETRIEVAL"}
def inspect_file(name):
    data,digest=read_file(name)
    return {"source":name,"sha256":digest,"lines":len(data.splitlines()),"characters":len(data),"utf8_words":len(re.findall(r"\S+",data)),"execution":"HOST_LOCAL_FILE"}
def csvstats(name,column):
    data,digest=read_file(name)
    if not name.lower().endswith(".csv"):raise ValueError("CSV only")
    r=csv.DictReader(io.StringIO(data,newline=""),strict=True)
    if not r.fieldnames or len(r.fieldnames)>128 or len(set(r.fieldnames))!=len(r.fieldnames) or column not in r.fieldnames:raise ValueError("Invalid/missing/duplicate column")
    vals=[];missing=0;invalid=0;total=0
    for row in r:
        total+=1
        if total>20000 or None in row or any(v is None for v in row.values()):raise ValueError("Row limit or malformed row")
        v=row[column].strip()
        if not v:missing+=1;continue
        if len(v)>64 or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)",v):invalid+=1;continue
        vals.append(Fraction(v))
    result={"rows":total,"numeric":len(vals),"missing":missing,"invalid":invalid}
    if vals:
        total_value=sum(vals,Fraction(0));result.update(sum=str(total_value),mean=str(total_value/len(vals)),min=str(min(vals)),max=str(max(vals)))
    return {"source":name,"sha256":digest,"column":column,"statistics":result,"execution":"HOST_EXACT_RATIONAL"}
COMMANDS={"/calc":"exact rational arithmetic, host","/logic":"native G Boolean-gate truth table","/inspect":"local text metadata","/find":"local lexical excerpts with line sources","/csvstats":"CSV numeric statistics, host","/workspace":"local file boundary","/plan":"fixed checklist, no execution","/tools":"capability registry","/stop":"stop session"}
def split(arg):
    a,sep,b=arg.partition("|")
    if not sep or not a.strip() or not b.strip():raise ValueError("Use filename | query or column")
    return a.strip(),b.strip()
def handle_tool(line):
    if len(line.encode("utf-8"))>4096:raise ValueError("Tool input too long")
    cmd,_,arg=line.strip().partition(" ")
    if line.startswith("計算 "):cmd,arg="/calc",line[3:]
    elif line.lower().startswith("calculate "):cmd,arg="/calc",line[10:]
    elif line.startswith("真值表 "):cmd,arg="/logic",line[4:]
    if cmd=="/calc":return calculate(arg)
    if cmd=="/logic":return logic(arg)
    if cmd=="/inspect":return inspect_file(arg.strip())
    if cmd=="/find":return find_lines(*split(arg))
    if cmd=="/csvstats":return csvstats(*split(arg))
    if cmd=="/workspace":return {"path":str(workspace()),"allowed":[".txt",".md",".csv",".json"],"read_only":True,"no_automatic_upload":True}
    if cmd=="/plan":
        plans={"research":["State question","Select public sources explicitly","Compare claims with citations","Record uncertainties"],"data":["Copy trusted file into workspace","Inspect file","Select numeric column","Run CSV statistics","Review invalid/missing values"]}
        if arg not in plans:raise ValueError("Use /plan research or /plan data")
        return {"steps":plans[arg],"execution":"FIXED_TEMPLATE","executed":False}
    if cmd=="/tools":return {"new":COMMANDS,"inherited":"G-LANG online retrieval, memory, compiler","LLM":"NONE","external_effects":"existing public retrieval with privacy confirmation; no automatic uploads"}
    if cmd=="/stop":return None
    return NotImplemented
def main():
    os.umask(0o077);verify_base()
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(BASE))
    import online,lang_runtime
    sys.path.insert(0,str(ROOT))
    import answer_engine as ae
    import dialogue as dl
    import native_subset as ns
    import deterministic_tools as dt
    from network_diagnostics import Diagnostics
    import semantic_router as sr
    import horn
    core=verify_core()
    if sys.argv[1:]==["--selftest"]:
        assert calculate("0.1+0.2")["exact"]=="3/10"
        assert "沒有足以組成回答" in ae.compose("What is philosophy?",[])
        assert dt.chinese_calculation("請計算三分之一加五分之二。")["exact"]=="11/15"
        assert ns.run_tokens(ns.lex("not 0"),invoke)["value"] is True
        assert dl.Dialogue().process("What is philosophy?")["plan"]["sources"]
        x=logic("p or not p");assert x["classification"]=="TAUTOLOGY" and x["native_calls"]==4
        print(json.dumps({"G_ASSIST":VERSION,"core":core,"selftest":"PASS","LLM":"NONE","logic":x}))
        return
    if sys.argv[1:]:raise SystemExit("Unknown argument")
    class AssistChat(lang_runtime.LangChat):
        last_answer_records=[]
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            self.dialogue=dl.Dialogue(native=native_bool)
            self.last_dialogue=None
            self.math=sr.MathSession(calculate); self.active_tool=None
            self.diagnostics=Diagnostics(online.w,online.mw.wiki)
            self.diagnostics.add(provider="startup probe",dns="PASS_INFERRED" if self.mode=="ONLINE_READY" else "FAIL" if "DNS" in self.reason else "UNKNOWN",tls="PASS_INFERRED" if self.mode=="ONLINE_READY" else "FAIL" if "TLS" in self.reason else "UNKNOWN",http="2xx; exact unavailable" if self.mode=="ONLINE_READY" else "UNKNOWN",parser="not search",result_count=None,reason=self.reason)
        def new_provider(self,q,provider):
            q=ae.validate_query(q)
            if not self.online or self.mode!="ONLINE_READY" or self.rate_limited:return "未在線或已限流，未送出查詢。"
            if not sr.external_gate(self.online,self.mode=="ONLINE_READY",self.ask("將這個查詢送至 "+provider+"（公開免費介面，不附本機記憶）？[y/N] ").strip().lower()=="y"):return "未傳送查詢。"
            try:
                r=self.diagnostics.bibliographic(q,provider);self.last_answer_records=r
                self.last_provider=provider;self.last_status="metadata only"
                return ae.compose(q,r,[provider+" metadata only"])
            except (OSError,ValueError,TypeError,KeyError,online.http.client.HTTPException) as exc:
                if str(exc)=="HTTP status 429":self.rate_limited=True;self.mode="ONLINE_UNAVAILABLE";self.reason="HTTP 429; stopped"
                return "來源尚不可用："+online.safe_error(exc)
        def symbolic(self,line,command,arg):
            # Process local grammar before any network path. Context stays in process.
            if command=="/context":
                if self.active_tool=="math":return json.dumps({"active":"math","first":self.math.first,"recent":self.math.history[-3:],"scope":"local session"},ensure_ascii=False)
                st=self.dialogue.state
                return json.dumps({"focus":st.focus,"topic":st.topic,"pair":st.pair,"argument":st.argument,"stored_turn_plans":len(st.history),"memory_scope":"session only; not uploaded"},ensure_ascii=False)
            if command=="/why":
                if self.active_tool=="math" and self.math.history:return json.dumps(self.math.handle("為什麼",True),ensure_ascii=False)
                if self.last_dialogue:return json.dumps(self.last_dialogue,ensure_ascii=False)
                return "No symbolic response trace yet."
            if command=="/sources":
                if self.last_dialogue:return json.dumps({k:self.dialogue.graph.sources[k] for k in self.last_dialogue["plan"]["sources"]},ensure_ascii=False)
                return json.dumps([{"source":r["source"],"status":r["status"]} for r in self.last_answer_records],ensure_ascii=False)
            if command=="/diagnostics":return json.dumps(self.diagnostics.trace,ensure_ascii=False)
            if command=="/bootstrap":return json.dumps(ns.bootstrap_report(),ensure_ascii=False)
            if command=="/gparse":return json.dumps(ns.run_tokens(ns.lex(arg),invoke),ensure_ascii=False)
            if command=="/nativeinc":return json.dumps(ns.increment(arg.strip(),invoke),ensure_ascii=False)
            if command=="/economy":return json.dumps(dt.economy(json.loads(arg),native_bool),ensure_ascii=False)
            if command=="/reason" and arg.strip().startswith("{"):
                spec=json.loads(arg)
                if "facts" in spec:return json.dumps(horn.reason(spec),ensure_ascii=False)
                return json.dumps(dt.abduce(spec["base"],spec["observation"],spec["hypotheses"]),ensure_ascii=False)
            if command in ("/argument","/evaluate","/counterexample") and arg.strip().startswith("{"):
                spec=json.loads(arg);r=dl.evaluate_argument(spec["premises"],spec["conclusion"])
                return json.dumps(r,ensure_ascii=False)
            if command in ("/discover","/entity"):self.last_dialogue=None;return self.new_provider(arg,"OpenAlex" if command=="/discover" else "Wikidata")
            selected={"/reason":"reason","/compare":"compare","/argument":"argument","/counterexample":"counterexample","/thought":"thought","/synthesize":"rewrite","/explain":"definition","/evaluate":"evaluate"}
            if command=="/ask":
                r=self.dialogue.process(arg)
                if r:self.last=[];self.last_dialogue=r;return r["response"]
                return NotImplemented
            if command in selected:
                query=arg or ("重新整理" if command=="/synthesize" else command[1:])
                r=self.dialogue.process(query,selected[command])
                self.last=[];self.last_dialogue=r
                return r["response"] if r else "No supported question."
            if not command.startswith("/") and line.strip():
                calc=dt.chinese_calculation(line)
                if calc is not None:return json.dumps(calc,ensure_ascii=False)
                r=self.dialogue.process(line)
                if r:
                    self.last=[];self.last_dialogue=r
                    return r["response"]
                self.last_dialogue=None
            return NotImplemented
        def answer(self,q,only_papers=False):
            q=ae.validate_query(q)
            self.last=[];self.last_answer_records=[]
            if not only_papers:
                local=self.memory.search(q)
                if local:
                    notes=[dict(r,kind="LOCAL_NOTE") for r in local]
                    return ae.compose(q,notes,["本機檢索；無外部請求"])
            if not self.online or self.mode!="ONLINE_READY" or self.rate_limited:
                return "目前未具備已驗證在線連線；不捏造回答。"+self.status()
            if not sr.external_gate(self.online,self.mode=="ONLINE_READY",self.ask("這次查詢將送至公開搜尋及 Crossref（一般查詢最多再讀兩個公開頁面），不附私人筆記。確認？[y/N] ").strip().lower()=="y"):
                return "未傳送查詢。"
            if only_papers:
                try:
                    rec=ae.paper_lookup(q,lambda u:self.diagnostics.fetch(u,"Crossref"))
                    self.last_provider="Crossref bibliographic metadata";self.last_status="success; metadata only"
                    return ae.compose(q,rec,["Crossref bibliographic metadata"])
                except (OSError,ValueError,TypeError,KeyError,online.http.client.HTTPException) as e:
                    if str(e)=="HTTP status 429":self.rate_limited=True;self.mode="ONLINE_UNAVAILABLE";self.reason="429 stopped"
                    return "Crossref 未完成："+online.safe_error(e)
            lang,_=online.choose(self.lang,q)
            r=ae.research(q,lambda x:self.diagnostics.search(x,online.edition(lang)),lambda x:self.diagnostics.read_page(x),lambda x:ae.paper_lookup(x,lambda u:self.diagnostics.fetch(u,"Crossref")))
            self.last_answer_records=r["records"]
            self.last=[x for x in r["records"] if x["kind"] in ("READ_PAGE","SEARCH_SNIPPET")]
            self.last_provider="; ".join(r["attempts"])[:400];self.last_status="bounded attempt; see citations and record"
            if r["rate_limited"]:self.rate_limited=True;self.mode="ONLINE_UNAVAILABLE";self.reason="HTTP 429; stopped"
            return r["answer"]
        def status(self):
            result=json.loads(super().status())
            result.update(AssistVersion="0.2.0-compatible",DialogueVersion=VERSION,AssistRuntime=str(ROOT/"assistant.py"),AssistLauncher=str(ROOT/"G-assist"),engine="NON_LLM: symbolic dialogue + evidence retrieval",native_bootstrap=ns.bootstrap_report(),last_network_diagnostics=self.diagnostics.trace[-3:] if hasattr(self,"diagnostics") else [], dialogue_launcher=str(Path.home()/"G-dialogue"), dialogue_current_matches=(Path.home()/".g-dialogue/current").resolve()==ROOT, legacy_launcher_path=str(Path.home()/"G"))
            return json.dumps(result,ensure_ascii=False)
        def handle(self,line):
            # Semantic arithmetic and arithmetic follow-ups must be intercepted before all network paths.
            try:
                result=self.math.handle(line,self.active_tool=="math")
                if result is not None:
                    self.active_tool="math";self.last_dialogue=None;self.last=[];return json.dumps(result,ensure_ascii=False)
            except (ValueError,ArithmeticError,SyntaxError,TypeError) as exc:
                self.active_tool="math"
                return "本機算術語法尚未支援；未傳送網路："+str(exc)[:200]
            try:r=handle_tool(line)
            except (ValueError,ArithmeticError,SyntaxError,OSError,UnicodeError,csv.Error,subprocess.SubprocessError) as e:return "TOOL ERROR: "+str(e)[:300]
            if r is not NotImplemented:return None if r is None else json.dumps(r,ensure_ascii=False)
            if line.strip()=="/help":return super().handle(line)+"\n"+json.dumps(COMMANDS,ensure_ascii=False)+"\n/ask /papers /discover /entity /reason /compare /argument /counterexample /thought /synthesize /context /explain /evaluate /why /sources /diagnostics /gparse /nativeinc /economy"
            if line.strip()=="/capabilities":return super().handle(line)+"\n"+json.dumps({"dialogue":"bounded grammar+graph+truth table; no LLM","native_subset":ns.bootstrap_report(),"network":"public read-only consent; Crossref/OpenAlex/Wikidata metadata; not universal search"},ensure_ascii=False)
            command,_,query=line.strip().partition(" ")
            try:
                z=self.symbolic(line,command,query)
                if z is not NotImplemented:
                    if self.last_dialogue:self.active_tool="dialogue"
                    return z
            except (ValueError,SyntaxError,ArithmeticError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError) as exc:return "DIALOGUE ERROR: "+str(exc)[:300]
            if not command.startswith("/") and line.strip():
                route=sr.select(line,self.active_tool=="math")
                if route=="LOCAL_MEMORY":
                    m=re.match(r"^(?:請|请)?(?:記住|记住)\s*(.+)$",line.strip())
                    if m:return super().handle("/learn "+m[1])
                    return "請使用 /learn 文字，記憶只保存在本機。"
                if route=="PROGRAMMING_CLARIFY":return "可用 /lang 與 /run 執行受限的型別程式；任意程式碼尚未支援。"
                if route=="TRANSLATION_CLARIFY":return "目前沒有一般翻譯引擎；請指定受支援的雙語概念或提供資料。未上網。"
                if route=="DOCUMENT_CLARIFY":return "請使用 /workspace 放入授權文件，再用 /inspect 檔名、/find 檔名 | 關鍵字 或 /csvstats 檔名 | 欄位。"
                if route=="ECONOMIC_CLARIFY":return "可用 /economy JSON 做本機估算與布林條件測試；沒有 iSH 版 Freelance Radar 連接權限，也未投標。"
                if route=="WRITING_CLARIFY":return "可用 /argument、/thought、/synthesize 組織有限論證；開放式文章生成尚未支援。"
                if route=="FORMAL_LOGIC":return "請輸入 /logic p or not p 或 /evaluate JSON，這些本機工具不需要網路。"
                if route!="RETRIEVAL" and not re.search(r"什麼|什么|哪|誰|谁|如何|為何|为什么|為什麼|what|who|how|why|where|when",line,re.I):return "我還無法確認你的意圖；請指定要進行的本機工具或公開查詢。未上網。"
            if command in ("/ask","/papers") or (line.strip() and not line.strip().startswith("/")):
                try:
                    self.last_dialogue=None
                    return self.answer(query if command.startswith("/") else line.strip(),command=="/papers")
                except (ValueError,TypeError,KeyError,OSError,UnicodeError) as exc:return "ANSWER ERROR: "+str(exc)[:300]
            # Never route a local-tool command or local file contents to public retrieval.
            return super().handle(line)
    online.Chat=AssistChat
    print("G–DIALOGUE–Ω "+VERSION+" | NON-LLM | /tools /context /why /sources /bootstrap /stop",flush=True)
    online.main()
if __name__=="__main__":main()
