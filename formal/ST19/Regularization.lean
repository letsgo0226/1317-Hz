import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic
open Filter Topology
namespace ST19Mathlib

noncomputable def bitEntropy (n : ℕ) : ℝ := Real.log ((2:ℝ)^n) / Real.log 2

theorem uniform_hartley_bits (n : ℕ) : bitEntropy n = (n:ℝ) := by
  unfold bitEntropy
  rw [Real.log_pow]
  have hn : Real.log (2:ℝ) ≠ 0 := ne_of_gt (Real.log_pos (by norm_num))
  field_simp

noncomputable def affineGF (b r z : ℝ) : ℝ :=
  b / (1-z) + r * (z / (1-z)^2)

theorem normalize_affineGF (b r z : ℝ) (h : z ≠ 1) :
    (1-z)^2 * affineGF b r z = b*(1-z) + r*z := by
  have hd : (1:ℝ) - z ≠ 0 := sub_ne_zero.mpr (Ne.symm h)
  unfold affineGF
  field_simp

theorem recover_rate_no_sign_assumption (b r : ℝ) :
    Tendsto (fun z => (1-z)^2 * affineGF b r z) (𝓝[≠] (1:ℝ)) (𝓝 r) := by
  have hc : Continuous (fun z : ℝ => b*(1-z) + r*z) := by fun_prop
  have ht := (hc.tendsto 1).mono_left (nhdsWithin_le_nhds (s := {(1:ℝ)}ᶜ))
  simp only [sub_self, mul_zero, zero_add, mul_one] at ht
  apply ht.congr'
  filter_upwards [self_mem_nhdsWithin] with z hz
  exact (normalize_affineGF b r z hz).symm

theorem negative_rate_counterexample (b : ℝ) :
    Tendsto (fun z => (1-z)^2 * affineGF b (-1) z) (𝓝[≠] (1:ℝ)) (𝓝 (-1)) :=
  recover_rate_no_sign_assumption b (-1)

#print axioms uniform_hartley_bits
#print axioms normalize_affineGF
#print axioms recover_rate_no_sign_assumption
#print axioms negative_rate_counterexample
end ST19Mathlib
