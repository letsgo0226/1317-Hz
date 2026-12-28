import Mathlib.Analysis.SpecialFunctions.ImproperIntegrals
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Analysis.PSeries
open Filter Topology MeasureTheory Set
noncomputable section
namespace GKnowledgeLife.Risk

def F (s : ℝ) := Real.exp (-s)
def R1 (x : ℝ) := 1/(1+|x|)
def R2 (x : ℝ) := 1/(1+x^2)

theorem r1_atTop : Tendsto R1 atTop (𝓝 0) := by
  have h : Tendsto (fun x : ℝ => 1 + |x|) atTop atTop :=
    tendsto_atTop_add_const_left _ _ tendsto_abs_atTop_atTop
  unfold R1
  simpa [one_div, Function.comp_def] using tendsto_inv_atTop_zero.comp h
theorem r1_atBot : Tendsto R1 atBot (𝓝 0) := by
  have h : Tendsto (fun x : ℝ => 1 + |x|) atBot atTop :=
    tendsto_atTop_add_const_left _ _ tendsto_abs_atBot_atTop
  unfold R1
  simpa [one_div, Function.comp_def] using tendsto_inv_atTop_zero.comp h
theorem r2_atTop : Tendsto R2 atTop (𝓝 0) := by
  have hp : Tendsto (fun x : ℝ => x^2) atTop atTop :=
    tendsto_pow_atTop (by decide)
  have h : Tendsto (fun x : ℝ => 1 + x^2) atTop atTop :=
    tendsto_atTop_add_const_left _ _ hp
  unfold R2
  simpa [one_div, Function.comp_def] using tendsto_inv_atTop_zero.comp h
theorem r2_atBot : Tendsto R2 atBot (𝓝 0) := by
  have hp : Tendsto (fun x : ℝ => x^2) atBot atTop := by
    have h : Tendsto (fun x : ℝ => x^2) atTop atTop :=
      tendsto_pow_atTop (by decide)
    simpa [Function.comp_def, sq_abs] using h.comp tendsto_abs_atBot_atTop
  have h : Tendsto (fun x : ℝ => 1 + x^2) atBot atTop :=
    tendsto_atTop_add_const_left _ _ hp
  unfold R2
  simpa [one_div, Function.comp_def] using tendsto_inv_atTop_zero.comp h

def haz1 (t : ℝ) := 1/(1+t)
def haz2 (t : ℝ) := 1/(1+t)^2
def cumulative (haz : ℝ → ℝ) (t : ℝ) := ∫ x in 0..t, haz x

theorem haz1_integral (t : ℝ) (ht : 0 ≤ t) :
    cumulative haz1 t = Real.log (1+t) := by
  unfold cumulative haz1
  simp_rw [add_comm (1 : ℝ), one_div]
  rw [intervalIntegral.integral_comp_add_right]
  rw [integral_inv_of_pos (by norm_num) (by linarith)]
  simp

theorem r1_integral (t : ℝ) (ht : 0 ≤ t) :
    (∫ x in 0..t, R1 x) = Real.log (1+t) := by
  rw [← haz1_integral t ht]
  unfold cumulative
  apply intervalIntegral.integral_congr
  intro x hx
  rw [uIcc_of_le ht] at hx
  simp [R1,haz1, abs_of_nonneg hx.1]

theorem r1_integral_diverges :
    Tendsto (fun t : ℝ => ∫ x in 0..t, R1 x) atTop atTop := by
  have h := Real.tendsto_log_atTop.comp
    (tendsto_atTop_add_const_left atTop (1:ℝ) tendsto_id)
  apply h.congr'
  filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht
  exact (r1_integral t ht).symm

theorem r2_integrable : Integrable R2 := by
  unfold R2
  simpa [one_div] using integrable_inv_one_add_sq
theorem r2_integral_halfline : (∫ x : ℝ in Ioi 0, R2 x) = Real.pi/2 := by
  unfold R2
  simp [one_div, integral_Ioi_inv_one_add_sq]
theorem r2_integral_limit :
    Tendsto (fun t : ℝ => ∫ x in 0..t, R2 x) atTop (𝓝 (Real.pi/2)) := by
  have h := Real.tendsto_arctan_atTop.mono_right nhdsWithin_le_nhds
  convert h using 1
  ext t
  simp [R2]

-- Continuous hazard implies FTC; less smooth hazards require appropriate
-- a.e. differentiability/absolute-continuity hypotheses.
theorem cumulative_derivative (haz : ℝ → ℝ) (h : Continuous haz) (t : ℝ) :
    HasDerivAt (cumulative haz) (haz t) t := by
  exact intervalIntegral.integral_hasDerivAt_right
    (h.intervalIntegrable 0 t) h.stronglyMeasurable.stronglyMeasurableAtFilter h.continuousAt

