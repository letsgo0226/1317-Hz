import Mathlib

open scoped BigOperators
namespace GOntologyST06

-- An arbitrary finite probability law over observations.
structure FiniteLaw (n : Nat) where
  weight : Fin n → ℝ
  nonneg : ∀ i, 0 ≤ weight i
  total : (∑ i, weight i) = 1

noncomputable def entropyTerm (p : ℝ) : ℝ :=
  -(p * (Real.log p / Real.log 2))

noncomputable def shannon {A : Type} (s : Finset A) (p : A → ℝ) : ℝ :=
  ∑ x ∈ s, entropyTerm (p x)

noncomputable def pointMass {A : Type} [DecidableEq A] (a x : A) : ℝ :=
  if x = a then 1 else 0

theorem entropy_zero_endpoint : entropyTerm 0 = 0 := by simp [entropyTerm]
theorem entropy_one_endpoint : entropyTerm 1 = 0 := by simp [entropyTerm]

theorem pointMass_nonneg {A : Type} [DecidableEq A] (a x : A) :
    0 ≤ pointMass a x := by
  by_cases h : x = a <;> simp [pointMass, h]

theorem pointMass_total {A : Type} [DecidableEq A] (s : Finset A) (a : A)
    (ha : a ∈ s) : (∑ x ∈ s, pointMass a x) = 1 := by
  calc
    (∑ x ∈ s, pointMass a x) = pointMass a a := by
      apply Finset.sum_eq_single a
      · intro x _ hx
        simp [pointMass, hx]
      · intro h
        exact False.elim (h ha)
    _ = 1 := by simp [pointMass]

theorem pointMass_entropy {A : Type} [DecidableEq A] (s : Finset A) (a : A) :
    shannon s (pointMass a) = 0 := by
  unfold shannon
  apply Finset.sum_eq_zero
  intro x _
  by_cases h : x = a
  · simp [pointMass, h, entropy_one_endpoint]
  · simp [pointMass, h, entropy_zero_endpoint]

noncomputable def observationLaw {A : Type} [DecidableEq A] {n : Nat}
    (w : FiniteLaw n) (obs : Fin n → A) (x : A) : ℝ :=
  ∑ i : Fin n, if obs i = x then w.weight i else 0

theorem constant_law {A : Type} [DecidableEq A] {n : Nat}
    (w : FiniteLaw n) (obs : Fin n → A) (a : A)
    (h : ∀ i, obs i = a) (x : A) :
    observationLaw w obs x = pointMass a x := by
  by_cases hx : x = a
  · subst x
    simpa [observationLaw, h, pointMass] using w.total
  · have ha : a ≠ x := Ne.symm hx
    simp [observationLaw, h, ha, pointMass, hx]

theorem conditional_shannon_zero {A : Type} [DecidableEq A] {n : Nat}
    (w : FiniteLaw n) (obs : Fin n → A) (a : A)
    (h : ∀ i, obs i = a) (s : Finset A) (ha : a ∈ s) :
    (∑ x ∈ s, observationLaw w obs x) = 1 ∧
      shannon s (observationLaw w obs) = 0 := by
  have he : observationLaw w obs = pointMass a :=
    funext (constant_law w obs a h)
  rw [he]
  exact ⟨pointMass_total s a ha, pointMass_entropy s a⟩

-- Known invariant does not reveal an unknown individual.
theorem no_recovery_from_constant {A : Type} (a b : A) (hab : a ≠ b) :
    ¬ ∃ d : Unit → A, ∀ g : A, d () = g := by
  intro ⟨d, h⟩
  exact hab ((h a).symm.trans (h b))

-- Arbitrary external state steps, immutable core.
def step {A B : Type} (f : B → B) (s : A × B) : A × B := (s.1, f s.2)
def run {A B : Type} (f : B → B) : Nat → A × B → A × B
  | 0, s => s
  | n+1, s => run f n (step f s)

theorem run_preserves_core {A B : Type} (f : B → B) (n : Nat) (s : A × B) :
    (run f n s).1 = s.1 := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    change (run f n (step f s)).1 = s.1
    rw [ih]
    rfl

-- A sentinel-based base-256 integer codec. Digits here are least significant first.
-- Reversing a big-endian source byte list before packing gives the corresponding order.
def pack : List (Fin 256) → Nat
  | [] => 1
  | b :: bs => 256 * pack bs + b.val

def unpack : Nat → Nat → List Nat
  | 0, _ => []
  | n+1, k => k % 256 :: unpack n (k / 256)

theorem unpack_pack (bs : List (Fin 256)) :
    unpack bs.length (pack bs) = bs.map Fin.val := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    have hb : b.val < 256 := b.isLt
    have hm : (256 * pack bs + b.val) % 256 = b.val := by omega
    have hd : (256 * pack bs + b.val) / 256 = pack bs := by omega
    simp only [List.length_cons, pack, unpack, List.map_cons]
    rw [hm, hd, ih]

theorem big_endian_roundtrip (bs : List (Fin 256)) :
    (unpack bs.reverse.length (pack bs.reverse)).reverse = bs.map Fin.val := by
  rw [unpack_pack]
  rw [← List.map_reverse, List.reverse_reverse]

#print axioms entropy_zero_endpoint
#print axioms entropy_one_endpoint
#print axioms pointMass_nonneg
#print axioms pointMass_total
#print axioms pointMass_entropy
#print axioms constant_law
#print axioms conditional_shannon_zero
#print axioms no_recovery_from_constant
#print axioms run_preserves_core
#print axioms unpack_pack
#print axioms big_endian_roundtrip
end GOntologyST06
