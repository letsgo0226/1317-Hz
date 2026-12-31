"""Offline demonstrations of why raw native execution is not external permission."""
import json
from safety_gate import raw_native,evaluate,EXPECTED
from signal_model import synthetic,estimate
a=raw_native((1,1,1,1),6)
# Default unwritten cells are 0; raw G may accept absent negative-requirement bits.
assert a[0]==6 and a[-1] is True
assert evaluate((1,1,1,1),6)["finite_computation_accepted"] is False
b=raw_native(EXPECTED+(1,),6)
# Extra input is not consumed by the six-transition predicate.
assert b[0]==6 and b[-1] is True
assert evaluate(EXPECTED+(1,),6)["finite_computation_accepted"] is False
# A zero descriptive spread does not establish the hidden toy center.
r1=synthetic(0,(5,5),(False,False));r2=synthetic(4,(1,1),(False,False))
assert r1==r2 and estimate(r1).observed_spread==0
print(json.dumps({"raw_default_blank_accept":True,"strict_default_blank_rejected":True,"raw_ignored_tail_accept":True,
    "strict_tail_rejected":True,"identical_synthetic_records_from_distinct_centers":True,
    "descriptive_spread_zero_not_truth":True,"external_authority":False,"hardware_output":False},indent=2))
