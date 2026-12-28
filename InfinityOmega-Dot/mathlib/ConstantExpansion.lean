import InfinityLimits
open Filter Topology
namespace GInfinity.Expansion
theorem expansion_both {C0 g:ℝ} (hC:0<C0) (hg:1<g) :
    (∀ n:ℤ,C C0 g (n+1)/C C0 g n=g) ∧
    Tendsto (C C0 g) atTop atTop ∧ Tendsto (C C0 g) atBot (𝓝 0) :=
  ⟨fun n=>c_ratio hC hg n,c_atTop hC hg,c_atBot hC hg⟩
#print axioms expansion_both
end GInfinity.Expansion
