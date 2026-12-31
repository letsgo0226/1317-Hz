"""Abstract dimensionless scalar arithmetic for toy generated observations ONLY.
No biological, clinical or physical signal assumptions.
"""
from dataclasses import dataclass
from fractions import Fraction
MAX_OBSERVATIONS=256
MAX_ABS_INTEGER=1000

@dataclass(frozen=True)
class SyntheticRecord:
    value: int
    artifact: bool
    def __post_init__(self):
        if type(self.value)!=int or abs(self.value)>MAX_ABS_INTEGER or type(self.artifact)!=bool:
            raise ValueError("unsupported toy observation")

@dataclass(frozen=True)
class Estimate:
    count:int
    omitted:int
    mean:Fraction|None
    observed_spread:Fraction|None
    status:str

def synthetic(center:int, errors:tuple[int,...], artifacts:tuple[bool,...])->tuple[SyntheticRecord,...]:
    """Produce finite artificial numbers: x_i = center + errors[i].
    No randomness, measurement source or real-world semantics.
    """
    if type(center)!=int or abs(center)>MAX_ABS_INTEGER:raise ValueError("toy center")
    if type(errors)!=tuple or type(artifacts)!=tuple or len(errors)!=len(artifacts) or len(errors)>MAX_OBSERVATIONS:
        raise ValueError("invalid synthetic shape")
    if any(type(x)!=int or abs(x)>MAX_ABS_INTEGER for x in errors):raise ValueError("toy error")
    return tuple(SyntheticRecord(center+x,a) for x,a in zip(errors,artifacts))

def estimate(records:tuple[SyntheticRecord,...])->Estimate:
    if type(records)!=tuple or len(records)>MAX_OBSERVATIONS or any(type(r)!=SyntheticRecord for r in records):
        raise ValueError("unsupported toy record")
    retained=[r.value for r in records if not r.artifact]
    omitted=len(records)-len(retained)
    if not retained:return Estimate(0,omitted,None,None,"NO_ESTIMATE")
    mean=Fraction(sum(retained),len(retained))
    spread=max(abs(Fraction(x)-mean) for x in retained)
    # Descriptive maximum deviation only; not confidence, prediction or a bound on hidden values.
    return Estimate(len(retained),omitted,mean,spread,"SYNTHETIC_DESCRIPTIVE_ONLY")
