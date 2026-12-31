"""Bounded instruction-level continuation; actual native step count not exposed."""
from ..compiler.native_codegen import tables,dec,domain,OK,TRUE,FALSE,ERROR
from .native_executor import native
from .capability_gate import Capability
def execute(program,g,capability=Capability()):
    capability.check();all_tables=tables(program);tape=[0]*len(program.reg_types);pc=0;trace=[]
    # Each path uses at most 3 register-distance traversals and fixed read/write.
    bound=4*len(tape)+16
    for n in range(capability.max_segments):
        if not 0<=pc<len(program.instructions):raise ValueError("IR PC")
        ins=program.instructions[pc];rows=all_tables[pc]
        q,h,out,halt=native(g,tape,rows,bound)
        if not halt:raise ValueError("native segment incomplete")
        if q==ERROR:raise ValueError("arithmetic overflow or invalid native read")
        if q not in (OK,TRUE,FALSE) or h!=0 or len(out)!=len(tape) or [x[0] for x in out]!=list(range(len(tape))):raise ValueError("native continuation invariant")
        new=[x[1] for x in out]
        for i,s in enumerate(new):
            if type(s)!=int or s not in (0,*domain(program.reg_types[i])):raise ValueError("native type integrity")
        writes={ins.args[0]} if ins.op in ("WRITE","COPY","UNARY","BINARY","COMPARE") else set()
        if any(x!=y and i not in writes for i,(x,y) in enumerate(zip(tape,new))):raise ValueError("native write scope")
        tape=new;trace.append({"segment":n,"pc":pc,"op":ins.op,"q":q,"head":h,"table_rows":len(rows),"reserved_native_steps":bound})
        if ins.op=="RETURN":
            if q!=OK:raise ValueError("native return")
            return {"result":dec(tape[ins.args[0]],program.result_type),"type":program.result_type,"trace":trace,"native_calls":len(trace),"native_steps_upper_bound":bound*len(trace),"actual_native_steps":None,"generated_table_rows":sum(map(len,all_tables))}
        if ins.op=="BRANCH":
            if q not in (TRUE,FALSE):raise ValueError("native branch state")
            pc=ins.args[1] if q==TRUE else ins.args[2]
        elif ins.op=="JUMP":
            if q!=OK:raise ValueError("native jump")
            pc=ins.args[0]
        else:
            if q!=OK:raise ValueError("native instruction")
            pc+=1
    raise ValueError("segment budget exhausted")
