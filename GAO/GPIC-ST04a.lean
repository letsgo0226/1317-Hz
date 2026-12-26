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
theorem example_normalized : normalized exampleState := by
  unfold normalized exampleState
  decide
def weight (s : State) (b : Bool) : Nat :=
  if b then s.b*s.b else s.a*s.a
theorem born_sum (s : State) (h : normalized s) :
    weight s false + weight s true = s.d*s.d := by
  exact h.2
def collapse (b : Bool) : State :=
  if b then ⟨0,1,1⟩ else ⟨1,0,1⟩
theorem collapse_normalized (b : Bool) : normalized (collapse b) := by
  cases b <;> simp [normalized, collapse]
theorem repeat_measurement (b : Bool) : weight (collapse b) b = 1 := by
  cases b <;> decide
theorem opposite_weight (b : Bool) : weight (collapse b) (!b) = 0 := by
  cases b <;> decide
#print axioms example_normalized
#print axioms born_sum
#print axioms collapse_normalized
#print axioms repeat_measurement
#print axioms opposite_weight

-- A computational basis state for each bit, not a physical preparation.
def encodeBit (b : Bool) : State := collapse b
def readBit (s : State) : Bool := decide (s.b = s.d)
theorem basis_roundtrip (b : Bool) : readBit (encodeBit b) = b := by
  cases b <;> decide
theorem basis_normalized (b : Bool) : normalized (encodeBit b) :=
  collapse_normalized b
theorem basis_stream_roundtrip (bs : List Bool) :
    (bs.map encodeBit).map readBit = bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih => simp [basis_roundtrip, ih]
#print axioms basis_roundtrip
#print axioms basis_normalized
#print axioms basis_stream_roundtrip
end GPICQuantum
