"""Extension of AXIS; one canonical launcher and no extra network call on startup."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import online
from dialogue_engine import AxisChat
from native_semantics import SPEC,reconstruct,G
from ontology_model import model,verify
from tensor_codec import verify_shapes
from information_provenance import provenance,COMPONENTS
class OntologyChat(AxisChat):
    def status(self):
        d=json.loads(super().status());d['OntologyVersion']='1.0.0';d['runtime']=str(ROOT/'ontology_runtime.py');return json.dumps(d,ensure_ascii=False)
    def handle(self,line):
        cmd,_,arg=line.strip().partition(" ")
        if cmd=="/ontology":return json.dumps(model(),ensure_ascii=False)
        if cmd=="/origin":return json.dumps({"native":SPEC,"external":"host shell, Python, memory, network and dialogue; not intrinsic G"},ensure_ascii=False)
        if cmd=="/tensor":return json.dumps(verify_shapes(G))
        if cmd=="/provenance":return json.dumps({"axes":provenance(),"components":COMPONENTS})
        if cmd=="/verify":
            d=verify()
            if hasattr(self,"cfg"):d["network_status"]=self.axis_status(__import__("axis_registry").Axis.W)
            return json.dumps(d)
        if cmd=="/version":return "G–ONTOLOGY–Ω 1.0.0\n"+super().handle(line)
        if cmd=="/help":return super().handle(line)+"\n/ontology /origin /tensor /provenance /verify"
        return super().handle(line)
def main():
    verify_shapes(G)
    if sys.argv[1:]==["--selftest"]:
        online.selftest()
        assert reconstruct()
        print("G-ONTOLOGY-OMEGA 1.0.0 SELFTEST_OK")
        return
    online.Chat=OntologyChat
    print("G–ONTOLOGY–Ω 1.0.0｜/ontology /origin /tensor /provenance /verify",flush=True)
    online.main()
if __name__=="__main__":main()
