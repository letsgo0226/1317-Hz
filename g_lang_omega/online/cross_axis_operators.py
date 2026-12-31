"""Nine bounded candidate transformations. No arbitrary code or I/O."""
from dataclasses import dataclass
from axis_registry import Axis,Value,Evidence
from safety_gate import Gate
@dataclass(frozen=True)
class Operator:
    name:str
    source:Axis
    target:Axis
    preparation:str
    def __call__(self,value,context):
        if not isinstance(value,Value) or value.axis!=self.source or not isinstance(context,Gate) or not context.allows(1):
            raise ValueError("precondition/type/authorization denied")
        # A candidate descriptor, reversible at the tagged payload level:
        # payload stays exact, evidence type remains unchanged.
        return Value(self.target,value.data,value.evidence)
LanguageToLogic=Operator("LanguageToLogic",Axis.N,Axis.L,"Candidate bounded logic input; no automatic proof")
LanguageToMemory=Operator("LanguageToMemory",Axis.N,Axis.M,"Candidate local note; save requires separate user action")
LanguageToNetwork=Operator("LanguageToNetwork",Axis.N,Axis.W,"Candidate public query; runtime confirmation/allowlist applies")
NetworkToMemory=Operator("NetworkToMemory",Axis.W,Axis.M,"Candidate attributed retrieval; no automatic persistence")
NetworkToLanguage=Operator("NetworkToLanguage",Axis.W,Axis.N,"Candidate attributed textual presentation")
MemoryToLogic=Operator("MemoryToLogic",Axis.M,Axis.L,"Candidate memory premise, not observed truth")
LogicToLanguage=Operator("LogicToLanguage",Axis.L,Axis.N,"Candidate finite result as text, no new verification")
TimeToMemory=Operator("TimeToMemory",Axis.T,Axis.M,"Candidate checkpoint metadata, not private conversation")
SelfReferenceToVerification=Operator("SelfReferenceToVerification",Axis.S,Axis.S,"Candidate self-verification request, not a verified result")
OPERATORS={x.name:x for x in (LanguageToLogic,LanguageToMemory,LanguageToNetwork,NetworkToMemory,NetworkToLanguage,MemoryToLogic,LogicToLanguage,TimeToMemory,SelfReferenceToVerification)}
def AxisTransformation(operator,value,context):
    if operator not in OPERATORS.values():raise ValueError("unregistered candidate")
    return operator(value,context)
def AxisComposition(operators,value,context):
    if type(operators)!=tuple or len(operators)>32 or not isinstance(context,Gate) or not context.allows(len(operators)):raise ValueError("composition budget")
    for op in operators:
        value=AxisTransformation(op,value,context)
    return value
# H0=X, H(n+1)=End(Hn) is a specification; only finite explicit
# sequences of registered operators are computed here, no fixed point.
