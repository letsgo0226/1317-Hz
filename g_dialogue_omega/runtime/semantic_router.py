"""Bounded non-LLM semantic compiler for arithmetic and local tool routing.
Natural tokens -> canonical IR -> exact host rational value; no external effects."""
import re,json
from fractions import Fraction
from decimal import Decimal,localcontext
from deterministic_tools import numeral
DIG="零一二三四五六七八九"
EN={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,"seventeen":17,"eighteen":18,"nineteen":19,"twenty":20}
DEN={"half":2,"halves":2,"third":3,"thirds":3,"quarter":4,"quarters":4,"fourth":4,"fourths":4,"fifth":5,"fifths":5,"sixth":6,"sixths":6,"seventh":7,"sevenths":7,"eighth":8,"eighths":8,"ninth":9,"ninths":9,"tenth":10,"tenths":10}
OPS={"加上":"+","加":"+","減去":"-","減":"-","减去":"-","减":"-","乘以":"*","乘":"*","除以":"/","plus":"+","minus":"-","times":"*","multiplied by":"*","divided by":"/"}
OP_RE=r"(加上|加|減去|減|减去|减|乘以|乘|除以|\bmultiplied by\b|\bdivided by\b|\bplus\b|\bminus\b|\btimes\b)"
def norm(t):return t.strip().strip("。！？?!").strip()
def bounded(x):
    if x.numerator.bit_length()>4096 or x.denominator.bit_length()>4096:raise ValueError("rational resource bound")
    return x
def number(s):
    s=s.casefold().strip();sign=1
    if s.startswith(("負","负")):sign=-1;s=s[1:].strip()
    if s.startswith("negative "):sign=-1;s=s[9:].strip()
    if len(s)>200:raise ValueError("operand length")
    if re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?",s):return bounded(sign*Fraction(s))
    if re.fullmatch(r"[+-]?[0-9]+/[0-9]+",s):return bounded(sign*Fraction(s))
    if s in EN:return Fraction(sign*EN[s])
    if "分之" in s:
        a,b=s.split("分之",1);den=number(a);num=number(b)
        if den.denominator!=1 or num.denominator!=1 or not den:raise ValueError("invalid fraction")
        return bounded(sign*num/den)
    if "點" in s or "点" in s:
        a,b=re.split("[點点]",s,maxsplit=1)
        if len(b)>12 or not b or any(c not in DIG for c in b):raise ValueError("decimal")
        return bounded(sign*(number(a)+Fraction(int("".join(str(DIG.index(c)) for c in b)),10**len(b))))
    m=re.fullmatch(r"(.+?)\s+over\s+(.+)",s)
    if m:return bounded(sign*number(m[1])/number(m[2]))
    parts=s.split()
    if len(parts)==2 and parts[1] in DEN:
        a=1 if parts[0] in ("a","an") else number(parts[0])
        return bounded(sign*a/DEN[parts[1]])
    s=s.replace("两","兩")
    return Fraction(sign*numeral(s))
def tokenize_arithmetic(text):
    text=norm(text).casefold()
    text=re.sub(r"^(?:(?:請|请)?(?:計算|计算)|calculate|compute)\s*","",text)
    # Pure ASCII may be evaluated by the existing safe AST calculator in the runtime.
    parts=re.split(OP_RE,text)
    if not parts or len(parts)>31:raise ValueError("token budget")
    ir=[]
    for i,t in enumerate(parts):
        if i%2:
            if t not in OPS:raise ValueError("operator")
            ir.append({"op":OPS[t]})
        else:
            v=number(t.strip())
            ir.append({"value":str(v)})
    return ir
def solve(ir):
    if not isinstance(ir,list) or not ir or len(ir)%2!=1 or len(ir)>31:raise ValueError("IR invalid")
    ops=[]
    for i,t in enumerate(ir):
        if i%2==0:
            if set(t)!={"value"}:raise ValueError("value")
            ops.append(bounded(Fraction(t["value"])))
        else:
            if set(t)!={"op"} or t["op"] not in "+-*/":raise ValueError("op")
            ops.append(t["op"])
    stack=[ops[0]];trace=[]
    def apply(a,op,b):
        if op=="+":v=a+b
        elif op=="-":v=a-b
        elif op=="*":v=a*b
        elif op=="/":v=a/b
        else:raise ValueError("op")
        v=bounded(v);trace.append({"left":str(a),"operator":op,"right":str(b),"result":str(v)});return v
    for i in range(1,len(ops),2):
        op,b=ops[i:i+2]
        if op in "*/":stack[-1]=apply(stack[-1],op,b)
        else:stack.extend([op,b])
    v=stack[0]
    for i in range(1,len(stack),2):v=apply(v,stack[i],stack[i+1])
    return v,trace
def is_calc(text):
    low=norm(text).casefold()
    if re.match(r"^(?:(?:請|请)?(?:計算|计算)|calculate\b|compute\b)",low):return True
    if re.fullmatch(r"(?:what is\s+)?[0-9.()+*/\- ]+",low) and re.search(r"[+*/-]",low):return True
    if re.search(OP_RE,low) and re.search(r"分之|[0-9]|\b(one|two|three|four|five|six|seven|eight|nine|ten)\b",low):return True
    return False
