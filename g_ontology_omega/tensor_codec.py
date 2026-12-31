"""Exact reversible rank/shape, never extra information."""
import hashlib, math
from pathlib import Path
SHA="94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a"
SHAPES=((10536,),(24,439),(8,3,439),(2,2,2,3,439))
def encode(data):
    if type(data)!=bytes:raise TypeError("bytes")
    return tuple(int(b) for x in data for b in f"{x:08b}")
def decode(bits):
    if len(bits)%8 or any(type(x)!=int or x not in (0,1) for x in bits):raise ValueError("whole binary bytes")
    return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
def reshape(bits,shape):
    if shape not in SHAPES or len(bits)!=math.prod(shape) or any(type(x)!=int or x not in (0,1) for x in bits):raise ValueError("shape or bits")
    def nest(offset,dims):
        if len(dims)==1:return tuple(bits[offset:offset+dims[0]])
        step=math.prod(dims[1:]);return tuple(nest(offset+i*step,dims[1:]) for i in range(dims[0]))
    return nest(0,shape)
def flatten(tensor,shape):
    if shape not in SHAPES:raise ValueError("shape")
    def walk(t,d):
        if type(t)!=tuple or len(t)!=d[0]:raise ValueError("ragged tensor")
        if len(d)==1:
            if any(type(x)!=int or x not in (0,1) for x in t):raise ValueError("invalid bit")
            return t
        return tuple(b for x in t for b in walk(x,d[1:]))
    return walk(tensor,shape)
def verified_core(path):
    b=Path(path).read_bytes()
    if len(b)!=1317 or hashlib.sha256(b).hexdigest()!=SHA:raise ValueError("G identity")
    return b
def verify_shapes(path):
    b=verified_core(path);bits=encode(b)
    for shape in SHAPES:
        if decode(flatten(reshape(bits,shape),shape))!=b:raise AssertionError("roundtrip")
    return {"bytes":len(b),"bits":len(bits),"SHA256":SHA,"shapes":SHAPES}
