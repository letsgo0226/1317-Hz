"""Actual deterministic G tables: finite alphabet and bounded register tape.
Each segment starts q=0,h=0, terminates at q=1/2/3/4. Host owns IR pc.
"""
from .type_checker import INT,BOOL,LO,HI,type_value
MAX_TABLE=4096
OK=1;TRUE=2;FALSE=3;ERROR=4
SYMBOLS=tuple(range(12))
def enc(v):
    t=type_value(v)
    return int(v)+1 if t==BOOL else v-LO+3
def dec(v,t):
    if t==BOOL and v in (1,2):return bool(v-1)
    if t==INT and 3<=v<=11:return v+LO-3
    raise ValueError("uninitialized or wrong tape symbol")
def domain(t):return (1,2) if t==BOOL else tuple(range(3,12))
def op_result(op,a,b=None):
    if op=="ADD":return a+b
    if op=="SUB":return a-b
    if op=="MUL":return a*b
    if op=="EQ":return a==b
    if op=="NE":return a!=b
    if op=="LT":return a<b
    if op=="LE":return a<=b
    if op=="GT":return a>b
    if op=="GE":return a>=b
    if op=="NOT":return not a
    if op=="NEG":return -a
    raise ValueError("operator")
class Table:
    def __init__(self):
        self.rows=[];self.keys=set();self.next=5;self.routes={};self.writes={}
    def state(self):
        q=self.next;self.next+=1;return q
    def row(self,q,s,n,w,d):
        if len(self.rows)>=MAX_TABLE or (q,s) in self.keys:raise ValueError("transition table budget/determinism")
        self.keys.add((q,s));self.rows.append([q,s,n,w,d])
    def route(self,src,dst,target):
        if src==dst:return target
        k=(src,dst,target)
        if k in self.routes:return self.routes[k]
        q=self.state();self.routes[k]=q;d=1 if dst>src else -1
        nxt=self.route(src+d,dst,target)
        for s in SYMBOLS:self.row(q,s,nxt,s,d)
        return q
    def enter(self,target):
        for s in SYMBOLS:self.row(0,s,target,s,0)
    def write(self,dst,value):
        k=(dst,value)
        if k in self.writes:return self.writes[k]
        q=self.state();self.writes[k]=q;nxt=self.route(dst,0,OK)
        for s in SYMBOLS:self.row(q,s,nxt,value,0)
        return q
    def branch(self,q,pos,t,fn):
        for s in SYMBOLS:
            nxt=fn(s) if s in domain(t) else ERROR
            self.row(q,s,nxt,s,0)
def generate(instruction,types):
    t=Table();op=instruction.op;a=instruction.args
    if op=="WRITE":
        dst,v=a;t.enter(t.route(0,dst,t.write(dst,enc(v))))
    elif op in ("COPY","UNARY"):
        dst,src=a if op=="COPY" else (a[0],a[2]);q=t.state();t.enter(t.route(0,src,q))
        def fn(s):
            v=dec(s,types[src])
            try:val=enc(v if op=="COPY" else op_result(a[1],v))
            except ValueError:return ERROR
            return t.route(src,dst,t.write(dst,val))
        t.branch(q,src,types[src],fn)
    elif op in ("BINARY","COMPARE"):
        dst,operation,left,right=a;q=t.state();t.enter(t.route(0,left,q))
        def lhs(s):
            v=dec(s,types[left]);r=t.state()
            def rhs(sym):
                try:val=enc(op_result(operation,v,dec(sym,types[right])))
                except ValueError:return ERROR
                return t.route(right,dst,t.write(dst,val))
            t.branch(r,right,types[right],rhs)
            return t.route(left,right,r)
        t.branch(q,left,types[left],lhs)
    elif op in ("BRANCH","RETURN"):
        src=a[0];q=t.state();t.enter(t.route(0,src,q))
        def fn(s):return t.route(src,0,(TRUE if dec(s,types[src]) else FALSE) if op=="BRANCH" else OK)
        t.branch(q,src,types[src],fn)
    elif op=="JUMP":t.enter(OK)
    else:raise ValueError("unsupported IR")
    return t.rows
def tables(program):
    return tuple(generate(x,program.reg_types) for x in program.instructions)
