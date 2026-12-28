import InfinityLimits
open Filter Topology
namespace GInfinity.CommonLimit
theorem common_limit_weak_not_injective {C0 g:ℝ} (hC:0<C0) (hg:1<g) :
    Tendsto (q C0 g) atTop (𝓝 0) ∧
    Tendsto (q C0 g) atBot (𝓝 0) ∧ ¬ Function.Injective (q C0 g) :=
  ⟨q_atTop hC hg,q_atBot hC hg,q_noninjective hC⟩
#print axioms common_limit_weak_not_injective
end GInfinity.CommonLimit

namespace GInfinity.EnrichedLimit
-- A distinct continuous finite-point observation retains sign and magnitude,
-- while its boundary limit still identifies both directions.
noncomputable def enriched (x:ℝ) : ℝ × ℝ := (R2 x, x*R2 x)
noncomputable def recover (z:ℝ × ℝ) : ℝ := z.2/z.1
theorem enriched_roundtrip (x:ℝ) : recover (enriched x)=x := by
  simp [recover,enriched,ne_of_gt (r2_positive x)]
theorem enriched_injective : Function.Injective enriched := by
  intro a b h
  exact (enriched_roundtrip a).symm.trans ((congrArg recover h).trans (enriched_roundtrip b))
theorem second_abs_bound (x:ℝ) : |x*R2 x| ≤ 2*R1 x := by
  rw [abs_mul,abs_of_pos (r2_positive x)]
  unfold R1 R2
  rw [mul_one_div,mul_one_div]
  have h1 : 0 < 1+|x| := by positivity
  have h2 : 0 < 1+x^2 := by positivity
  apply (div_le_div_iff₀ h2 h1).2
  nlinarith [sq_abs x, sq_nonneg (|x|-1)]
theorem second_zero {l : Filter ℝ} (h:Tendsto R1 l (𝓝 0)) :
    Tendsto (fun x => x*R2 x) l (𝓝 0) := by
  rw [tendsto_zero_iff_abs_tendsto_zero]
  apply squeeze_zero (fun _ => abs_nonneg _) second_abs_bound
  simpa using h.const_mul (2:ℝ)
theorem enriched_both_limits :
    Tendsto enriched atTop (𝓝 (0,0)) ∧ Tendsto enriched atBot (𝓝 (0,0)) :=
  ⟨r2_atTop.prodMk_nhds (second_zero r1_atTop), r2_atBot.prodMk_nhds (second_zero r1_atBot)⟩
theorem enriched_continuous : Continuous enriched := by
  have hden : Continuous (fun x : ℝ => 1+x^2) := by fun_prop
  have hn : ∀ x:ℝ, 1+x^2 ≠ 0 := fun x => ne_of_gt (by positivity)
  have h : Continuous R2 := continuous_const.div hden hn
  exact h.prodMk (continuous_id.mul h)
noncomputable def indexEnriched (g : ℝ) (n : ℤ) : ℝ × ℝ := enriched ((n : ℝ)*Real.log g)
theorem index_enriched_both {g : ℝ} (hg:1<g) :
    Tendsto (indexEnriched g) atTop (𝓝 (0,0)) ∧
    Tendsto (indexEnriched g) atBot (𝓝 (0,0)) :=
  ⟨enriched_both_limits.1.comp (log_axis_atTop hg),
   enriched_both_limits.2.comp (log_axis_atBot hg)⟩
theorem index_enriched_injective {g : ℝ} (hg:1<g) : Function.Injective (indexEnriched g) := by
  intro a b h
  have he : (a : ℝ)*Real.log g=(b : ℝ)*Real.log g := enriched_injective h
  have eq := mul_right_cancel₀ (ne_of_gt (Real.log_pos hg)) he
  exact_mod_cast eq
#print axioms index_enriched_both
#print axioms index_enriched_injective
#print axioms enriched_continuous
#print axioms enriched_roundtrip
#print axioms enriched_injective
#print axioms second_abs_bound
#print axioms second_zero
#print axioms enriched_both_limits
end GInfinity.EnrichedLimit
