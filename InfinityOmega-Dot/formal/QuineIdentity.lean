import Std
namespace InfinityQuine
def iterate {A : Type} (q : A → A) : Nat → A → A
| 0,x => x
| n+1,x => q (iterate q n x)
theorem fixed_iteration {A : Type} (q : A → A) (g : A) (h:q g=g) (n:Nat) :
  iterate q n g=g := by
  induction n with
  | zero => rfl
  | succ n ih => simp [iterate, ih, h]
theorem mirror {A : Type} (q : A → A) (g : A) (h:q g=g) (i j:Nat) :
  iterate q i g=iterate q j g := by rw [fixed_iteration q g h i,fixed_iteration q g h j]
theorem shared_fixed_point_property_not_identity :
    (id (0:Nat)=0) ∧ (id (1:Nat)=1) ∧ (0:Nat)≠1 := by decide
#print axioms fixed_iteration
#print axioms mirror
#print axioms shared_fixed_point_property_not_identity
end InfinityQuine
