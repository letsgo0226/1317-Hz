"""G–PURE bounded host-only research operators; never external action."""
from fractions import Fraction
from hashlib import sha256
import json
from itertools import product

def require(ok, msg):
    if not ok: raise ValueError(msg)

def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def finite_orbit(mapping,start,budget):
    """A finite function table; no claim about arbitrary computability."""
    require(type(budget) is int and 0<=budget<=128,'budget')
    require(isinstance(mapping,list) and 1<=len(mapping)<=64 and all(type(y) is int and 0<=y<len(mapping) for y in mapping),'finite total function needed')
    require(type(start) is int and 0<=start<len(mapping),'start')
    trace=[start]; seen={start:0}
    for step in range(1,budget+1):
        nxt=mapping[trace[-1]]
        if nxt in seen:
            return {'status':'FIXED' if trace[-1]==nxt else 'CYCLE','trace':trace+[nxt],'period':step-seen[nxt],'steps':step}
        seen[nxt]=step;trace.append(nxt)
    return {'status':'BUDGET_EXHAUSTED','trace':trace,'steps':budget}

def recover_replica(expected, replicas):
    """In-memory content identity only, not network or mind continuation."""
    require(isinstance(expected,str) and len(expected)==64 and all(x in '0123456789abcdef' for x in expected),'digest')
    require(isinstance(replicas,list) and 1<=len(replicas)<=8 and len({x[0] for x in replicas})==len(replicas),'unique replica domains')
    good=[]
    for domain, payload in replicas:
        require(isinstance(domain,str) and 0<len(domain)<=64 and isinstance(payload,bytes) and len(payload)<=4096,'replica bound')
        if sha256(payload).hexdigest()==expected:good.append((domain,payload))
    if not good:return {'status':'NO_VALID_REPLICA','domains':[]}
    return {'status':'BYTES_RECOVERED','domains':[d for d,_ in good],'bytes_hex':good[0][1].hex()}

def synthetic_balance(opening, flows):
    """Integer synthetic units; no currency/settlement/payment connector."""
    require(type(opening) is int and 0<=opening<=10**6,'opening')
    require(isinstance(flows,list) and len(flows)<=64,'flow bound')
    require(all(isinstance(x,tuple) and len(x)==2 and all(type(v) is int and 0<=v<=10**6 for v in x) for x in flows),'flows')
    bal=opening; trace=[bal]
    for income,expenses in flows:
        nxt=bal+income-expenses
        if nxt<0:return {'status':'INSUFFICIENT_SYNTHETIC_RESERVE','trace':trace}
        bal=nxt;trace.append(bal)
    return {'status':'SIMULATED_ONLY','trace':trace,'net':bal-opening}

def optical_linear_model(matrix, vector):
    """Finite abstract rational matrix-vector arithmetic; not optical hardware."""
    require(isinstance(matrix,list) and 1<=len(matrix)<=8 and isinstance(vector,list) and 1<=len(vector)<=8,'dimension')
    def valid(x):return type(x) is int and -128<=x<=128
    require(all(valid(v) for v in vector) and all(isinstance(row,list) and len(row)==len(vector) and all(valid(v) for v in row) for row in matrix),'matrix entries')
    return [sum(Fraction(a)*Fraction(b) for a,b in zip(row,vector)) for row in matrix]

def infinity_sample(n):
    """R2(n), n R2(n), exact finite observation. No physical compute claim."""
    require(type(n) is int and -10**6<=n<=10**6,'finite integer range')
    q=Fraction(1,1+n*n); return q,n*q

def classify_upa(evidence, safety, ethical):
    """Only research admissibility tags, never health recommendation."""
    require(all(x is None or type(x) is bool for x in (evidence,safety,ethical)),'tri-state')
    if safety is False or ethical is False:return 'NOT_ADMISSIBLE'
    if evidence is not True or safety is not True or ethical is not True:return 'INSUFFICIENT_EVIDENCE'
    return 'RESEARCH_ONLY'  # even all positive flags cannot authorize human intervention
