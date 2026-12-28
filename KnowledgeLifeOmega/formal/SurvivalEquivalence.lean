import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecificLimits.Basic
open Filter Topology
noncomputable section
namespace GKnowledgeLife.Equivalence
def S (Λ : ℝ → ℝ) (t : ℝ) := Real.exp (-Λ t)
-- Exact analytic iff under the specified transform; no dichotomy assumption needed.
theorem positive_survival_iff_finite_cumulative (Λ : ℝ → ℝ) :
    (∃ s : ℝ, 0 < s ∧ Tendsto (S Λ) atTop (𝓝 s)) ↔
    (∃ L : ℝ, Tendsto Λ atTop (𝓝 L)) := by
  constructor
  · rintro ⟨s,hs,h⟩
    refine ⟨-Real.log s, ?_⟩
    have hh := (Real.continuousAt_log (ne_of_gt hs)).tendsto.comp h
    have hneg := hh.neg
    simpa [S, Function.comp_def] using hneg
  · rintro ⟨L,h⟩
    refine ⟨Real.exp (-L), Real.exp_pos _, ?_⟩
    exact ((Real.continuous_exp.comp continuous_neg).continuousAt.tendsto).comp h
#print axioms positive_survival_iff_finite_cumulative
end GKnowledgeLife.Equivalence
