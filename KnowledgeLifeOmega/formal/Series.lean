import Mathlib.Analysis.PSeries
import Mathlib.Analysis.SpecialFunctions.Log.Basic
noncomputable section
namespace GKnowledgeLife.Series

def q (g : ℝ) (n : ℕ) := 1/(1+|(n : ℝ)*Real.log g|)
def q2 (g : ℝ) (n : ℕ) := 1/(1+((n : ℝ)*Real.log g)^2)

-- One-step index begins at n=1. Positive c = log(g).
theorem q_harmonic_lower_bound {g : ℝ} (hg : 1 < g) (n : ℕ) :
    1/((n+1 : ℕ) : ℝ) ≤ (1+Real.log g) * q g (n+1) := by
  have hc := Real.log_pos hg
  have hm : 1 ≤ ((n+1 : ℕ) : ℝ) := by norm_num
  have hp : 0 < ((n+1 : ℕ) : ℝ) := by linarith
  have hs : 0 ≤ ((n+1 : ℕ) : ℝ)*Real.log g := by positivity
  unfold q
  rw [abs_of_nonneg hs, mul_one_div]
  apply (div_le_div_iff₀ hp (by positivity)).2
  nlinarith [mul_nonneg (sub_nonneg.mpr hm) hc.le]

theorem q_divergent {g : ℝ} (hg : 1 < g) :
    ¬ Summable (fun n : ℕ => q g (n+1)) := by
  intro h
  have h' := h.mul_left (1+Real.log g)
  have hharm : Summable (fun n : ℕ => 1/((n+1 : ℕ) : ℝ)) :=
    h'.of_nonneg_of_le (fun n => by positivity) (q_harmonic_lower_bound hg)
  exact Real.not_summable_one_div_natCast ((summable_nat_add_iff 1).mp hharm)

theorem q2_square_upper_bound {g : ℝ} (hg : 1 < g) (n : ℕ) :
    q2 g (n+1) ≤ (1/Real.log g ^ 2) * (1/((n+1 : ℕ) : ℝ)^2) := by
  have hc := Real.log_pos hg
  have hp : 0 < ((n+1 : ℕ) : ℝ) := by positivity
  unfold q2
  rw [div_mul_div_comm]
  apply (div_le_div_iff₀ (by positivity) (by positivity)).2
  ring_nf
  linarith

theorem q2_convergent {g : ℝ} (hg : 1 < g) :
    Summable (fun n : ℕ => q2 g (n+1)) := by
  have hs : Summable (fun n : ℕ => 1/(n:ℝ)^2) :=
    Real.summable_one_div_nat_pow.mpr (by decide)
  have h' := ((summable_nat_add_iff 1).mpr hs).mul_left (1/Real.log g^2)
  exact h'.of_nonneg_of_le (fun n => by unfold q2; positivity) (q2_square_upper_bound hg)

#print axioms q_harmonic_lower_bound
#print axioms q_divergent
#print axioms q2_square_upper_bound
#print axioms q2_convergent
end GKnowledgeLife.Series