class MathSession:
    def __init__(self,ascii_calc=None):self.history=[];self.first=None;self.ascii_calc=ascii_calc
    def save(self,ir,value,trace):
        result={"exact":str(value),"IR":ir,"steps":trace,"execution":"HOST_EXACT_RATIONAL","network_requests":0}
        if self.first is None:self.first=result
        self.history=(self.history+[result])[-32:]
        return result
    def handle(self,text,active=False):
        low=norm(text).casefold()
        if low.startswith("/calc "):
            # Preserve existing exact AST calculator for ASCII typed expressions.
            # Its result is exact, and canonical result/context recorded; no web fallback.
            if not self.ascii_calc:raise ValueError("calculator unavailable")
            r=self.ascii_calc(low[6:]);return self.save({"intent":"arithmetic","expression":low[6:],"type":"ASCII_AST"},Fraction(r["exact"]),[])
        if is_calc(text):
            expr=re.sub(r"^(?:(?:請|请)?(?:計算|计算)|calculate\b|compute\b|what is\b)\s*","",low)
            if self.ascii_calc and re.fullmatch(r"[0-9.()+*/\- ]+",expr):
                r=self.ascii_calc(expr);return self.save({"intent":"arithmetic","expression":expr,"type":"ASCII_AST"},Fraction(r["exact"]),[])
            tokens=tokenize_arithmetic(low);v,tr=solve(tokens);return self.save({"intent":"arithmetic","tokens":tokens},v,tr)
        if not active or not self.history:return None
        prev=self.history[-1]
        m=re.fullmatch(r"(?:再|then\s+)(乘以|乘|除以|加上|加|減去|減|减去|减|times|plus|minus|divided by|multiply by|add)\s*(.+)",low)
        if m:
            op=OPS.get(m[1],{"multiply by":"*","add":"+"}.get(m[1]));tokens=[{"value":prev["exact"]},{"op":op},{"value":str(number(m[2]))}]
            v,tr=solve(tokens);return self.save({"intent":"arithmetic_followup","previous":prev["exact"],"tokens":tokens},v,tr)
        if re.search(r"換算成小數|换算成小数|轉成小數|转成小数|decimal",low):
            v=Fraction(prev["exact"]);d=v.denominator
            for p in (2,5):
                while d%p==0:d//=p
            with localcontext() as ctx:
                ctx.prec=2*(v.numerator.bit_length()+v.denominator.bit_length())+10
                if d==1:
                    exact=format(Decimal(v.numerator)/Decimal(v.denominator),"f")
                    return {"decimal":exact,"exact_decimal":True,"source":prev["exact"],"execution":"HOST_EXACT_RATIONAL","network_requests":0}
                ctx.prec=18
                return {"decimal":str(Decimal(v.numerator)/Decimal(v.denominator)),"exact_decimal":False,"source":prev["exact"],"execution":"HOST_DECIMAL_APPROXIMATION","network_requests":0}
        if re.search(r"第一個.*答案|第一个.*答案|first.*answer",low):
            return {"exact":self.first["exact"],"IR":self.first["IR"],"execution":"HOST_CONTEXT_RECALL","network_requests":0}
        if re.search(r"(需要|需不需要|是否).*上網|(?:需要|是否).*上网|need.*internet|require.*web",low):
            return {"answer":"不需要上網；此計算完全在本機執行。","local_only":True,"network_requests":0}
        if low in ("為什麼","为什么","why","怎麼算","怎么算","explain"):
            return {"explanation":"依上一輪有理數運算規則，分子分母精確計算並約分。下方列出實際中間步驟。","previous":prev,"execution":"HOST_CONTEXT_EXPLANATION","network_requests":0}
        return None
def select(text,math_active=False):
    low=norm(text).casefold()
    if low.startswith("/"):return "EXPLICIT"
    if is_calc(text):return "ARITHMETIC"
    if math_active and (re.match(r"^(再|then\s+)",low) or re.search(r"換算成小數|换算成小数|第一個.*答案|第一个.*答案|需要.*上網|是否.*上网|why|decimal",low) or low in ("為什麼","为什么","怎麼算","怎么算")):return "ARITHMETIC_CONTEXT"
    if re.search(r"翻譯|翻译|translate",low):return "TRANSLATION_CLARIFY"
    if re.search(r"寫程式|写程序|write.*code|編譯|编译",low):return "PROGRAMMING_CLARIFY"
    if re.search(r"真值表|形式邏輯|形式逻辑|truth table|argument.*valid",low):return "FORMAL_LOGIC"
    if re.search(r"記住|记住|remember",low):return "LOCAL_MEMORY"
    if re.search(r"文件|檔案|档案|csv|document",low):return "DOCUMENT_CLARIFY"
    if re.search(r"接案|報酬|报酬|economic|freelance",low):return "ECONOMIC_CLARIFY"
    if re.search(r"寫作|写作|撰寫|撰写|write.*essay",low):return "WRITING_CLARIFY"
    if re.search(r"搜尋|搜索|查詢|查询|search|look up",low):return "RETRIEVAL"
    return "SYMBOLIC_OR_CLARIFY"
def external_gate(online,ready,consent):
    return online is True and ready is True and consent is True
