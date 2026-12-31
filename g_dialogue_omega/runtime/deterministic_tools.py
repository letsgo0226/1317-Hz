import re
from fractions import Fraction
from dialogue import evaluate_argument
DIG='零一二三四五六七八九'
def numeral(x):
    if re.fullmatch(r"[0-9]{1,4}",x):return int(x)
    if len(x)==1 and x in DIG:return DIG.index(x)
    if x=="兩":return 2
    if "十" in x and x.count("十")==1:
        a,_,b=x.partition("十")
        if a and (len(a)!=1 or a not in DIG[1:]):raise ValueError("number")
        if b and (len(b)!=1 or b not in DIG[1:]):raise ValueError("number")
        return (DIG.index(a) if a else 1)*10+(DIG.index(b) if b else 0)
    raise ValueError("Restricted Chinese numeral grammar")
def chinese_calculation(text):
    if not re.match(r"^(?:請)?計算",text):return None
    expr=re.sub(r"^(?:請)?計算\s*","",text).strip("。？? ")
    parts=re.split(r"(加|減|乘|除以)",expr)
    if not parts or len(parts)>15:raise ValueError("Restricted arithmetic")
    vals=[]
    for k,t in enumerate(parts):
        if k%2:vals.append(t);continue
        a,sep,b=t.strip().partition("分之")
        if sep:
            den=numera=numeral(a)
            if den==0:raise ValueError("Division by zero")
            vals.append(Fraction(numeral(b),den))
        else:vals.append(Fraction(numeral(a)))
    # precedence multiplication/division then addition/subtraction
    stack=[vals[0]]
    for i in range(1,len(vals),2):
        op,v=vals[i:i+2]
        if op in ("乘","除以"):
            stack[-1]=stack[-1]*v if op=="乘" else stack[-1]/v
        else:stack.extend([op,v])
    ans=stack[0]
    for i in range(1,len(stack),2):ans=ans+stack[i+1] if stack[i]=="加" else ans-stack[i+1]
    return {"exact":str(ans),"execution":"HOST_FRACTION","grammar":"Chinese integers/fractions/operators; bounded"}
def abduce(base,observation,hypotheses):
    # Candidate hypotheses in a finite vocabulary; minimum compatible explanation, not truth.
    if not isinstance(hypotheses,list) or len(hypotheses)>4:raise ValueError("Hypothesis budget")
    answers=[]
    for n in range(len(hypotheses)+1):
        import itertools
        for choices in itertools.combinations(hypotheses,n):
            if len(base)+n>5:continue
            r=evaluate_argument(base+list(choices),observation)
            if r["premises_satisfiable"] and r["valid"]:answers.append(list(choices))
        if answers:break
    return {"minimal_candidates":answers,"status":"HYPOTHESES_NOT_FACTS","execution":"HOST_BOUNDED_ENUMERATION"}
def economy(d,native):
    if not isinstance(d,dict):raise ValueError("Object required")
    def amount(k):
        v=d.get(k)
        if not isinstance(v,str) or not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,2})?",v):raise ValueError("Use nonnegative decimal strings")
        return Fraction(v)
    # A native boolean AND is not a real authorization proof, only adjudicates supplied booleans.
    flags=[d.get(k) is True for k in ("eligibility","ai_permitted","safe","authorized_research")]
    gate=True
    for f in flags:gate=native("and",gate,f)
    gross=amount("gross");fees=amount("fees");costs=amount("costs");upfront=amount("upfront")
    return {"estimated_net":str(gross-fees-costs),"research_candidate":gate and upfront==0,
            "status":"SIMULATION_ONLY_NO_EXTERNAL_ACTION","flags_are_user_supplied_not_verified":True,"execution":"HOST_FRACTION + NATIVE_BOOLEAN_GATE"}
