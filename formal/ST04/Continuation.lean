import Mathlib

open Filter Topology
namespace GAC

def block (a : ℕ → ℂ) (N : ℕ) (z : ℂ) : ℂ :=
  ∑ i ∈ Finset.range N, a i * z ^ i

-- Complex division here is a mathematical definition, not a computable program.
noncomputable def F (a : ℕ → ℂ) (N : ℕ) (z : ℂ) : ℂ :=
  block a N z / (1 - z ^ N)

variable (a : ℕ → ℂ) (N : ℕ)

theorem polynomial_at (z : ℂ) : AnalyticAt ℂ (block a N) z := by
  unfold block
  fun_prop

theorem extension (z : ℂ) : MeromorphicAt (F a N) z := by
  have h : AnalyticAt ℂ (fun w : ℂ => 1 - w ^ N) z := by fun_prop
  exact (polynomial_at a N z).meromorphicAt.div h.meromorphicAt

theorem regular (z : ℂ) (h : 1 - z ^ N ≠ 0) : AnalyticAt ℂ (F a N) z := by
  have d : AnalyticAt ℂ (fun w : ℂ => 1 - w ^ N) z := by fun_prop
  exact (polynomial_at a N z).div d h

-- The kth summand is the entire kth block of N coefficients.
theorem block_series (hN : 0 < N) (z : ℂ) (hz : ‖z‖ < 1) :
    HasSum (fun k : ℕ => block a N z * (z ^ N) ^ k) (F a N z) := by
  have h : ‖z ^ N‖ < 1 := by
    rw [norm_pow]
    exact pow_lt_one₀ (norm_nonneg _) hz hN.ne'
  simpa only [F, div_eq_mul_inv] using
    (hasSum_geometric_of_norm_lt_one h).mul_left (block a N z)

theorem polynomial_deriv (n : ℕ) :
    iteratedDeriv n (block a N) 0 =
      if n < N then a n * (n.factorial : ℂ) else 0 := by
  induction N with
  | zero =>
    have h : block a 0 = fun z : ℂ => (0 : ℂ) * z ^ 0 := by
      ext z
      simp [block]
    rw [h, iteratedDeriv_const_mul_field]
    simp
  | succ m ih =>
    have h : block a (m+1) = block a m + (fun z : ℂ => a m * z ^ m) := by
      funext z
      simp [block, Finset.sum_range_succ]
    have hd : ContDiffAt ℂ n (block a m) 0 :=
      (polynomial_at a m 0).contDiffAt
    rw [h, iteratedDeriv_add hd (by fun_prop), ih, iteratedDeriv_const_mul_field,
      iteratedDeriv_fun_pow_zero]
    by_cases e : n = m
    · subst m
      simp
    · have he : n < m + 1 ↔ n < m := by omega
      simp [e, he]

theorem recovery {n : ℕ} (hn : n < N) :
    iteratedDeriv n (F a N) 0 / (n.factorial : ℂ) = a n := by
  have hp : N ≠ 0 := by omega
  have hd : (1 : ℂ) - 0 ^ N ≠ 0 := by simp [hp]
  have hnear : ∀ᶠ z : ℂ in 𝓝 0, 1 - z ^ N ≠ 0 :=
    (show ContinuousAt (fun z : ℂ => 1 - z ^ N) 0 by fun_prop).eventually_ne hd
  have he : F a N =ᶠ[𝓝 0] block a N + ((fun z : ℂ => z ^ N) * F a N) := by
    filter_upwards [hnear] with z hz
    simp only [Pi.add_apply, Pi.mul_apply, F]
    field_simp
    ring
  have hf : ContDiffAt ℂ n (F a N) 0 := (regular a N 0 hd).contDiffAt
  have hx : ContDiffAt ℂ n (fun z : ℂ => z ^ N) 0 := by fun_prop
  have hb : ContDiffAt ℂ n (block a N) 0 := (polynomial_at a N 0).contDiffAt
  have ht : iteratedDeriv n ((fun z : ℂ => z ^ N) * F a N) 0 = 0 := by
    rw [iteratedDeriv_mul hx hf]
    apply Finset.sum_eq_zero
    intro i hi
    have hi' := Finset.mem_range.mp hi
    have hne : i ≠ N := by omega
    rw [iteratedDeriv_fun_pow_zero]
    simp [hne]
  have hprod : ContDiffAt ℂ n ((fun z : ℂ => z ^ N) * F a N) 0 := hx.mul hf
  rw [he.iteratedDeriv_eq n, iteratedDeriv_add hb hprod, ht,
    polynomial_deriv, add_zero]
  split_ifs
  exact mul_div_cancel_right₀ _ (by exact_mod_cast Nat.factorial_ne_zero n)

-- A chain keeps the arrival germ, not just a value at a point.
inductive Chain (D : Set ℂ) (f : ℂ → ℂ) : ℂ → (ℂ → ℂ) → Prop where
  | start : Chain D f 0 f
  | step {x y : ℂ} {g h : ℂ → ℂ} {U : Set ℂ} :
    Chain D f x g → IsOpen U → IsPreconnected U → U ⊆ D →
    x ∈ U → y ∈ U → AnalyticOnNhd ℂ h U → h =ᶠ[𝓝 x] g → Chain D f y h

theorem chain_unique {D : Set ℂ} {f g : ℂ → ℂ} {y : ℂ}
    (hf : AnalyticOnNhd ℂ f D) (c : Chain D f y g) : g =ᶠ[𝓝 y] f := by
  induction c with
  | start => exact Filter.EventuallyEq.rfl
  | step prev ho hc hs hx hy hh he ih =>
    have eq := hh.eqOn_of_preconnected_of_eventuallyEq (hf.mono hs) hc hx (he.trans ih)
    filter_upwards [ho.mem_nhds hy] with z hz
    exact eq hz

theorem closed_recovery {g : ℂ → ℂ} {n : ℕ} (hn : n < N)
    (c : Chain {z : ℂ | 1 - z ^ N ≠ 0} (F a N) 0 g) :
    iteratedDeriv n g 0 / (n.factorial : ℂ) = a n := by
  have he := chain_unique (fun z hz => regular a N z hz) c
  rw [he.iteratedDeriv_eq n, recovery a N hn]

end GAC

-- The CI harness appends a literal array of 1317 bytes and checks its size by decide.
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000
