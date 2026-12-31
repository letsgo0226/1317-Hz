"""Offline synthetic cost model. All money exact rational USD cents, not billing."""
from fractions import Fraction
from dataclasses import dataclass
CATEGORIES=("computing","model","storage","network","security","maintenance","legal","research")
def nonnegative(x):
    if type(x) not in (int,Fraction) or x<0:raise ValueError("nonnegative exact value required")
    return Fraction(x)
@dataclass(frozen=True)
class Cost:
    fixed:dict
    per_free:dict
    per_paid:dict
    def __post_init__(self):
        for d in (self.fixed,self.per_free,self.per_paid):
            if type(d)!=dict or set(d)!=set(CATEGORIES):raise ValueError("full cost categories required")
            for v in d.values():nonnegative(v)
    def fixed_total(self):return sum(map(nonnegative,self.fixed.values()))
    def free_unit(self):return sum(map(nonnegative,self.per_free.values()))
    def paid_unit(self):return sum(map(nonnegative,self.per_paid.values()))
    def cost(self,free,paid):
        if any(type(n)!=int or n<0 for n in (free,paid)):raise ValueError("unit count")
        return self.fixed_total()+free*self.free_unit()+paid*self.paid_unit()
