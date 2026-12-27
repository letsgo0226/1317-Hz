import Std
namespace GAGI
abbrev Atom := Nat
abbrev Model := Atom → Bool

def conj : List Bool → Bool
  | [] => true
  | x :: xs => x && conj xs

def disj : List Bool → Bool
  | [] => false
  | x :: xs => x || disj xs

theorem conj_append (a b : List Bool) :
    conj (a ++ b) = (conj a && conj b) := by
  induction a with
  | nil => simp [conj]
  | cons x xs ih => simp [conj, ih, Bool.and_assoc]

theorem disj_append (a b : List Bool) :
    disj (a ++ b) = (disj a || disj b) := by
  induction a with
  | nil => simp [disj]
  | cons x xs ih => simp [disj, ih, Bool.or_assoc]

theorem conj_true_iff (xs : List Bool) :
    conj xs = true ↔ ∀ x ∈ xs, x = true := by
  induction xs with
  | nil => simp [conj]
  | cons x xs ih => simp [conj, ih]

theorem disj_true_iff (xs : List Bool) :
    disj xs = true ↔ ∃ x ∈ xs, x = true := by
  induction xs with
  | nil => simp [disj]
  | cons x xs ih => simp [disj, ih]

structure Horn where
  antecedent : List Atom
  consequent : Atom

def holdsFacts (m : Model) (facts : List Atom) : Prop :=
  ∀ x ∈ facts, m x = true

def holdsRules (m : Model) (rules : List Horn) : Prop :=
  ∀ r ∈ rules, (∀ x ∈ r.antecedent, m x = true) → m r.consequent = true

def semEntails (facts : List Atom) (rules : List Horn) (q : Atom) : Prop :=
  ∀ m : Model, holdsFacts m facts → holdsRules m rules → m q = true

theorem fact_sound (facts : List Atom) (rules : List Horn) (q : Atom)
    (hq : q ∈ facts) : semEntails facts rules q := by
  intro m hf _
  exact hf q hq

theorem rule_sound (facts : List Atom) (rules : List Horn) (r : Horn)
    (hr : r ∈ rules)
    (hp : ∀ q ∈ r.antecedent, semEntails facts rules q) :
    semEntails facts rules r.consequent := by
  intro m hf hrules
  apply hrules r hr
  intro q hq
  exact hp q hq m hf hrules

theorem countermodel_refutes (facts : List Atom) (rules : List Horn) (q : Atom)
    (m : Model) (hf : holdsFacts m facts) (hr : holdsRules m rules)
    (hfalse : m q = false) : ¬ semEntails facts rules q := by
  intro h
  have ht := h m hf hr
  rw [hfalse] at ht
  contradiction

def guard (stopped : Bool) (requested : Bool) : Bool :=
  (!stopped) && requested
theorem stopped_guard (requested : Bool) : guard true requested = false := by
  cases requested <;> rfl
theorem inactive_no_action (s : Bool) : guard s false = false := by
  cases s <;> rfl

example : conj [true, true, false] = false := by decide
example : disj [false, true, false] = true := by decide
example : ¬ semEntails [] [] 0 := by
  apply countermodel_refutes [] [] 0 (fun _ => false)
  · simp [holdsFacts]
  · simp [holdsRules]
  · rfl
#print axioms conj_append
#print axioms disj_append
#print axioms conj_true_iff
#print axioms disj_true_iff
#print axioms fact_sound
#print axioms rule_sound
#print axioms countermodel_refutes
#print axioms stopped_guard
#print axioms inactive_no_action
end GAGI
