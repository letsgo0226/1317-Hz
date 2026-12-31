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
VERSION="0.1.0"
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
    core=verify_core()
    if sys.argv[1:]==["--selftest"]:
        assert calculate("0.1+0.2")["exact"]=="3/10"
        x=logic("p or not p");assert x["classification"]=="TAUTOLOGY" and x["native_calls"]==4
        print(json.dumps({"G_ASSIST":VERSION,"core":core,"selftest":"PASS","LLM":"NONE","logic":x}))
        return
    if sys.argv[1:]:raise SystemExit("Unknown argument")
    class AssistChat(lang_runtime.LangChat):
        def status(self):
            result=json.loads(super().status())
            result.update(AssistVersion=VERSION,AssistRuntime=str(ROOT/"assistant.py"),AssistLauncher=str(ROOT/"G-assist"),engine="NON_LLM: retrieval + symbolic tools")
            return json.dumps(result,ensure_ascii=False)
        def handle(self,line):
            try:r=handle_tool(line)
            except (ValueError,ArithmeticError,SyntaxError,OSError,UnicodeError,csv.Error,subprocess.SubprocessError) as e:return "TOOL ERROR: "+str(e)[:300]
            if r is not NotImplemented:return None if r is None else json.dumps(r,ensure_ascii=False)
            if line.strip()=="/help":return super().handle(line)+"\n"+json.dumps(COMMANDS,ensure_ascii=False)
            # Never route a local-tool command or local file contents to public retrieval.
            return super().handle(line)
    online.Chat=AssistChat
    print("G–ASSIST–Ω "+VERSION+" | NON-LLM | /tools /calc /logic /workspace /stop",flush=True)
    online.main()
if __name__=="__main__":main()
