import Mathlib.Analysis.SpecificLimits.Basic
open Filter Topology
noncomputable section
namespace EconomicAnamnesis

-- A genuine real left-limit, adapted from historical G–Omega ST11
-- (e11039cfa773d28d11de563778097a65326a5e39, formal/ST11/Spectral.lean).
-- It is a mathematical counterexample to universal information preservation;
-- c is arbitrary, and normalization destroys its information.
theorem abel_regularization_loss (c : ℝ) :
    Tendsto (fun r : ℝ => (1-r)*(1/(1-r)+c)) (𝓝[<] (1:ℝ)) (𝓝 1) := by
  have hc : Continuous (fun r : ℝ => 1+(1-r)*c) :=
    continuous_const.add ((continuous_const.sub continuous_id).mul continuous_const)
  have ht := (hc.tendsto 1).mono_left (nhdsWithin_le_nhds (s := Set.Iio (1:ℝ)))
  simp only [sub_self,zero_mul,add_zero] at ht
  apply ht.congr'
  filter_upwards [self_mem_nhdsWithin] with r hr
  have hd : 1-r ≠ 0 := ne_of_gt (sub_pos.mpr (show r < 1 from hr))
  rw [mul_add, mul_one_div, div_self hd]

-- Distinct original functions collapse to the same finite normalized endpoint.
theorem distinct_functions_same_abel_limit :
    (∃ r : ℝ, r < 1 ∧ (1/(1-r)+0 : ℝ) ≠ 1/(1-r)+1) ∧
    Tendsto (fun r : ℝ => (1-r)*(1/(1-r)+0)) (𝓝[<] (1:ℝ)) (𝓝 1) ∧
    Tendsto (fun r : ℝ => (1-r)*(1/(1-r)+1)) (𝓝[<] (1:ℝ)) (𝓝 1) := by
  refine ⟨⟨0, by norm_num, by norm_num⟩, abel_regularization_loss 0, abel_regularization_loss 1⟩

#print axioms abel_regularization_loss
#print axioms distinct_functions_same_abel_limit
end EconomicAnamnesis
