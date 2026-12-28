import Std
namespace GIC

-- A1. In log base g the two levels have coordinates +n and -n.
-- Regularized value = 1 / denom. Test convergence with reciprocal thresholds.
def denom (n : Nat) := 1 + n*n
def nearZero (d : Nat → Nat) : Prop :=
  ∀ k : Nat, ∃ N : Nat, ∀ n : Nat, N ≤ n → k < d n

theorem reciprocal_limit : nearZero denom := by
  intro k
  refine ⟨k+1, ?_⟩
  intro n hn
  have h : n*1 ≤ n*n := Nat.mul_le_mul_left n (by omega)
  rw [Nat.mul_one] at h
  unfold denom
  omega

-- A2. Scale, not the length of the program.
def scale (g : Nat) : Nat → Nat
  | 0 => 1
  | n+1 => scale g n * g

theorem geometric (g n : Nat) : scale g n = g^n := by
  induction n with
  | zero => simp [scale]
  | succ n ih => rw [scale, ih, Nat.pow_succ]

theorem grows (g : Nat) (hg : 2 ≤ g) (n : Nat) : n+1 ≤ scale g n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    have m := Nat.mul_le_mul_left (scale g n) hg
    rw [scale]
    omega

theorem unbounded (g cap : Nat) (hg : 2 ≤ g) : cap < scale g cap := by
  have := grows g hg cap
  omega

-- Even with a different codec at each depth, C codewords cannot cover
-- all C-bit worlds. A codeword i misses the diagonal world at position i.
theorem finite_host (C : Nat) (enc : (Fin C → Bool) → Fin C)
    (dec : Fin C → Fin C → Bool) :
    ¬ ∀ w, dec (enc w) = w := by
  intro ok
  let w : Fin C → Bool := fun i => !(dec i i)
  have h := congrFun (ok w) (enc w)
  change dec (enc w) (enc w) = !(dec (enc w) (enc w)) at h
  cases e : dec (enc w) (enc w) <;> simp [e] at h

-- A3. Finite observation topology on bit streams.
abbrev Stream := Nat → Bool
def converges (p : Nat → Stream) (limit : Stream) : Prop :=
  ∀ k : Nat, ∃ N : Nat, ∀ n : Nat, N ≤ n → ∀ i : Nat, i < k → p n i = limit i
def level (side : Bool) (n : Nat) : Stream :=
  fun i => if i < n then false else side

theorem common_limit (side : Bool) :
    converges (level side) (fun _ => false) := by
  intro k
  refine ⟨k, ?_⟩
  intro n hn i hi
  have h : i < n := by omega
  simp [level,h]

theorem different_levels (n : Nat) : level true n ≠ level false n := by
  intro eq
  have := congrFun eq n
  simp [level] at this

-- Shared scale and regularizer alone do not force a common payload limit.
theorem incompatible_payload :
    ¬ ∃ z : Stream, converges (fun _ _ => true) z ∧ converges (fun _ _ => false) z := by
  rintro ⟨z,a,b⟩
  obtain ⟨n,h⟩ := a 1
  obtain ⟨m,j⟩ := b 1
  have x : true = z 0 := h n (Nat.le_refl _) 0 (by decide)
  have y : false = z 0 := j m (Nat.le_refl _) 0 (by decide)
  exact (by decide : true ≠ false) (x.trans y.symm)
end GIC
#print axioms GIC.reciprocal_limit
#print axioms GIC.geometric
#print axioms GIC.grows
#print axioms GIC.unbounded
#print axioms GIC.finite_host
#print axioms GIC.common_limit
#print axioms GIC.different_levels
#print axioms GIC.incompatible_payload
