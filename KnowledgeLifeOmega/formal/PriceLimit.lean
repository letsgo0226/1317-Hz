import Mathlib.Analysis.SpecificLimits.Basic
open Filter Topology
noncomputable section
namespace GKnowledgeLife.Price
def netPrice (C S : ℝ → ℝ) (t : ℝ) := max 0 (C t-S t)
theorem price_zero_limit {C S : ℝ → ℝ} {L : ℝ}
    (h : Tendsto (fun t => C t-S t) atTop (𝓝 L)) (hL : L ≤ 0) :
    Tendsto (netPrice C S) atTop (𝓝 0) := by
  have hc : Continuous (fun x : ℝ => max 0 x) := continuous_const.max continuous_id
  have hx := hc.continuousAt.tendsto.comp h
  rw [max_eq_left hL] at hx
  exact hx
theorem no_universal_price_limit :
    ¬ Tendsto (netPrice (fun _ => 1) (fun _ => 0)) atTop (𝓝 0) := by
  intro h
  have h1 : Tendsto (netPrice (fun _ => 1) (fun _ => 0)) atTop (𝓝 1) := by
    have he : netPrice (fun _ => 1) (fun _ => 0) = (fun _ : ℝ => (1:ℝ)) := by
      funext t
      norm_num [netPrice]
    rw [he]
    exact tendsto_const_nhds
  have bad := tendsto_nhds_unique h h1
  norm_num at bad
#print axioms price_zero_limit
#print axioms no_universal_price_limit
end GKnowledgeLife.Price
