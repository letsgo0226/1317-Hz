import Std
namespace Embodiment
def step (q s nq ns : Nat) (h d : Int) (matched : Bool) : Nat × Nat × Int :=
  if matched then (nq, ns, h+d) else (q,s,h)
theorem hit (q s nq ns : Nat) (h d : Int) :
    step q s nq ns h d true = (nq,ns,h+d) := rfl
theorem miss (q s nq ns : Nat) (h d : Int) :
    step q s nq ns h d false = (q,s,h) := rfl
#print axioms hit
#print axioms miss
end Embodiment
