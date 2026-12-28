import Std
namespace InfinityIntegration
-- Two distinct branches sharing every scalar observation within this toy model.
def obs (x:Int × Bool) : Nat := x.1.natAbs
theorem shared_scalar_not_full_state :
    obs (1,false)=obs (-1,true) ∧ ((1,false):Int × Bool)≠(-1,true) := by decide
theorem projection_cannot_recover :
    ¬ ∃ d:Nat→Int×Bool,∀ x,d (obs x)=x := by
  rintro ⟨d,h⟩
  have a : d (obs (1,false))=(1,false):=h _
  have b : d (obs (-1,true))=(-1,true):=h _
  have e : obs (1,false)=obs (-1,true):=by decide
  rw [e,b] at a
  cases (congrArg Prod.snd a)
#print axioms shared_scalar_not_full_state
#print axioms projection_cannot_recover
end InfinityIntegration
