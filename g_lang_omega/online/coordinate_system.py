"""Zero-based row-major coordinate bijections."""
import math
from tensor_codec import SHAPES
def index(shape,coord):
    if shape not in SHAPES or type(coord)!=tuple or len(coord)!=len(shape):raise ValueError("shape or rank")
    i=0
    for n,c in zip(shape,coord):
        if type(c)!=int or not 0<=c<n:raise ValueError("coordinate bound")
        i=i*n+c
    return i
def coordinate(shape,i):
    if shape not in SHAPES or type(i)!=int or not 0<=i<math.prod(shape):raise ValueError("index bound")
    out=[]
    for n in reversed(shape):
        i,r=divmod(i,n);out.append(r)
    return tuple(reversed(out))
def project(tensor,shape,coord):
    index(shape,coord)
    x=tensor
    for c in coord:x=x[c]
    if type(x)!=int or x not in (0,1):raise ValueError("invalid tensor value")
    return x
def transfer(source,target,coord):
    return coordinate(target,index(source,coord))
