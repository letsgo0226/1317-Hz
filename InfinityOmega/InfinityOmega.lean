import Mathlib

namespace InfinityOmega

noncomputable section

def regularize (x : ℝ) : ℝ := 1 / (1 + |x|)

theorem regularize_even (x : ℝ) :
    regularize (-x) = regularize x := by
  simp [regularize]

theorem regularize_pos (x : ℝ) : 0 < regularize x := by
  unfold regularize
  positivity

def capacity (c g : ℝ) (n : ℤ) : ℝ := c * g ^ n

theorem capacity_step (c g : ℝ) (hg : g ≠ 0) (n : ℤ) :
    capacity c g (n + 1) = capacity c g n * g := by
  simp [capacity, zpow_add₀ hg, mul_assoc]

def bridge (g : ℝ) (n : ℤ) : ℝ :=
  regularize ((n : ℝ) * Real.log g)

theorem bridge_even (g : ℝ) (n : ℤ) :
    bridge g (-n) = bridge g n := by
  simp [bridge, neg_mul, regularize_even]

-- Explicit epsilon bound, valid in either direction.
theorem regularize_bound (x ε : ℝ) (he : 0 < ε)
    (hx : 1 / ε < |x|) : regularize x < ε := by
  have h := (div_lt_iff₀ he).mp hx
  have hd : 0 < 1 + |x| := by positivity
  unfold regularize
  apply (div_lt_iff₀ hd).2
  nlinarith

theorem bridge_bound (g : ℝ) (n : ℤ) (ε : ℝ)
    (he : 0 < ε) (hn : 1 / ε < |(n : ℝ) * Real.log g|) :
    bridge g n < ε :=
  regularize_bound _ _ he hn

-- Shared observations do not imply equality of underlying states.
theorem regularize_not_injective : ¬ Function.Injective regularize := by
  intro h
  have e : regularize (-1) = regularize 1 := regularize_even 1
  have bad := h e
  norm_num at bad

end
end InfinityOmega
