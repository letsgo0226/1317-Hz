import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic
namespace GVMMathlib

noncomputable def uniformBits (n : ℕ) : ℝ := Real.log ((2:ℝ)^n) / Real.log 2

theorem uniform_entropy_bits (n : ℕ) : uniformBits n = (n:ℝ) := by
  unfold uniformBits
  rw [Real.log_pow]
  have hn : Real.log (2:ℝ) ≠ 0 := ne_of_gt (Real.log_pos (by norm_num))
  field_simp

-- Restricted uniform independent bits; fixing m actual bits leaves n-m bits.
theorem uniform_conditioning_bound (n m : ℕ) (h : m ≤ n) :
    uniformBits n - uniformBits (n-m) = (m:ℝ) := by
  rw [uniform_entropy_bits, uniform_entropy_bits, Nat.cast_sub h]
  ring

-- An arbitrary informative observation can coexist with no receipt and positive cost.
-- Algebraic account equation, not a causal implication from log cardinality.
theorem no_unconditional_economic_gain (n : ℕ) (b c : ℝ) (hc : 0 < c) :
    uniformBits (n+1) > uniformBits n ∧ b-c < b := by
  rw [uniform_entropy_bits, uniform_entropy_bits, Nat.cast_add, Nat.cast_one]
  constructor <;> linarith

#print axioms uniform_entropy_bits
#print axioms uniform_conditioning_bound
#print axioms no_unconditional_economic_gain
end GVMMathlib
