import InfinityLimits
open Filter Topology
namespace GInfinity.Regularization
theorem both_regularizers :
    Tendsto R1 atTop (𝓝 0) ∧ Tendsto R1 atBot (𝓝 0) ∧
    Tendsto R2 atTop (𝓝 0) ∧ Tendsto R2 atBot (𝓝 0) :=
  ⟨r1_atTop,r1_atBot,r2_atTop,r2_atBot⟩
#print axioms both_regularizers
end GInfinity.Regularization