def powerHazard (a p : ℝ) (t : ℝ) := a * (t+1)^(-p)
theorem power_integral {a p t : ℝ} (hp : p ≠ 1) (ht : 0 ≤ t) :
    cumulative (powerHazard a p) t =
      a * (((t+1)^(1-p)-1)/(1-p)) := by
  unfold cumulative powerHazard
  rw [intervalIntegral.integral_const_mul, intervalIntegral.integral_comp_add_right (fun x : ℝ => x^(-p)) 1]
  have hz : (0 : ℝ) ∉ uIcc (0+1) (t+1) := by
    rw [uIcc_of_le (by linarith)]
    simp
  rw [integral_rpow (Or.inr ⟨fun e => hp (by linarith),hz⟩)]
  simp [show -p+1 = 1-p by ring]

theorem power_at_one (a t : ℝ) (ht : 0 ≤ t) :
    cumulative (powerHazard a 1) t = a * Real.log (1+t) := by
  unfold cumulative powerHazard
  rw [intervalIntegral.integral_const_mul, intervalIntegral.integral_comp_add_right (fun x : ℝ => x^(-1:ℝ)) 1]
  simp only [Real.rpow_neg_one]
  rw [integral_inv_of_pos (by norm_num) (by linarith)]
  simp [add_comm]

