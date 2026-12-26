import Std
namespace Anamnesis
def step (pre concl present : Bool) : Bool :=
  present || (pre && concl)
theorem step_extensive (p c s : Bool) : s = true → step p c s = true := by
  cases p <;> cases c <;> cases s <;> decide
theorem step_no_premise (c s : Bool) : step false c s = s := by
  cases c <;> cases s <;> decide
theorem step_idempotent (p c s : Bool) : step p c (step p c s) = step p c s := by
  cases p <;> cases c <;> cases s <;> decide
theorem step_sound (p c s : Bool) (h : step p c s = true) :
    s = true ∨ (p = true ∧ c = true) := by
  cases p <;> cases c <;> cases s <;> simp_all [step]
def derive {α : Type} (facts : α → Prop) (pre : Prop) (concl : α) (x : α) : Prop :=
  facts x ∨ (pre ∧ x = concl)
theorem premise_preserved {α : Type} (f : α → Prop) (p : Prop) (c x : α) :
    f x → derive f p c x := by
  intro h; exact Or.inl h
theorem derivation_sound {α : Type} (f truth : α → Prop) (p : Prop) (c x : α)
    (hf : ∀ x, f x → truth x) (hr : p → truth c) :
    derive f p c x → truth x := by
  intro h
  rcases h with h | ⟨hp, he⟩
  · exact hf x h
  · rw [he]; exact hr hp
theorem monotone {α : Type} (f g : α → Prop) (p q : Prop) (c x : α)
    (hf : ∀ x, f x → g x) (hp : p → q) :
    derive f p c x → derive g q c x := by
  intro h
  rcases h with h | ⟨h,he⟩
  · exact Or.inl (hf x h)
  · exact Or.inr ⟨hp h,he⟩
def encode (x : List UInt8) : List UInt8 := 1 :: x
def decode (x : List UInt8) : Option (List UInt8) :=
  match x with
  | [] => none
  | b :: bs => if b = 1 then some bs else none
theorem roundtrip (x : List UInt8) : decode (encode x) = some x := by
  simp [decode,encode]
theorem injective (x y : List UInt8) (h : encode x = encode y) : x = y := by
  simpa [encode] using h
theorem empty_rejected : decode [] = none := rfl
def permitted (active linked trusted budget : Bool) := active && linked && trusted && budget
theorem inactive_denied (l t b : Bool) : permitted false l t b = false := rfl
theorem unlinked_denied (a t b : Bool) : permitted a false t b = false := by cases a <;> rfl
theorem untrusted_denied (a l b : Bool) : permitted a l false b = false := by cases a <;> cases l <;> rfl
theorem exhausted_denied (a l t : Bool) : permitted a l t false = false := by cases a <;> cases l <;> cases t <;> rfl
theorem two_sample_unique (a b c d : Int) (h₀ : a+b=c+d) (h₁ : a+2*b=c+2*d) :
    a=c ∧ b=d := by omega
-- A concrete unique fixed point with a 2-cycle. Not all finite systems converge.
def flip (x : Fin 3) : Fin 3 := if x=0 then 0 else if x=1 then 2 else 1
theorem unique_fixed : ∀ x : Fin 3, flip x = x ↔ x = 0 := by decide
theorem nonconvergent_cycle : flip 1 = 2 ∧ flip 2 = 1 := by decide
#print axioms step_extensive
#print axioms step_no_premise
#print axioms step_idempotent
#print axioms step_sound
#print axioms premise_preserved
#print axioms derivation_sound
#print axioms monotone
#print axioms roundtrip
#print axioms injective
#print axioms empty_rejected
#print axioms inactive_denied
#print axioms unlinked_denied
#print axioms untrusted_denied
#print axioms exhausted_denied
#print axioms two_sample_unique
#print axioms unique_fixed
#print axioms nonconvergent_cycle
end Anamnesis
