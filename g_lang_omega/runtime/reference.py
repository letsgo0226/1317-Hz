"""Independent AST interpreter for the accepted grammar, no IR or native table."""
import ast
from ..compiler.parser import parse
from ..compiler.type_checker import type_value
class Reference:
    def __init__(self,source,limit=2048):
        self.tree=parse(source);self.fuel=limit;self.func={}
    def tick(self):
        self.fuel-=1
        if self.fuel<0:raise ValueError("reference budget exhausted")
    def checked(self,v):type_value(v);return v
    def expr(self,n,env):
        self.tick()
        if isinstance(n,ast.Constant):return self.checked(n.value)
        if isinstance(n,ast.Name):return env[n.id]
        if isinstance(n,ast.UnaryOp):
            x=self.expr(n.operand,env)
            return self.checked(not x if isinstance(n.op,ast.Not) else -x)
        if isinstance(n,ast.BinOp):
            x=self.expr(n.left,env);y=self.expr(n.right,env)
            if isinstance(n.op,ast.Add):return self.checked(x+y)
            if isinstance(n.op,ast.Sub):return self.checked(x-y)
            if isinstance(n.op,ast.Mult):return self.checked(x*y)
        if isinstance(n,ast.Compare):
            x=self.expr(n.left,env);y=self.expr(n.comparators[0],env);o=n.ops[0]
            if isinstance(o,ast.Eq):return x==y
            if isinstance(o,ast.NotEq):return x!=y
            if isinstance(o,ast.Lt):return x<y
            if isinstance(o,ast.LtE):return x<=y
            if isinstance(o,ast.Gt):return x>y
            if isinstance(o,ast.GtE):return x>=y
        if isinstance(n,ast.BoolOp):
            for z in n.values:
                v=self.expr(z,env)
                if isinstance(n.op,ast.And) and not v:return False
                if isinstance(n.op,ast.Or) and v:return True
            return v
        if isinstance(n,ast.Subscript):
            values=[self.expr(z,env) for z in n.value.elts];return values[n.slice.value]
        if isinstance(n,ast.Call):
            f=self.func[n.func.id];args=[self.expr(z,env) for z in n.args]
            return self.expr(f.body[0].value,{a.arg:v for a,v in zip(f.args.args,args)})
        raise ValueError("reference unsupported expression")
    def block(self,body,env):
        for n in body:
            self.tick()
            if isinstance(n,ast.Assign):env[n.targets[0].id]=self.expr(n.value,env)
            elif isinstance(n,ast.If):self.block(n.body if self.expr(n.test,env) else n.orelse,env)
            elif isinstance(n,ast.While):
                while self.expr(n.test,env):self.tick();self.block(n.body,env)
            else:raise ValueError("reference unsupported statement")
    def run(self):
        body=[]
        for n in self.tree.body:
            if isinstance(n,ast.FunctionDef):self.func[n.name]=n
            else:body.append(n)
        env={};self.block(body[:-1],env);return self.expr(body[-1].value,env)
