"""Actual native finite parser/interpreter of NOT* (0|1) EOS; not a self-hosting compiler."""
import json
# Alphabet: blank0, bit0=1, bit1=2, NOT=3, EOS=4. States q0/1 parity, q2/3 value, 10/11 accept, 12 reject.
# Parse and evaluate the input without computing its parity on the host.
TABLE=[]
for parity in (0,1):
    TABLE.extend([[parity,3,1-parity,3,1],
                  [parity,1,2+parity,1,1],[parity,2,3-parity,2,1]])
    for symbol in (0,4):TABLE.append([parity,symbol,12,symbol,0])
for q in (2,3):
    TABLE.append([q,4,10+(q-2),4,0])
    for symbol in (0,1,2,3):TABLE.append([q,symbol,12,symbol,0])
def run_tokens(tokens,invoke):
    if not isinstance(tokens,list) or len(tokens)>64 or any(type(x) is not int or not 1<=x<=4 for x in tokens):raise ValueError("Invalid token symbols")
    if not tokens or 4 in tokens:raise ValueError("Host framing: no internal EOS")
    data=[0,0,tokens+[4],TABLE,len(tokens)+2]
    q,h,t,halt=json.loads(invoke("run",json.dumps(data,separators=(",",":"))))
    if halt is not True or q not in (10,11,12):raise ValueError("Native result invalid")
    return {"accepted":q in (10,11),"value":q==11 if q in (10,11) else None,"state":q,"head":h,"transition_count":len(TABLE),"execution":"NATIVE_G_FINITE_PARSER_INTERPRETER","steps_bound":len(tokens)+2}
def lex(text):
    if len(text)>256:raise ValueError("Lexer bound")
    toks=text.split()
    mapping={"not":3,"0":1,"1":2}
    if not toks or any(x not in mapping for x in toks):raise ValueError("Use not ... 0|1")
    return [mapping[x] for x in toks]
def bootstrap_report():
    return {"B0":"VERIFIED immutable G quine/codec","B1":"COMPUTATIONALLY_TESTED inherited host G-LANG compiler","B2":"COMPUTATIONALLY_TESTED native NOT* bit EOS parser/interpreter; host lexer",
    "B3":"PARTIAL; host compiler emits native bounded tables, native compiler itself UNAVAILABLE","B4":"UNVERIFIED; self-hosting compiler unavailable","B5":"UNVERIFIED","B6":"RESEARCH_ONLY; independently tested release extension, not autonomous self-modification"}

def increment(bits,invoke):
    # LSB first; 1 encodes bit0, 2 bit1. Native carry propagation.
    if not isinstance(bits,str) or not 1<=len(bits)<=4095 or not set(bits)<=set("01"):raise ValueError("1–4095 binary bits")
    tape=[1+int(c) for c in reversed(bits)]
    table=[[0,2,0,1,1],[0,1,10,2,0],[0,0,10,2,0]]
    q,h,t,halt=json.loads(invoke("run",json.dumps([0,0,tape,table,len(tape)+1],separators=(",",":"))))
    if q!=10 or halt is not True:raise ValueError("native increment did not halt")
    out=dict(t)
    if set(out)!=set(range(len(out))) or not all(v in (1,2) for v in out.values()):raise ValueError("invalid native tape")
    return {"bits":"".join(str(out[k]-1) for k in reversed(range(len(out)))),"input_bits":len(bits),"steps_bound":len(tape)+1,"transition_count":3,"execution":"NATIVE_G_BINARY_INCREMENT"}
