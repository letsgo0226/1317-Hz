import Mathlib
open Filter Topology
namespace GOntologyST10

noncomputable def F (b r z : ℂ) := b / (1-z) + r * (z / (1-z)^2)

theorem affine_series (b r : ℂ) {z : ℂ} (hz : ‖z‖ < 1) :
    HasSum (fun n : ℕ => (b + r * n) * z^n) (F b r z) := by
  have h := ((hasSum_geometric_of_norm_lt_one hz).mul_left b).add
    ((hasSum_coe_mul_geometric_of_norm_lt_one hz).mul_left r)
  simpa only [F, div_eq_mul_inv, add_mul, mul_assoc] using h

theorem quine_series (g : ℂ) {z : ℂ} (hz : ‖z‖ < 1) :
    HasSum (fun n : ℕ => g * z^n) (g / (1-z)) := by
  simpa [F] using affine_series g 0 hz

theorem analytic_off_one (b r z : ℂ) (h : z ≠ 1) :
    AnalyticAt ℂ (F b r) z := by
  have hd : (1:ℂ) - z ≠ 0 := sub_ne_zero.mpr (Ne.symm h)
  have d : AnalyticAt ℂ (fun w : ℂ => 1-w) z :=
    analyticAt_const.sub analyticAt_id
  unfold F
  exact (analyticAt_const.div d hd).add
    (analyticAt_const.mul (analyticAt_id.div (d.pow 2) (pow_ne_zero 2 hd)))

theorem cleared (b r z : ℂ) (h : z ≠ 1) :
    (1-z)^2 * F b r z = b*(1-z) + r*z := by
  have hd : (1:ℂ) - z ≠ 0 := sub_ne_zero.mpr (Ne.symm h)
  unfold F
  field_simp

theorem recover_rate (b r : ℂ) :
    Tendsto (fun z => (1-z)^2 * F b r z) (𝓝[≠] (1:ℂ)) (𝓝 r) := by
  have hc : Continuous (fun z : ℂ => b*(1-z) + r*z) := by fun_prop
  have ht := (hc.tendsto 1).mono_left (nhdsWithin_le_nhds (s := {(1:ℂ)}ᶜ))
  simp only [sub_self, mul_zero, zero_add, mul_one] at ht
  apply ht.congr'
  filter_upwards [self_mem_nhdsWithin] with z hz
  exact (cleared b r z hz).symm

theorem recover_code (g : ℂ) :
    Tendsto (fun z : ℂ => (1-z)*(g/(1-z))) (𝓝[≠] (1:ℂ)) (𝓝 g) := by
  apply tendsto_const_nhds.congr'
  filter_upwards [self_mem_nhdsWithin] with z hz
  have h : z ≠ 1 := hz
  have hd : (1:ℂ) - z ≠ 0 := sub_ne_zero.mpr (Ne.symm h)
  field_simp

theorem finite_data (a : ℕ → ℂ) (N : ℕ) :
    ∃ f : ℕ → ℂ, (∀ n < N, f n = a n) ∧ f N ≠ a N := by
  refine ⟨fun n => if n = N then a n + 1 else a n, ?_, ?_⟩
  · intro n hn
    simp [ne_of_lt hn]
  · simp

theorem rate_source (b r i c : ℝ) (h : b+r+c = b+i) :
    0 < r ↔ c < i := by constructor <;> intro hr <;> linarith

theorem no_closed_gain (b r c : ℝ) (hc : 0 ≤ c) (h : b+r+c = b) :
    r ≤ 0 := by linarith

end GOntologyST10
#print axioms GOntologyST10.affine_series
#print axioms GOntologyST10.quine_series
#print axioms GOntologyST10.analytic_off_one
#print axioms GOntologyST10.cleared
#print axioms GOntologyST10.recover_rate
#print axioms GOntologyST10.recover_code
#print axioms GOntologyST10.finite_data
#print axioms GOntologyST10.rate_source
#print axioms GOntologyST10.no_closed_gain
