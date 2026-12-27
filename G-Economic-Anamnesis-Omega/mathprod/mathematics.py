"""Exact, finite mathematical analogues. No financial settlement semantics."""
from fractions import Fraction as F
from math import factorial, log, pi

def prefix(values):
    out=[]; s=F(0)
    for x in values: s+=F(x);out.append(s)
    return tuple(out)

def difference(sums):
    prev=F(0);out=[]
    for s in sums:
        t=F(s);out.append(t-prev);prev=t
    return tuple(out)

def abel_summation(a,b):
    """Return direct sum and Abel summation-by-parts expression."""
    a,b=tuple(map(F,a)),tuple(map(F,b))
    if len(a)!=len(b):raise ValueError("length mismatch")
    if not a:return F(0),F(0)
    s=prefix(a)
    return sum((x*y for x,y in zip(a,b)),F(0)),s[-1]*b[-1]+sum((s[i]*(b[i]-b[i+1]) for i in range(len(a)-1)),F(0))

def poly_at(coeff,x):
    v=F(0)
    for c in reversed(coeff):v=v*F(x)+F(c)
    return v

def _mul(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,v in enumerate(a):
        for j,w in enumerate(b):out[i+j]+=v*w
    return out

def reconstruct_polynomial(points):
    """Lagrange interpolation over Q. Known degree bound < count required."""
    pts=[(F(x),F(y)) for x,y in points]
    if not pts:return ()
    if len(set(x for x,_ in pts))!=len(pts):raise ValueError("duplicate abscissa")
    out=[F(0)]*len(pts)
    for i,(xi,yi) in enumerate(pts):
        p=[F(1)];den=F(1)
        for j,(xj,_) in enumerate(pts):
            if i!=j:p=_mul(p,[-xj,F(1)]);den*=xi-xj
        for k,c in enumerate(p):out[k]+=yi*c/den
    return tuple(out)

def abel_alt(r):
    r=F(r)
    if not 0<=r<1:raise ValueError("requires 0<=r<1")
    return 1/(1+r)

def regularization_error(r):
    """|1/(1+r)-1/2| = (1-r)/(2(1+r)) <= (1-r)/2."""
    r=F(r);return abs(abel_alt(r)-F(1,2)),(1-r)/2

def divergent_positive(r):
    r=F(r)
    if not 0<=r<1:raise ValueError("requires 0<=r<1")
    return 1/(1-r)

def squared_norm(v):return sum((F(x)**2 for x in v),F(0))
def rotate(v):
    x,y=map(F,v);return ((3*x-4*y)/5,(4*x+3*y)/5)
def unrotate(v):
    x,y=map(F,v);return ((3*x+4*y)/5,(-4*x+3*y)/5)
def project(v):
    x,_=map(F,v);return (x,F(0))
def self_adjoint_a(v):
    x,y=map(F,v);return (2*x,3*y)
def dot(u,v):return sum((F(x)*F(y) for x,y in zip(u,v)),F(0))

def stirling_log_error(n):
    """Numerical comparison only, not proof or financial inference."""
    if type(n) is not int or not 1<=n<=1000:raise ValueError("1<=n<=1000")
    return log(factorial(n))-((n+0.5)*log(n)-n+0.5*log(2*pi))

def entropy(prob):
    """Shannon bits for finite probabilities; numerical logarithms."""
    p=tuple(map(F,prob))
    if any(x<0 for x in p) or sum(p)!=1:raise ValueError("not distribution")
    return -sum(float(x)*log(float(x),2) for x in p if x)

def affine_generating(b,r,z):
    """Prior ST10 F(b,r,z), for rational z != 1; series interpretation only |z|<1."""
    b,r,z=map(F,(b,r,z))
    if z==1:raise ValueError('pole')
    return b/(1-z)+r*z/(1-z)**2

def rate_recovery(b,r,z):
    b,r,z=map(F,(b,r,z))
    return (1-z)**2*affine_generating(b,r,z)

def normalized_residue(c,z):
    """Prior ST11: all c collapse to 1 as z -> 1 from below."""
    c,z=map(F,(c,z))
    if z==1:raise ValueError('pole')
    return (1-z)*(1/(1-z)+c)

def spectral_diagonal(lambdas,v):
    """A finite real diagonal operator. No Riemann spectrum claim."""
    if len(lambdas)!=len(v):raise ValueError('dimension mismatch')
    return tuple(F(a)*F(x) for a,x in zip(lambdas,v))
