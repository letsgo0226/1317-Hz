"""Finite coefficient serialization, not sampled analytic function evaluation."""
import json
from itertools import islice
from math import isqrt
from pathlib import Path
from gao_noise import protect, recover

def primes():
    yield 2
    n=3
    while True:
        if all(n%d for d in range(3,isqrt(n)+1,2)):
            yield n
        n+=2

def coefficients(data):
    bits=((b>>k)&1 for b in data for k in range(7,-1,-1))
    return [p if bit else p*p for bit,p in zip(bits,primes())]

def restore(cs):
    if not isinstance(cs,list) or len(cs)%8:
        raise ValueError("invalid coefficient length")
    out=bytearray()
    b=0
    for i,(c,p) in enumerate(zip(cs,primes())):
        if type(c) is not int or c not in (p,p*p):
            raise ValueError("invalid coefficient")
        b=(b<<1)|int(c==p)
        if i%8==7:
            out.append(b)
            b=0
    return bytes(out)

def encode(data):
    return protect(json.dumps(coefficients(data),separators=(",",":")).encode("ascii"))

def decode(blob):
    return restore(json.loads(recover(blob)))

def test():
    g=(Path(__file__).resolve().parents[1]/"1317-Hz.sh").read_bytes()
    for data in (b"",b"abc",bytes(range(256)),"宇宙之愛".encode(),g):
        assert restore(coefficients(data))==data
        assert decode(encode(data))==data
    assert list(islice(primes(),5))==[2,3,5,7,11]
    print("Prime coefficient WAV integration passed: 5 cases")

if __name__=="__main__":
    test()
