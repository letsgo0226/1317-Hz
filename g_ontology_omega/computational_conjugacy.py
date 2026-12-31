"""Finite identity-scan on 10536 bits; all shapes preserve the single logical rank."""
from __future__ import annotations
from dataclasses import dataclass
from coordinate_transformer import index,coordinate,SHAPES
from tensor_codec import encode,reshape,flatten,verified_core
from native_semantics import G,run
N=10536
@dataclass(frozen=True)
class State:
    shape:tuple
    cursor:tuple|None
    tape:tuple
    remaining:int
    def __post_init__(self):
        if self.shape not in SHAPES or type(self.remaining) is not int or self.remaining<0:raise ValueError("invalid state")
        if self.cursor is not None:index(self.shape,self.cursor)
def transport(s,target):
    if target not in SHAPES:raise ValueError("shape")
    return State(target,None if s.cursor is None else coordinate(target,index(s.shape,s.cursor)),reshape(flatten(s.tape,s.shape),target),s.remaining)
def step(s):
    if not s.remaining or s.cursor is None:return s
    rank=index(s.shape,s.cursor)
    return State(s.shape,None if rank==N-1 else coordinate(s.shape,rank+1),s.tape,s.remaining-1)
def output(s):return flatten(s.tape,s.shape)
def terminated(s):return s.cursor is None or s.remaining==0
def native_examples():
    # Native sparse tape can only accept <=4096 initial cells: compare selected short identity scans.
    # Native halt = no applicable rule; host budget exhaustion is distinct.
    rules=[[0,1,0,1,1],[0,2,0,2,1]]
    for tape in ([1],[2,1,2],[1,1,2,2]):
        for n in (0,1,len(tape),len(tape)+1):
            q,h,pairs,halt=run(0,0,tape,rules,n)
            assert q==0 and h==min(n,len(tape)) and halt==(n>=len(tape))
            assert dict(pairs)==dict(enumerate(tape))
    return 12
