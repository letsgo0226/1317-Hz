import Std
namespace InfinityInformation
theorem recovery_iff_fibers {W O T : Type} (o:W→O) (t:W→T) (default:T) :
    (∀ x y,o x=o y→t x=t y) ↔ ∃ d:O→T,∀ x,d (o x)=t x := by
  classical
  constructor
  · intro h
    let d : O → T := fun z => if p : ∃ x,o x=z then t (Classical.choose p) else default
    refine ⟨d,?_⟩
    intro x
    have p : ∃ y,o y=o x := ⟨x,rfl⟩
    dsimp [d]
    rw [dite_eq_left p]
    exact h _ _ (Classical.choose_spec p)
  · rintro ⟨d,h⟩ x y e
    rw [← h x,← h y,e]
theorem code_cardinality (n:Nat) (xs:List Nat)
    (h:xs.Nodup) (b:∀ x∈xs, x<2^n) : xs.length≤2^n := by
  have sub : xs ⊆ List.range (2^n) := fun x hx => List.mem_range.mpr (b x hx)
  simpa using h.length_le_of_subset sub
theorem blind_repetitions {A O : Type} (o:A→O) (a b:A) (h:o a=o b) (n:Nat) :
    List.replicate n (o a)=List.replicate n (o b) := by rw [h]
#print axioms recovery_iff_fibers
#print axioms code_cardinality
#print axioms blind_repetitions
end InfinityInformation
