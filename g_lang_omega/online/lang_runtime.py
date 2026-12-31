"""Canonical G-LANG chat: local compiler commands, inherited retrieval-only online service."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import online
from ontology_runtime import OntologyChat
from native_semantics import reconstruct,G
from tensor_codec import verify_shapes
from lang_core import compile_source,run_source,grammar_text,capability_summary,prove_source
class LangChat(OntologyChat):
    last_program=None
    last_run=None
    def status(self):
        d=json.loads(super().status())
        d.update(LangVersion="1.0.0",runtime=str(ROOT/"lang_runtime.py"),compiler="bounded typed DSL, actual G transitions; host orchestration")
        return json.dumps(d,ensure_ascii=False)
    def handle(self,line):
        cmd,_,arg=line.strip().partition(" ")
        if cmd=="/lang" and not arg:return grammar_text()
        if cmd=="/language":return super().handle("/lang "+arg)
        if cmd=="/grammar":return grammar_text()
        if cmd in ("/compile","/run","/prove"):
            if not arg:return "Usage: "+cmd+" return 1+2 (multiline source as JSON string). /prove checks native/reference agreement only, not formal source proof."
            try:
                src=json.loads(arg) if arg.startswith('"') else arg
                if not isinstance(src,str):raise ValueError("source must be text")
                self.last_program=None;self.last_run=None
                self.last_program=compile_source(src)
                self.last_run=None
                if cmd in ("/run","/prove"):
                    self.last_run=(prove_source if cmd=="/prove" else run_source)(src,ROOT/"1317-Hz.sh",authorized=True,revoked=False,max_segments=128)
                    state=dict(self.last_run)
                    if "trace" in state:state.pop("trace")
                    if "native" in state:state["native"]={k:v for k,v in state["native"].items() if k!="trace"}
                    return json.dumps(state,ensure_ascii=False)
                return "COMPILED (not executed). /ir /tm show bounded representation; /run executes; /prove compares reference. "+json.dumps({k:v for k,v in self.last_program.items() if k not in ("tables","native_tables","transitions","ir","program")},ensure_ascii=False)[:6000]
            except (ValueError,TypeError,RuntimeError,OverflowError,RecursionError) as exc:
                return "G-LANG ERROR: "+str(exc)[:300]
        if cmd in ("/ir","/tm"):
            if self.last_program is None:return "Compile or run a source first."
            if cmd=="/ir":return json.dumps(self.last_program.get("ir",self.last_program),ensure_ascii=False)[:26000]
            tables=self.last_program["native_tables"]
            try:
                if not arg:return json.dumps({"table_counts":[len(t) for t in tables],"usage":"/tm TABLE_INDEX PAGE (zero-based, 100 rows/page)"})
                bits=arg.split()
                idx,page=int(bits[0]),int(bits[1]) if len(bits)==2 else 0
                if len(bits)>2 or not 0<=idx<len(tables) or not 0<=page*100<len(tables[idx]):raise ValueError()
                return json.dumps({"table":idx,"page":page,"total_rows":len(tables[idx]),"rows":tables[idx][page*100:(page+1)*100]})
            except (ValueError,IndexError):return "Invalid table or page; /tm lists tables."
        if cmd=="/trace":
            if self.last_run is None:return "UNAVAILABLE until /run"
            data=self.last_run.get("native",self.last_run)
            trace=data.get("trace",[])
            try:
                page=int(arg or "0")
                if page<0 or (trace and page*20>=len(trace)):raise ValueError()
                return json.dumps({"page":page,"segments":len(trace),"trace":trace[page*20:(page+1)*20]},ensure_ascii=False)
            except ValueError:return "Invalid trace page."
        if cmd=="/capabilities":return json.dumps(capability_summary(),ensure_ascii=False)
        if cmd=="/modules":return (ROOT/"lang_modules.json").read_text()
        if cmd=="/bootstrap":return "UNVERIFIED: self-hosting compiler unavailable. Trusted external Python bootstrap compiler; original G is immutable."
        if cmd=="/verify":
            d=json.loads(super().handle(line))
            d["lang_example"]=run_source("return 1+2",ROOT/"1317-Hz.sh")
            return json.dumps(d,ensure_ascii=False)[:26000]
        if cmd=="/version":return "G–LANG–Ω 1.0.0\n"+super().handle(line)
        if cmd=="/help":return super().handle(line)+"\n/lang /grammar /compile SOURCE /ir /tm /run SOURCE /trace /prove /bootstrap /modules /capabilities /language [edition] (existing /lang CODE retained)"
        return super().handle(line)
def main():
    verify_shapes(G)
    if sys.argv[1:]==["--selftest"]:
        online.selftest()
        assert reconstruct()
        r=run_source("return 1+2",ROOT/"1317-Hz.sh")
        assert r["result"]==3 and r["native_calls"]>0
        print("G-LANG-OMEGA 1.0.0 SELFTEST_OK",json.dumps({"result":r["result"],"native_calls":r["native_calls"]},ensure_ascii=False))
        return
    online.Chat=LangChat
    print("G–LANG–Ω 1.0.0｜/lang /run /compile /ir /tm",flush=True)
    online.main()
if __name__=="__main__":main()
