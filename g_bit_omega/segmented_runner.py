"""Specialized right-going identity transducer, not arbitrary TM continuation."""
import json,sys
from pathlib import Path
from native_adapter import State, advance, validate_rules
ROOT=Path(__file__).resolve().parent
TABLE=json.loads((ROOT/"translator.tm.json").read_text())
RULES=TABLE["transitions"]
EXPECTED=[[0,1,0,1,1],[0,2,0,2,1]]
def scan(bits,g,window=4096):
    if type(bits)!=str or len(bits)>1000000 or set(bits)-{"0","1"}:
        raise ValueError("invalid or excessive bits")
    if type(window)!=int or not 1<=window<=4096: raise ValueError("window")
    if (len(bits)+window-1)//window>256: raise ValueError("native call budget")
    if RULES!=EXPECTED: raise ValueError("unsupported rule table")
    validate_rules(RULES)
    sparse=[]; q=h=calls=0
    for start in range(0,len(bits),window):
        block=bits[start:start+window]
        if h!=start: raise AssertionError("continuation cursor")
        state=State(q,h,tuple((start+i,int(b)+1) for i,b in enumerate(block)))
        progress=advance(g,state,RULES,len(block),chunk=window)
        out=progress.state
        if progress.status!="HALTED" or out.h!=start+len(block) or out.q!=0 or out.tape!=state.tape or progress.calls!=1:
            raise AssertionError("native segment mismatch")
        # Virtual window blank is not global halt until no remaining data.
        sparse.extend(out.tape);q,h=out.q,out.h;calls+=progress.calls
    # Empty input is also checked by native G.
    if not bits:
        p=advance(g,State(0,0,()),RULES,0)
        if p.status!="HALTED" or p.state!=State(0,0,()): raise AssertionError("empty scan")
        calls+=p.calls
    return {"q":q,"head":h,"tape":sparse,"halted":True,"calls":calls,
            "bits":"".join(str(v-1) for _,v in sparse)}

def emit_from_blank(bits,g,window=1024):
    """Emit externally specified bit rules on empty native tape, bounded blocks.
    Each block is a distinct native call; local head 0 is rebased globally.
    This is a restricted streaming emitter, not general TM composition.
    """
    from native_adapter import native
    if type(bits)!=str or len(bits)>1000000 or set(bits)-{"0","1"}:
        raise ValueError("invalid bits")
    if type(window)!=int or not 1<=window<=1024: raise ValueError("window")
    if (len(bits)+window-1)//window>256: raise ValueError("native call budget")
    sparse=[]; calls=serialized=0; q=h=0
    for off in range(0,len(bits),window):
        b=bits[off:off+window]
        if q!=off or h!=off: raise AssertionError("emission continuation")
        rules=[[off+i,0,off+i+1,int(x)+1,1] for i,x in enumerate(b)]
        validate_rules(rules)
        serialized+=len(json.dumps(rules,separators=(",",":")).encode())
        nq,nh,tape,halt=native(g,q,0,[],rules,len(b))
        expected=[[i,int(x)+1] for i,x in enumerate(b)]
        if (nq,nh,tape,halt)!=(off+len(b),len(b),expected,True):
            raise AssertionError("emission mismatch")
        sparse.extend((off+i,v) for i,v in tape)
        q,h=nq,off+nh;calls+=1
    return {"q":q,"head":h,"tape":sparse,"halted":True,"calls":calls,
            "serialized_rule_bytes":serialized,"bits":"".join(str(v-1) for _,v in sparse)}