theorem power_divergence_lt_one {a p : ℝ} (ha : 0 < a) (hp : p < 1) :
    Tendsto (cumulative (powerHazard a p)) atTop atTop := by
  have hp' : 0 < 1-p := by linarith
  have hpw := (tendsto_rpow_atTop hp').comp (tendsto_atTop_add_const_right atTop (1:ℝ) tendsto_id)
  have h := ((tendsto_atTop_add_const_right _ (-1:ℝ) hpw).atTop_div_const hp').const_mul_atTop ha
  apply h.congr'
  filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht
  rw [power_integral (by linarith : p ≠ 1) ht]
  rfl

theorem power_divergence_one {a : ℝ} (ha : 0 < a) :
    Tendsto (cumulative (powerHazard a 1)) atTop atTop := by
  have h := (Real.tendsto_log_atTop.comp (tendsto_atTop_add_const_left atTop (1:ℝ) tendsto_id)).const_mul_atTop ha
  apply h.congr'
  filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht
  exact (power_at_one a t ht).symm

theorem power_divergence {a p : ℝ} (ha : 0 < a) (hp : p ≤ 1) :
    Tendsto (cumulative (powerHazard a p)) atTop atTop := by
  rcases lt_or_eq_of_le hp with h|rfl
  · exact power_divergence_lt_one ha h
  · exact power_divergence_one ha

theorem power_finite_limit (a : ℝ) {p : ℝ} (hp : 1 < p) :
    Tendsto (cumulative (powerHazard a p)) atTop (𝓝 (a/(p-1))) := by
  have hp' : 0 < p-1 := by linarith
  have hpw := (tendsto_rpow_neg_atTop hp').comp (tendsto_atTop_add_const_right atTop (1:ℝ) tendsto_id)
  have h := ((hpw.sub_const 1).div_const (1-p)).const_mul a
  have lim : a * ((0-1)/(1-p)) = a/(p-1) := by
    rw [show (0:ℝ)-1 = -(1:ℝ) by ring, show 1-p = -(p-1) by ring, neg_div_neg_eq, mul_one_div]
  rw [lim] at h
  apply h.congr'
  filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht
  rw [power_integral (by linarith : p ≠ 1) ht]
  simp only [Function.comp_apply, id_eq, show -(p-1) = 1-p by ring]

-- Two distinct hazards approach zero but their cumulative risks differ.
theorem haz1_limit : Tendsto haz1 atTop (𝓝 0) := by
  unfold haz1
  simpa [one_div, Function.comp_def] using tendsto_inv_atTop_zero.comp
    (tendsto_atTop_add_const_left atTop (1:ℝ) tendsto_id)
theorem haz2_limit : Tendsto haz2 atTop (𝓝 0) := by
  unfold haz2
  have h := (tendsto_pow_atTop (n:=2) (by decide : (2:ℕ) ≠ 0)).comp
    (tendsto_atTop_add_const_left atTop (1:ℝ) tendsto_id)
  simpa [one_div, Function.comp_def] using tendsto_inv_atTop_zero.comp h

theorem haz2_integral (t : ℝ) (ht : 0 ≤ t) :
    cumulative haz2 t = t/(1+t) := by
  have h := power_integral (a := 1) (p := 2) (t := t) (by norm_num) ht
  have he : cumulative haz2 t = cumulative (powerHazard 1 2) t := by
    unfold cumulative
    apply intervalIntegral.integral_congr
    intro x hx
    rw [uIcc_of_le ht] at hx
    have hx' : 0 ≤ x+1 := by linarith [hx.1]
    simp [haz2,powerHazard,add_comm (1:ℝ),Real.rpow_neg hx']
  rw [he,h]
  norm_num [Real.rpow_neg_one]
  field_simp
  ring

theorem haz1_survival (t : ℝ) (ht : 0 ≤ t) :
    F (cumulative haz1 t) = 1/(1+t) := by
  rw [haz1_integral t ht]
  unfold F
  rw [Real.exp_neg, Real.exp_log (by linarith)]
  simp only [one_div]
theorem haz2_cumulative_limit : Tendsto (cumulative haz2) atTop (𝓝 1) := by
  have h := (tendsto_const_nhds.sub haz1_limit : Tendsto (fun t => 1-haz1 t) atTop (𝓝 (1-0)))
  simp only [sub_zero] at h
  apply h.congr'
  filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht
  rw [haz2_integral t ht]
  unfold haz1
  field_simp
  ring

theorem haz2_survival_limit :
    Tendsto (fun t => F (cumulative haz2 t)) atTop (𝓝 (Real.exp (-1))) ∧ 0 < Real.exp (-1) := by
  refine ⟨?_, Real.exp_pos _⟩
  exact ((Real.continuous_exp.comp continuous_neg).continuousAt.tendsto).comp haz2_cumulative_limit

theorem eventual_positive_hazard {haz : ℝ → ℝ} (hhaz : Continuous haz)
    {c T : ℝ} (hc : 0 < c) (hl : ∀ t ≥ T, c ≤ haz t) :
    Tendsto (cumulative haz) atTop atTop := by
  have ht := (tendsto_atTop_add_const_right atTop (-T) tendsto_id).atTop_mul_const hc
  have h := tendsto_atTop_add_const_left atTop (cumulative haz T) ht
  apply tendsto_atTop_mono' atTop _ h
  filter_upwards [eventually_ge_atTop T] with t ht'
  have hm := intervalIntegral.integral_mono_on ht'
    (continuous_const.intervalIntegrable (μ:=volume) T t) (hhaz.intervalIntegrable (μ:=volume) T t)
    (fun x hx => hl x hx.1)
  have had := intervalIntegral.integral_add_adjacent_intervals
    (hhaz.intervalIntegrable (μ:=volume) 0 T) (hhaz.intervalIntegrable (μ:=volume) T t)
  rw [intervalIntegral.integral_const] at hm
  simp only [smul_eq_mul] at hm
  unfold cumulative
  simp only [id_eq]
  rw [← had]
  linarith

theorem eventual_hazard_extinction {haz : ℝ → ℝ} (hhaz : Continuous haz)
    {c T : ℝ} (hc : 0 < c) (hl : ∀ t ≥ T, c ≤ haz t) :
    Tendsto (fun t => F (cumulative haz t)) atTop (𝓝 0) :=
  Real.tendsto_exp_atBot.comp (tendsto_neg_atTop_atBot.comp (eventual_positive_hazard hhaz hc hl))

theorem power_survival_divergence {a p : ℝ} (ha : 0 < a) (hp : p ≤ 1) :
    Tendsto (fun t => F (cumulative (powerHazard a p) t)) atTop (𝓝 0) :=
  Real.tendsto_exp_atBot.comp (tendsto_neg_atTop_atBot.comp (power_divergence ha hp))

theorem power_survival_finite (a : ℝ) {p : ℝ} (hp : 1 < p) :
    Tendsto (fun t => F (cumulative (powerHazard a p) t)) atTop
      (𝓝 (F (a/(p-1)))) ∧ 0 < F (a/(p-1)) := by
  refine ⟨?_,Real.exp_pos _⟩
  exact ((Real.continuous_exp.comp continuous_neg).continuousAt.tendsto).comp (power_finite_limit a hp)

#print axioms eventual_positive_hazard
#print axioms eventual_hazard_extinction
#print axioms power_survival_divergence
#print axioms power_survival_finite
#print axioms r1_atTop
#print axioms r1_atBot
#print axioms r2_atTop
#print axioms r2_atBot
#print axioms haz1_integral
#print axioms r1_integral
#print axioms r1_integral_diverges
#print axioms r2_integrable
#print axioms r2_integral_halfline
#print axioms r2_integral_limit
#print axioms cumulative_derivative
#print axioms power_integral
#print axioms power_at_one
#print axioms power_divergence_lt_one
#print axioms power_divergence_one
#print axioms power_divergence
#print axioms power_finite_limit
#print axioms haz1_limit
#print axioms haz2_limit
#print axioms haz2_integral
#print axioms haz1_survival
#print axioms haz2_cumulative_limit
#print axioms haz2_survival_limit
end GKnowledgeLife.Risk
