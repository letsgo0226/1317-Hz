"""Flat deployment API; source is always text data, never arbitrary code."""
from .compiler.compiler import compile_program
from .compiler.native_codegen import tables
from .runtime.segmented_executor import execute
from .runtime.capability_gate import Capability
from .runtime.reference import Reference
import hashlib,json
GRAMMAR="Final return; Int[-4,4], Bool; assignment, if/else, while, + - *, comparisons, not/and/or, pure typed single-return nonrecursive functions, homogeneous tuple/list literal fixed index."
def grammar_text():return GRAMMAR
def capability_summary():
    return {"source_bytes":4096,"AST_nodes":256,"registers":48,"IR_instructions":128,"native_rules_per_segment":4096,"segments":128,"network":False,"filesystem_from_source":False,"arbitrary_execution":False,"recursive_functions":False,"self_hosted_compiler":False,"types":["Bool","Int[-4,4]"]}
def compile_source(source):
    p=compile_program(source);ts=tables(p)
    return {"source_sha256":p.source_sha256,"result_type":p.result_type,"register_types":list(p.reg_types),"ir":[{"op":x.op,"args":list(x.args)} for x in p.instructions],"native_tables":list(ts),"table_rows":sum(map(len,ts)),"capabilities":capability_summary()}
def run_source(source,core_path,authorized=True,revoked=False,max_segments=128):
    cap=Capability(authorized,revoked,max_segments);cap.check()
    p=compile_program(source);result=execute(p,core_path,cap)
    result["source_sha256"]=p.source_sha256
    result["status"]="COMPUTATIONALLY_TESTED_NATIVE_RESULT"
    return result
def reference_source(source):
    compile_program(source)
    return Reference(source).run()
def prove_source(source,core_path,authorized=True,revoked=False,max_segments=128):
    n=run_source(source,core_path,authorized,revoked,max_segments);r=reference_source(source)
    if type(n["result"])!=type(r) or n["result"]!=r:raise ValueError("reference/native mismatch")
    return {"status":"COMPUTATIONAL_AGREEMENT_NOT_FORMAL_SOURCE_PROOF","reference":r,"native":n}
