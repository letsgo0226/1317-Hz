"""Canonical prior runtime plus explicit local six-axis introspection."""
import json
from pathlib import Path
from tensor_codec import verify_shapes,SHA
from axis_registry import Axis,DESCRIPTIONS
from cross_axis_operators import OPERATORS
from memory_interface import checkpoint,restore
import network_interface
import online
ROOT=Path(__file__).resolve().parent
class AxisChat(online.Chat):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.axis="S";self.stage=0
    def status(self):
        d=json.loads(super().status());d["AxisVersion"]="1.0.0";d["runtime"]=str(ROOT/"axis_runtime.py");d["current_axis"]=self.axis if hasattr(self,"axis") else "S"
        return json.dumps(d,ensure_ascii=False)
    def axis_status(self,a):
        d={"axis":a.value,"meaning":DESCRIPTIONS[a]}
        if a==Axis.S:
            online.base.verify_core();d["core"]=verify_shapes(ROOT/"1317-Hz.sh");d["quine"]="VERIFIED"
        elif a==Axis.L:
            out=json.loads(online.base.native_run("[0,0,[1],[[0,1,1,2,1]],1]"))
            if out!=[1,1,[[0,2]],True]:raise ValueError("native tiny check")
            d["native_check"]="PASS";d["scope"]="bounded /run native G; no arbitrary host execution"
        elif a==Axis.M:
            d["status"]="READY" if isinstance(self.memory,online.Memory) else "SYNTHETIC"
            d["legacy_lookup"]=self.cfg.get("legacy",True)
            if isinstance(self.memory,online.Memory):d["canonical_note_count"]=self.memory.db.execute("SELECT count(*) FROM notes").fetchone()[0]
        elif a==Axis.T:
            p=online.STATE/"axis-checkpoint.json"
            if not p.exists() and not p.is_symlink():d["checkpoint"]="ABSENT"
            else:
                try:d["checkpoint"]="INTEGRITY_CHECKED";d["metadata"]=restore(p)
                except (ValueError,OSError,KeyError):d["checkpoint"]="INVALID"
        elif a==Axis.W:d["world"]=network_interface.status(self)
        elif a==Axis.N:d.update({"engine":"Unicode attributed retrieval-only","lang":self.lang,"scope":"not general language intelligence"})
        return d
    def handle(self,line):
        cmd,_,arg=line.strip().partition(" ");arg=arg.strip()
        if cmd=="/axis":
            if not arg:return json.dumps({"axis":self.axis,"axes":{a.value:self.axis_status(a) for a in Axis},"functional_product":"S×L×M×T×W×N","operators":list(OPERATORS),"operator_scope":"typed candidate retags only; no automatic external action"},ensure_ascii=False)
            a=Axis(arg.upper());self.axis=a.value
            if self.stage>=100000:raise ValueError("axis stage budget")
            self.stage+=1
            d=self.axis_status(a);d["stage"]=self.stage
            return json.dumps(d,ensure_ascii=False)
        if cmd=="/checkpoint":
            return "Checkpoint saved SHA256="+checkpoint(online.STATE/"axis-checkpoint.json",self.stage,self.axis)
        if cmd=="/resume":
            d=restore(online.STATE/"axis-checkpoint.json");self.stage=d["stage"];self.axis=d["axis"]
            return "Checkpoint restored stage="+str(self.stage)+" axis="+self.axis
        if cmd=="/version":return "G–AXIS–Ω 1.0.0 / G–ONLINE–Ω 2.0.0\n"+super().handle(line)
        if cmd=="/help":return super().handle(line)+"\n/axis [S|L|M|T|W|N] /checkpoint /resume"
        return super().handle(line)
