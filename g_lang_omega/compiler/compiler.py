"""Non-evaluating compiler: AST→explicit typed registers/IR.
Function calls inline finite pure bodies; recursive cycles are rejected.
"""
import ast,hashlib
from .parser import parse
from .type_checker import *
from .ir import Instruction,Program
MAX_REG=48;MAX_IR=128
class Compiler:
    def __init__(self):
        self.reg=[];self.code=[];self.func={};self.calls=[]
    def new(self,t):
        if len(self.reg)>=MAX_REG:raise ValueError("register budget")
        self.reg.append(t);return len(self.reg)-1
    def emit(self,op,*args):
        if len(self.code)>=MAX_IR:raise ValueError("IR budget")
        self.code.append(Instruction(op,tuple(args)));return len(self.code)-1
    def fix(self,i,*args):self.code[i]=Instruction(self.code[i].op,tuple(args))
    def const(self,value):
        t=type_value(value);r=self.new(t);self.emit("WRITE",r,value);return r,t
    def expr(self,n,env):
        if isinstance(n,ast.Constant):return self.const(n.value)
        if isinstance(n,ast.Name):
            if n.id not in env:raise ValueError("unknown variable")
            return env[n.id]
        if isinstance(n,ast.UnaryOp) and type(n.op) in UNARY:
            a,t=self.expr(n.operand,env);op=UNARY[type(n.op)];out=unary_type(op,t);r=self.new(out);self.emit("UNARY",r,op,a);return r,out
        if isinstance(n,ast.BinOp) and type(n.op) in BINARY:
            a,t=self.expr(n.left,env);b,u=self.expr(n.right,env);op=BINARY[type(n.op)];out=binary_type(op,t,u);r=self.new(out);self.emit("BINARY",r,op,a,b);return r,out
        if isinstance(n,ast.Compare) and len(n.ops)==len(n.comparators)==1 and type(n.ops[0]) in COMPARE:
            a,t=self.expr(n.left,env);b,u=self.expr(n.comparators[0],env);op=COMPARE[type(n.ops[0])];out=binary_type(op,t,u);r=self.new(out);self.emit("COMPARE",r,op,a,b);return r,out
        if isinstance(n,ast.BoolOp) and type(n.op) in (ast.And,ast.Or) and len(n.values)>=2:
            a,t=self.expr(n.values[0],env)
            if t!=BOOL:raise ValueError("Boolean operand")
            r=self.new(BOOL);self.emit("COPY",r,a)
            for v in n.values[1:]:
                # True/false short-circuit explicitly, branch target patched.
                i=self.emit("BRANCH",r,-1,-1)
                begin=len(self.code);b,u=self.expr(v,env)
                if u!=BOOL:raise ValueError("Boolean operand")
                self.emit("COPY",r,b);end=len(self.code)
                self.fix(i,r,begin,end) if isinstance(n.op,ast.And) else self.fix(i,r,end,begin)
            return r,BOOL
        if isinstance(n,ast.Subscript) and isinstance(n.value,(ast.Tuple,ast.List)) and isinstance(n.slice,ast.Constant) and type(n.slice.value)==int:
            elts=n.value.elts
            if not 1<=len(elts)<=8 or not 0<=n.slice.value<len(elts):raise ValueError("finite literal index")
            vals=[self.expr(e,env) for e in elts]
            if len({v[1] for v in vals})!=1:raise ValueError("homogeneous literal")
            return vals[n.slice.value]
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and not n.keywords:
            if n.func.id not in self.func or n.func.id in self.calls:raise ValueError("unsupported call or recursion")
            params,out,body=self.func[n.func.id]
            if len(params)!=len(n.args):raise ValueError("call arity")
            scope={}
            for (name,t),arg in zip(params,n.args):
                r,u=self.expr(arg,env)
                if u!=t:raise ValueError("argument type")
                scope[name]=(r,u)
            self.calls.append(n.func.id)
            try:r,t=self.expr(body,scope)
            finally:self.calls.pop()
            if t!=out:raise ValueError("return type")
            return r,t
        raise ValueError("unsupported expression")
    def block(self,stmts,env,new_allowed):
        for st in stmts:
            if isinstance(st,ast.Assign) and len(st.targets)==1 and isinstance(st.targets[0],ast.Name):
                name=st.targets[0].id;a,t=self.expr(st.value,env)
                if name not in env:
                    if not new_allowed:raise ValueError("declare variable before branch/loop")
                    env[name]=(self.new(t),t)
                r,u=env[name]
                if t!=u:raise ValueError("assignment type")
                self.emit("COPY",r,a)
            elif isinstance(st,ast.If):
                a,t=self.expr(st.test,env)
                if t!=BOOL:raise ValueError("if requires Bool")
                i=self.emit("BRANCH",a,-1,-1);yes=len(self.code);self.block(st.body,dict(env),False)
                j=self.emit("JUMP",-1);no=len(self.code);self.block(st.orelse,dict(env),False);end=len(self.code)
                self.fix(i,a,yes,no);self.fix(j,end)
            elif isinstance(st,ast.While) and not st.orelse:
                start=len(self.code);a,t=self.expr(st.test,env)
                if t!=BOOL:raise ValueError("while requires Bool")
                i=self.emit("BRANCH",a,-1,-1);yes=len(self.code);self.block(st.body,dict(env),False);self.emit("JUMP",start)
                self.fix(i,a,yes,len(self.code))
            else:raise ValueError("unsupported statement")
    def compile(self,source):
        tree=parse(source);body=[]
        for st in tree.body:
            if isinstance(st,ast.FunctionDef):
                if st.decorator_list or st.args.posonlyargs or st.args.kwonlyargs or st.args.vararg or st.args.kwarg or st.args.defaults or len(st.body)!=1 or not isinstance(st.body[0],ast.Return) or st.body[0].value is None or st.name in self.func:raise ValueError("pure single-return function required")
                params=[(a.arg,annotation(a.annotation)) for a in st.args.args]
                if len({n for n,t in params})!=len(params):raise ValueError("duplicate params")
                self.func[st.name]=(params,annotation(st.returns),st.body[0].value)
            else:body.append(st)
        if not body or not isinstance(body[-1],ast.Return) or body[-1].value is None:raise ValueError("final return required")
        # Validate even unused functions against finite type rules.
        for name,(params,out,expr) in self.func.items():
            probe=Compiler();probe.func=self.func;probe.calls=[name];env={n:(probe.new(t),t) for n,t in params}
            _,t=probe.expr(expr,env)
            if t!=out:raise ValueError("function result type")
        env={};self.block(body[:-1],env,True);r,t=self.expr(body[-1].value,env);self.emit("RETURN",r)
        return Program(tuple(self.code),tuple(self.reg),t,hashlib.sha256(source.encode()).hexdigest())
def compile_program(source):return Compiler().compile(source)
