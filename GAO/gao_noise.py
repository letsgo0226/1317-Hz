"""Digital sample substitution model only; no acoustic or neural claims."""
import hashlib
import io
import random
import wave
from collections import Counter
from gao_wav import encode, RATE, REPEAT

def protect(data):
    return encode(b"GAO1" + len(data).to_bytes(8,"big") + hashlib.sha256(data).digest() + data)

def recover(blob):
    with wave.open(io.BytesIO(blob),"rb") as w:
        if (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getcomptype()) != (1,1,RATE,"NONE"):
            raise ValueError("format")
        n=w.getnframes()
        samples=w.readframes(n)
    if len(samples)!=n or n%REPEAT:
        raise ValueError("length")
    out=bytearray()
    for i in range(0,n,REPEAT):
        b,count=Counter(samples[i:i+REPEAT]).most_common(1)[0]
        if count<=REPEAT//2:
            raise ValueError("no strict majority")
        out.append(b)
    data=bytes(out[44:])
    if out[:4]!=b"GAO1" or len(out)<44 or int.from_bytes(out[4:12],"big")!=len(data) or out[12:44]!=hashlib.sha256(data).digest():
        raise ValueError("frame integrity")
    return data

def corrupt(blob,k,seed):
    with wave.open(io.BytesIO(blob),"rb") as w:
        params=w.getparams()
        samples=bytearray(w.readframes(w.getnframes()))
    rng=random.Random(seed)
    for i in range(0,len(samples),REPEAT):
        for j in rng.sample(range(REPEAT),k):
            samples[i+j]=(samples[i+j]+rng.randrange(1,256))%256
    out=io.BytesIO()
    with wave.open(out,"wb") as w:
        w.setparams(params)
        w.writeframes(samples)
    return out.getvalue()

def test():
    from pathlib import Path
    g=(Path(__file__).resolve().parents[1]/"1317-Hz.sh").read_bytes()
    cases=[b"",bytes(range(256)),g,"宇宙之愛".encode()]
    for data in cases:
        for k in range(8):
            assert recover(corrupt(protect(data),k,1317+k))==data
    for k in (8,16):
        try:
            recover(corrupt(protect(g),k,1317))
        except ValueError:
            pass
        else:
            raise AssertionError("expected rejection")
    print("Noise tests passed: 32 recovery cases, 2 rejection cases")

if __name__=="__main__":
    test()
