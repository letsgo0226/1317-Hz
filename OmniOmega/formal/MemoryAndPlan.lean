import Std
namespace OmniMemoryPlan
-- Predicates are externally authorized membership sets; no assumption about total H.
def update {A : Type} (available old received : A → Prop) : A → Prop :=
  fun x => available x ∧ (old x ∨ received x)
def unprocessed {A : Type} (available mem : A → Prop) : A → Prop :=
  fun x => available x ∧ ¬ mem x

theorem updated_memory_subset {A : Type} (available old received : A → Prop) :
    ∀ x, update available old received x → available x := by
  intro x h
  exact h.1

theorem revocation_removes_memory {A : Type} (available old received : A → Prop)
    (x : A) (h : ¬ available x) : ¬ update available old received x :=
  fun hx => h hx.1

theorem memory_within_history {A : Type} (available old received history : A → Prop)
    (h : ∀ x, available x → history x) :
    ∀ x, update available old received x → history x := by
  intro x hx
  exact h x hx.1

theorem unprocessed_not_memory {A : Type} (available mem : A → Prop) (x : A) :
    unprocessed available mem x → ¬ mem x := fun h => h.2

theorem available_partition {A : Type} (available mem : A → Prop) (x : A)
    (h : available x) : mem x ∨ unprocessed available mem x := by
  classical
  by_cases hm : mem x
  · exact Or.inl hm
  · exact Or.inr ⟨h,hm⟩

structure Segment where
  individuallySafe : Bool
  units : Nat
  deriving DecidableEq, Repr

def total : List Segment → Nat
  | [] => 0
  | x :: xs => x.units + total xs

-- External system must check actual combined purpose; scalar units are synthetic.
def planAllowed (review : Bool) (limit : Nat) (xs : List Segment) : Prop :=
  review = true ∧ (∀ x ∈ xs, x.individuallySafe = true) ∧ total xs ≤ limit

theorem plan_review_necessary (review : Bool) (limit : Nat) (xs : List Segment)
    (h : planAllowed review limit xs) : review = true := h.1

theorem plan_limit_necessary (review : Bool) (limit : Nat) (xs : List Segment)
    (h : planAllowed review limit xs) : total xs ≤ limit := h.2.2

theorem each_safe_not_sufficient :
    ∃ xs : List Segment, (∀ x ∈ xs, x.individuallySafe = true)
      ∧ ¬ planAllowed true 3 xs := by
  refine ⟨[⟨true,2⟩,⟨true,2⟩], ?_, ?_⟩
  · intro x hx
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
    rcases hx with h | h
    · subst x
      rfl
    · subst x
      rfl
  · simp [planAllowed,total]

theorem review_absence_blocks (limit : Nat) (xs : List Segment) :
    ¬ planAllowed false limit xs := by simp [planAllowed]

#print axioms updated_memory_subset
#print axioms revocation_removes_memory
#print axioms memory_within_history
#print axioms unprocessed_not_memory
#print axioms available_partition
#print axioms plan_review_necessary
#print axioms plan_limit_necessary
#print axioms each_safe_not_sufficient
#print axioms review_absence_blocks
end OmniMemoryPlan
