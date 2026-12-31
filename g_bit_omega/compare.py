"""Actual offline bounded measurements. Python allocation peak only (not RSS/child)."""
import hashlib,json,subprocess,time,tracemalloc,ast
from pathlib import Path
from bit_encoder import encode
from bit_decoder import decode
from segmented_runner import scan,emit_from_blank
from translator import generate,verify_g,G,ROOT,PINNED_HASHES,TEMPLATE
S=lambda f:(ROOT/f).stat().st_size
b=verify_g();bits=encode(b)
ad=S("native_adapter.py")
a=ROOT.parent/"g_akasha_online"
def pinned():
    data={name:(G if name=="1317-Hz.sh" else a/name).read_bytes() for name in PINNED_HASHES}
    assert all(hashlib.sha256(data[n]).hexdigest()==h for n,h in PINNED_HASHES.items())
    return data["G-chat.py"]
def grammar():
    d=TEMPLATE.format(hashes=repr(PINNED_HASHES)).encode();ast.parse(d);return d
def finite():
    # Explicit local finite-state identity over two symbols.
    state=0; out=[]
    for c in bits:
        state,c={(0,"0"):(0,"0"),(0,"1"):(0,"1")}[state,c];out.append(c)
    return decode("".join(out))
def quine():
    return subprocess.check_output(["sh",str(G),"quine"])
def hybrid():
    d=generate();pinned();return d
emission=emit_from_blank(encode(grammar()),G)
strategies=[
    ("A","DirectBitwiseTranslation",lambda:decode(bits),b,S("bit_encoder.py")+S("bit_decoder.py"),0,0,"Exact original source recovery"),
    ("B","FiniteStateTransduction",finite,b,None,None,0,"Two-symbol finite identity scan"),
    ("C","GrammarBasedGeneration",grammar,grammar(),S("translator.py"),0,0,"Explicit external grammar/template emits valid launcher"),
    ("D","NativeTuringMachineGeneration",generate,grammar(),S("translator.py")+S("bit_encoder.py")+S("bit_decoder.py"),emission["serialized_rule_bytes"],S("segmented_runner.py")+ad,"G.run emits generated launcher from blank tape using explicit per-bit rules; no discovery of program"),
    ("E","SelfReferentialGeneration",quine,b,0,0,0,"Actual G quine"),
    ("F","VerifiedOnlineLoading",pinned,pinned(),None,0,0,"Offline hash verification of pinned online retrieval interface; network download not exercised"),
    ("G","HybridGeneration",hybrid,grammar(),S("translator.py")+S("bit_encoder.py")+S("bit_decoder.py"),emission["serialized_rule_bytes"],S("segmented_runner.py")+ad,"Native blank-tape emission + explicit grammar + locally verified retrieval dependencies"),
]
rows=[]
for k,name,fn,expected,tb,table,adapter,cap in strategies:
    tracemalloc.start();t=time.perf_counter(); result=fn(); elapsed=time.perf_counter()-t
    _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    assert result==expected
    rows.append(dict(Strategy=k,Name=name,SourceBytes=len(b),TranslatorBytes=tb,TransitionTableBytes=table,RuntimeAdapterBytes=adapter,GeneratedProgramBytes=len(result),ExternalDownloadBytes=0,ExternalModelBytes=0,ExecutionTime=elapsed,PeakMemory=peak,VerifiedCapabilities=cap))
print(json.dumps({"metrics_scope":"One local offline run; peak Python tracemalloc bytes, excluding child processes and RSS. Null denotes unallocated shared implementation/rules size. F is local verification analogue only, not online loading test. SourceBytes counts immutable G, generated output may be a reconstructed source or launcher or existing adapter depending on strategy.","strategies":rows,"measured_candidate_local_description_bytes":len(b)+S("translator.py")+S("translator.tm.json")+S("segmented_runner.py")+ad+S("bit_encoder.py")+S("bit_decoder.py"),"native_emission_calls":emission["calls"],"native_emission_serialized_rule_bytes":emission["serialized_rule_bytes"],"full_online_system_2048":"UNVERIFIED","target_bytes":2048,"GBUGC":"UNPROVEN","AFCC":"UNPROVEN"},indent=2))
