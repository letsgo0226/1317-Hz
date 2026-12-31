from dataclasses import dataclass
from enum import Enum
class Axis(str,Enum):
    S="S"; L="L"; M="M"; T="T"; W="W"; N="N"
class Evidence(str,Enum):
    UNVERIFIED="UNVERIFIED"; COMPUTATIONAL="COMPUTATIONAL"; LOCAL="LOCAL"; PUBLIC_RETRIEVAL="PUBLIC_RETRIEVAL"
DESCRIPTIONS={
    Axis.S:"Self: immutable bytes, hash, quine and verification",
    Axis.L:"Logic: bounded finite/native transitions",
    Axis.M:"Memory: local user-controlled SQLite, no automatic uploads",
    Axis.T:"Temporal: finite ordered checkpoint and replay",
    Axis.W:"World: authorized public HTTPS, actual probe status",
    Axis.N:"Natural language: Unicode input and attributed retrieval only"
}
@dataclass(frozen=True)
class Value:
    axis: Axis
    data: str
    evidence: Evidence=Evidence.UNVERIFIED
    def __post_init__(self):
        if type(self.axis)!=Axis or type(self.evidence)!=Evidence or type(self.data)!=str or len(self.data.encode())>65000:raise ValueError("invalid typed value")
def encode(v):
    if not isinstance(v,Value):raise ValueError("typed value")
    return (v.axis.value,v.data,v.evidence.value)
def decode(x):
    if type(x)!=tuple or len(x)!=3:raise ValueError("tuple")
    return Value(Axis(x[0]),x[1],Evidence(x[2]))
def project(v,axis):
    if v.axis!=axis:raise ValueError("cross-axis projection denied")
    return v.data
@dataclass(frozen=True)
class Product:
    values: tuple
    def __post_init__(self):
        if type(self.values)!=tuple or len(self.values)!=6 or [v.axis for v in self.values]!=list(Axis):raise ValueError("typed product order")
def AxisProjection(product,axis):
    if not isinstance(product,Product) or type(axis)!=Axis:raise ValueError("typed product")
    return product.values[list(Axis).index(axis)]
def AxisInjection(product,value):
    if not isinstance(product,Product) or not isinstance(value,Value):raise ValueError("typed injection")
    return Product(tuple(value if x.axis==value.axis else x for x in product.values))
def initial():
    return Product(tuple(Value(a,"NOT_EVALUATED") for a in Axis))
