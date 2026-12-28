import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecificLimits.Basic

open Filter Topology
noncomputable section
namespace GKnowledgeLife

def F (s : ℝ) := Real.exp (-s)
theorem f_zero : F 0 = 1 := by simp [F]
theorem f_positive (s : ℝ) : 0 < F s := Real.exp_pos _
theorem f_le_one_iff (s : ℝ) : F s ≤ 1 ↔ 0 ≤ s := by
  unfold F
  rw [← Real.exp_zero, Real.exp_le_exp]
  constructor <;> intro h <;> linarith
theorem f_derivative (s : ℝ) : HasDerivAt F (-F s) s := by
  simpa [F] using (Real.hasDerivAt_exp (-s)).comp s (hasDerivAt_neg s)
theorem f_add (a b : ℝ) : F (a+b) = F a * F b := by
  simp [F, Real.exp_add, mul_comm]
theorem f_neg (s : ℝ) : F (-s) = 1 / F s := by
  simp [F, Real.exp_neg]
theorem f_atTop : Tendsto F atTop (𝓝 0) := by
  unfold F
  exact Real.tendsto_exp_atBot.comp tendsto_neg_atTop_atBot
theorem f_atBot : Tendsto F atBot atTop := by
  unfold F
  exact Real.tendsto_exp_atTop.comp tendsto_neg_atBot_atTop
theorem f_inv (s : ℝ) : -Real.log (F s) = s := by
  simp [F, Real.log_exp]
theorem f_surjective_positive {y : ℝ} (hy : 0 < y) : F (-Real.log y) = y := by
  simp [F, Real.exp_log hy]

-- Hazard survival model: at differentiability points of the cumulative risk.
def S (Λ : ℝ → ℝ) (t : ℝ) := F (Λ t)
theorem survival_derivative {Λ : ℝ → ℝ} {t haz : ℝ}
    (h : HasDerivAt Λ haz t) : HasDerivAt (S Λ) (-haz * S Λ t) t := by
  simpa [S, mul_comm, neg_mul] using (f_derivative (Λ t)).comp t h
theorem hazard_inverse {Λ : ℝ → ℝ} {t haz : ℝ}
    (h : HasDerivAt Λ haz t) : -deriv (S Λ) t / S Λ t = haz := by
  rw [(survival_derivative h).deriv]
  have hs : S Λ t ≠ 0 := ne_of_gt (f_positive _)
  field_simp
theorem cumulative_inverse (Λ : ℝ → ℝ) (t : ℝ) :
    -Real.log (S Λ t) = Λ t := f_inv _
theorem cumulative_divergence {Λ : ℝ → ℝ}
    (h : Tendsto Λ atTop atTop) : Tendsto (S Λ) atTop (𝓝 0) :=
  f_atTop.comp h
theorem cumulative_finite {Λ : ℝ → ℝ} {L : ℝ}
    (h : Tendsto Λ atTop (𝓝 L)) :
    Tendsto (S Λ) atTop (𝓝 (F L)) ∧ 0 < F L := by
  refine ⟨?_, f_positive L⟩
  exact ((Real.continuous_exp.comp continuous_neg).continuousAt.tendsto).comp h
theorem cumulative_zero {Λ : ℝ → ℝ}
    (h : Tendsto Λ atTop (𝓝 0)) : Tendsto (S Λ) atTop (𝓝 1) := by
  simpa only [f_zero] using (cumulative_finite h).1

-- Positive observations always admit a unique logarithmic parameter;
-- the algebraic reparameterization is not prediction or causal identification.
theorem uipec_parameter {A Y Φ : ℝ} (hA : 0 < A) (_hY : 0 < Y)
    (h : Y = A * F Φ) : Φ = -Real.log (Y/A) := by
  have hq : Y/A = F Φ := by
    rw [h]
    field_simp
  rw [hq, f_inv]
theorem uipec_exists {A Y : ℝ} (hA : 0 < A) (hY : 0 < Y) :
    Y = A * F (-Real.log (Y/A)) := by
  rw [f_surjective_positive (div_pos hY hA)]
  field_simp

def C (C0 g : ℝ) (n : ℤ) := C0 * g^n
theorem c_inverse_bridge {C0 g : ℝ} (hC : 0 < C0) (hg : 1 < g) (n : ℤ) :
    C0 / C C0 g n = F ((n : ℝ) * Real.log g) := by
  have hgpos : 0 < g := by linarith
  unfold C F
  rw [Real.exp_neg, ← Real.log_zpow, Real.exp_log (zpow_pos hgpos n)]
  field_simp

def q (g : ℝ) (n : ℕ) := F (Real.log (1 + |(n : ℝ)*Real.log g|))
def q2 (g : ℝ) (n : ℕ) := F (Real.log (1 + ((n : ℝ)*Real.log g)^2))
theorem q_formula (g : ℝ) (n : ℕ) :
    q g n = 1/(1+|(n : ℝ)*Real.log g|) := by
  unfold q F
  rw [Real.exp_neg, Real.exp_log (by positivity)]
  simp only [one_div]
theorem q2_formula (g : ℝ) (n : ℕ) :
    q2 g n = 1/(1+((n : ℝ)*Real.log g)^2) := by
  unfold q2 F
  rw [Real.exp_neg, Real.exp_log (by positivity)]
  simp only [one_div]

#print axioms f_zero
#print axioms f_positive
#print axioms f_le_one_iff
#print axioms f_derivative
#print axioms f_add
#print axioms f_neg
#print axioms f_atTop
#print axioms f_atBot
#print axioms f_inv
#print axioms f_surjective_positive
#print axioms survival_derivative
#print axioms hazard_inverse
#print axioms cumulative_inverse
#print axioms cumulative_divergence
#print axioms cumulative_finite
#print axioms cumulative_zero
#print axioms uipec_parameter
#print axioms uipec_exists
#print axioms c_inverse_bridge
#print axioms q_formula
#print axioms q2_formula
end GKnowledgeLife
