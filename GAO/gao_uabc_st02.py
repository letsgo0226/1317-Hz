"""Bounded digital codec search and independently checked fact acquisition."""
import io,json,wave,subprocess
from pathlib import Path
from collections import Counter
G=Path(__file__).resolve().parents[1]/"1317-Hz.sh"
def choose(e):
    return next(n for n in range(1,2*e+2) if n>2*e)
def encode(data,n):
    out=io.BytesIO()
    with wave.open(out,"wb") as w:
        w.setparams((1,1,16000,0,"NONE","not compressed"))
        w.writeframes(bytes(x for b in data for x in [b]*n))
    return out.getvalue()
def decode(blob,n):
    with wave.open(io.BytesIO(blob),"rb") as w:
        if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,1,16000): raise ValueError("format")
        raw=w.readframes(w.getnframes())
    if len(raw)%n: raise ValueError("length")
    result=[]
    for i in range(0,len(raw),n):
        b,k=Counter(raw[i:i+n]).most_common(1)[0]
        if 2*k<=n: raise ValueError("no majority")
        result.append(b)
    return bytes(result)
def acquire(state,blob,n):
    a,b,c=json.loads(decode(blob,n))
    if any(type(x) is not int or x<0 for x in (a,b,c)) or a+b!=c: raise ValueError("false fact")
    return state|{(a,b):c}
def test():
    assert subprocess.check_output(["sh",str(G),"quine"])==G.read_bytes()
    assert subprocess.check_output(["sh",str(G),"omega"]).strip()==b"True"
    for e in range(8):
        n=choose(e)
        assert n==2*e+1
        data=bytes(range(256))
        wav=encode(data,n)
        damaged=bytearray(wav)
        for i in range(44,len(damaged),n):
            for j in range(e): damaged[i+j]^=255
        assert decode(bytes(damaged),n)==data
    n=choose(2)
    before={(1,1):2}
    after=acquire(before,encode(b"[17,25,42]",n),n)
    assert (17,25) not in before and after[(17,25)]==42 and after[(1,1)]==2
    try: acquire(before,encode(b"[17,25,43]",n),n)
    except ValueError: pass
    else: raise AssertionError("accepted false fact")
    print("UABC ST02: 8 codec searches, G identity, fact gain and false fact rejection passed")
if __name__=="__main__": test()
