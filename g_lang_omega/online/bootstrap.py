"""Deterministic local initialization and actual bounded native G scan."""
from pathlib import Path
from tensor_codec import verify_shapes,verified_core,encode
from axis_registry import initial,encode as axis_encode
from cross_axis_operators import OPERATORS
import json,subprocess
ROOT=Path(__file__).resolve().parent
def native_scan(g,window=4096):
    if type(window)!=int or not 1<=window<=4096:raise ValueError("window")
    bits=encode(verified_core(g))
    if (len(bits)+window-1)//window>256:raise ValueError("native call budget")
    table=json.loads((ROOT/"bootstrap.tm.json").read_text())["rules"]
    if table!=[[0,1,0,1,1],[0,2,0,2,1]]:raise ValueError("table")
    q=h=calls=0;sparse=[]
    for off in range(0,len(bits),window):
        verified_core(g)
        if h!=off:raise AssertionError("host cursor")
        block=[b+1 for b in bits[off:off+window]]
        raw=subprocess.check_output(["sh",str(g),"run",json.dumps([q,0,block,table,len(block)],separators=(",",":"))],timeout=15)
        nq,nh,t,halt=json.loads(raw)
        if nq!=q or nh!=len(block) or t!=[[i,x] for i,x in enumerate(block)] or halt is not True:raise ValueError("native scan mismatch")
        q=nq;h=off+nh;sparse.extend((off+i,v) for i,v in t);calls+=1
    if h!=len(bits) or tuple(v-1 for _,v in sparse)!=bits:raise AssertionError("segmented continuation")
    return {"q":q,"global_head":h,"calls":calls,"cells":len(sparse),"window":window}
def main():
    print(json.dumps({"core":verify_shapes(ROOT/"1317-Hz.sh"),"functional":list(map(axis_encode,initial().values)),"candidate_operators":list(OPERATORS),"native":native_scan(ROOT/"1317-Hz.sh")},ensure_ascii=False))
if __name__=="__main__":main()
