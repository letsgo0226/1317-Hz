"""Local pure toy arithmetic demo; never connects to devices or reads real signals."""
import json
from dataclasses import dataclass,asdict
from signal_model import synthetic,estimate
from safety_gate import evaluate

@dataclass(frozen=True)
class HardwareOutput:
    """No payload or driver; immutable report of denial, not a control interface."""
    @property
    def enabled(self):return False
    @property
    def status(self):return "DISABLED"

def run_case(center,errors,artifacts,flags,steps):
    gate=evaluate(flags,steps)
    disabled=HardwareOutput()
    result={"gate":gate,"hardware_enabled":disabled.enabled,"hardware_status":disabled.status,
            "estimate":None,"status":"DENIED"}
    if gate["finite_computation_accepted"] is not True:return result
    try:
        summary=estimate(synthetic(center,errors,artifacts))
    except ValueError:
        result["status"]="INVALID_TOY_INPUT";return result
    result["estimate"]=asdict(summary)
    result["status"]="SYNTHETIC_ONLY"
    return result

if __name__=="__main__":
    print(json.dumps(run_case(4,(-2,0,2,9),(False,False,False,True),(1,1,1,1,0,0),6),
        indent=2,default=str))
