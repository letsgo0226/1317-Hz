import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Basic

open Filter Topology
noncomputable section
namespace GInfinity

def R1 (x : ℝ) : ℝ := 1 / (1 + |x|)
def R2 (x : ℝ) : ℝ := 1 / (1 + x^2)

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

theorem r1_positive (x : ℝ) : 0 < R1 x := by
  unfold R1
  positivity

theorem r2_positive (x : ℝ) : 0 < R2 x := by
  unfold R2
  positivity

def C (C0 g : ℝ) (n : ℤ) := C0 * g^n

theorem c_positive {C0 g : ℝ} (hC : 0 < C0) (hg : 1 < g) (n : ℤ) :
    0 < C C0 g n := mul_pos hC (zpow_pos (by linarith) n)

theorem c_ratio {C0 g : ℝ} (hC : 0 < C0) (hg : 1 < g) (n : ℤ) :
    C C0 g (n+1) / C C0 g n = g := by
  have hg0 : g ≠ 0 := by linarith
  have h : C C0 g n ≠ 0 := ne_of_gt (c_positive hC hg n)
  apply (div_eq_iff h).2
  unfold C
  rw [zpow_add_one₀ hg0]
  ring

theorem normalized_expansion {C0 g : ℝ} (hC : 0 < C0) (n : ℤ) :
    C C0 g n / C0 = g^n := by
  unfold C
  field_simp

theorem log_bridge {C0 g : ℝ} (hC : 0 < C0) (n : ℤ) :
    Real.log (C C0 g n / C0) = (n : ℝ) * Real.log g := by
  rw [normalized_expansion hC, Real.log_zpow]

theorem c_exp {C0 g : ℝ} (hg : 1 < g) (n : ℤ) :
    C C0 g n = C0 * Real.exp ((n : ℝ) * Real.log g) := by
  unfold C
  rw [← Real.log_zpow, Real.exp_log (zpow_pos (by linarith) n)]

theorem log_axis_atTop {g : ℝ} (hg : 1 < g) :
    Tendsto (fun n : ℤ => (n : ℝ) * Real.log g) atTop atTop :=
  tendsto_intCast_atTop_atTop.atTop_mul_const (Real.log_pos hg)

theorem log_axis_atBot {g : ℝ} (hg : 1 < g) :
    Tendsto (fun n : ℤ => (n : ℝ) * Real.log g) atBot atBot := by
  have ht : Tendsto (fun n : ℤ => (n : ℝ)) atBot atBot :=
    tendsto_intCast_atBot_iff.2 tendsto_id
  exact ht.atBot_mul_const (Real.log_pos hg)

theorem c_atTop {C0 g : ℝ} (hC : 0 < C0) (hg : 1 < g) :
    Tendsto (C C0 g) atTop atTop := by
  have h := (Real.tendsto_exp_atTop.comp (log_axis_atTop hg)).const_mul_atTop hC
  exact h.congr (fun n => (c_exp hg n).symm)

theorem c_atBot {C0 g : ℝ} (_hC : 0 < C0) (hg : 1 < g) :
    Tendsto (C C0 g) atBot (𝓝 0) := by
  have h := (Real.tendsto_exp_atBot.comp (log_axis_atBot hg)).const_mul C0
  simpa using h.congr (fun n => (c_exp hg n).symm)

-- A dimensionless logarithmic ratio, not a resource or financial measurement.
def q (C0 g : ℝ) (n : ℤ) := R1 (Real.log (C C0 g n / C0))

theorem q_formula {C0 g : ℝ} (hC : 0 < C0) (n : ℤ) :
    q C0 g n = 1 / (1 + |(n : ℝ) * Real.log g|) := by
  rw [q, log_bridge hC, R1]

theorem q_atTop {C0 g : ℝ} (hC : 0 < C0) (hg : 1 < g) :
    Tendsto (q C0 g) atTop (𝓝 0) := by
  have h := r1_atTop.comp (log_axis_atTop hg)
  exact h.congr (fun n => by simp [q, log_bridge hC])

theorem q_atBot {C0 g : ℝ} (hC : 0 < C0) (hg : 1 < g) :
    Tendsto (q C0 g) atBot (𝓝 0) := by
  have h := r1_atBot.comp (log_axis_atBot hg)
  exact h.congr (fun n => by simp [q, log_bridge hC])

theorem q_even {C0 g : ℝ} (hC : 0 < C0) (n : ℤ) :
    q C0 g (-n) = q C0 g n := by
  rw [q_formula hC, q_formula hC]
  simp [neg_mul]

theorem q_noninjective {C0 g : ℝ} (hC : 0 < C0) :
    ¬ Function.Injective (q C0 g) := by
  intro h
  have e : q C0 g (-1 : ℤ) = q C0 g 1 := q_even hC 1
  have bad := h e
  norm_num at bad

-- A reversible tag retains n explicitly; projection without tag still collides.
def tagged (C0 g : ℝ) (n : ℤ) : ℝ × ℤ := (q C0 g n,n)
def untag (v : ℝ × ℤ) : ℤ := v.2

theorem tag_roundtrip (C0 g : ℝ) (n : ℤ) : untag (tagged C0 g n) = n := rfl

theorem tagged_injective (C0 g : ℝ) : Function.Injective (tagged C0 g) := by
  intro a b h
  exact congrArg untag h

theorem tag_projection_counterexample {C0 g : ℝ} (hC : 0 < C0) :
    (tagged C0 g (-1)).1 = (tagged C0 g 1).1 ∧
    tagged C0 g (-1) ≠ tagged C0 g 1 := by
  exact ⟨q_even hC 1, fun h => by have bad := congrArg untag h; norm_num [untag, tagged] at bad⟩

-- Reciprocal chart identity: purely algebraic away from zeros, no global
-- inverse or complex analytic continuation claim.
theorem reciprocal_chart (w : ℝ) (hw : w ≠ 0) (hd : 1+w^2 ≠ 0) :
    1 / (1 + (1/w)^2) = w^2 / (1+w^2) := by
  field_simp
  ring

#print axioms reciprocal_chart
#print axioms r1_atTop
#print axioms r1_atBot
#print axioms r2_atTop
#print axioms r2_atBot
#print axioms r1_positive
#print axioms r2_positive
#print axioms c_positive
#print axioms c_ratio
#print axioms normalized_expansion
#print axioms log_bridge
#print axioms c_exp
#print axioms log_axis_atTop
#print axioms log_axis_atBot
#print axioms c_atTop
#print axioms c_atBot
#print axioms q_formula
#print axioms q_atTop
#print axioms q_atBot
#print axioms q_even
#print axioms q_noninjective
#print axioms tag_roundtrip
#print axioms tagged_injective
#print axioms tag_projection_counterexample
end GInfinity
