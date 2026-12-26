import Std
namespace GPICQuantum
-- Rational real amplitudes a/d, b/d, represented by natural numerators.
structure State where
  a : Nat
  b : Nat
  d : Nat
def normalized (s : State) : Prop :=
  0 < s.d ∧ s.a*s.a + s.b*s.b = s.d*s.d
def exampleState : State := ⟨3,4,5⟩
theorem example_normalized : normalized exampleState := by decide
def weight (s : State) (b : Bool) : Nat :=
  if b then s.b*s.b else s.a*s.a
theorem born_sum (s : State) (h : normalized s) :
    weight s false + weight s true = s.d*s.d := by
  exact h.2
def collapse (b : Bool) : State :=
  if b then ⟨0,1,1⟩ else ⟨1,0,1⟩
theorem collapse_normalized (b : Bool) : normalized (collapse b) := by
  cases b <;> decide
theorem repeat_measurement (b : Bool) : weight (collapse b) b = 1 := by
  cases b <;> decide
theorem opposite_weight (b : Bool) : weight (collapse b) (!b) = 0 := by
  cases b <;> decide
#print axioms example_normalized
#print axioms born_sum
#print axioms collapse_normalized
#print axioms repeat_measurement
#print axioms opposite_weight
end GPICQuantum
