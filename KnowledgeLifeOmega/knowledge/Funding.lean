import Std
namespace KnowledgeFunding

def readerGap (cost subsidy : Nat) := cost - subsidy

theorem sufficient_subsidy_zero_price (cost subsidy : Nat) (h : cost ≤ subsidy) :
    readerGap cost subsidy = 0 := by unfold readerGap; omega

theorem zero_price_iff_sufficient_subsidy (cost subsidy : Nat) :
    readerGap cost subsidy = 0 ↔ cost ≤ subsidy := by unfold readerGap; omega

theorem zero_price_nonzero_cost : readerGap 10 10 = 0 ∧ (10 : Nat) > 0 := by decide

theorem price_antitone_subsidy (cost s₁ s₂ : Nat) (h : s₁ ≤ s₂) :
    readerGap cost s₂ ≤ readerGap cost s₁ := by unfold readerGap; omega

/-- Discrete eventual zero is a sufficient condition under eventual coverage.
This statement is not a theorem of continuous limit convergence. -/
theorem eventual_coverage_eventual_zero (c s : Nat → Nat) (N : Nat)
    (h : ∀ n, N ≤ n → c n ≤ s n) :
    ∀ n, N ≤ n → readerGap (c n) (s n) = 0 := by
  intro n hn
  exact sufficient_subsidy_zero_price _ _ (h n hn)

def cumulativeNet (fund cost : Nat → Int) : Nat → Int
  | 0 => 0
  | n+1 => cumulativeNet fund cost n + fund n - cost n

def modeledBalance (B : Int) (fund cost : Nat → Int) (n : Nat) : Int :=
  B + cumulativeNet fund cost n

theorem reserve_recurrence (B : Int) (fund cost : Nat → Int) (n : Nat) :
    modeledBalance B fund cost (n+1) = modeledBalance B fund cost n + fund n - cost n := by
  unfold modeledBalance
  rw [cumulativeNet]
  omega

/-- Necessary and sufficient reserve condition, every prefix including zero. -/
theorem reserve_prefix_iff (B : Int) (fund cost : Nat → Int) (horizon : Nat) :
    (∀ n, n ≤ horizon → 0 ≤ modeledBalance B fund cost n) ↔
    (∀ n, n ≤ horizon → - cumulativeNet fund cost n ≤ B) := by
  constructor <;> intro h n hn
  · have z := h n hn
    unfold modeledBalance at z
    omega
  · have z := h n hn
    unfold modeledBalance
    omega

theorem nonnegative_flow_sufficient (B : Int) (fund cost : Nat → Int)
    (hB : 0 ≤ B) (h : ∀ n, cost n ≤ fund n) :
    ∀ n, 0 ≤ modeledBalance B fund cost n := by
  intro n
  induction n with
  | zero => simpa [modeledBalance,cumulativeNet]
  | succ n ih =>
    rw [reserve_recurrence]
    have hz := h n
    omega

theorem zero_fund_positive_cost_shortfall (cost : Nat) (h : 0 < cost) :
    0 < readerGap cost 0 := by unfold readerGap; omega

#print axioms sufficient_subsidy_zero_price
#print axioms zero_price_iff_sufficient_subsidy
#print axioms zero_price_nonzero_cost
#print axioms price_antitone_subsidy
#print axioms eventual_coverage_eventual_zero
#print axioms reserve_recurrence
#print axioms reserve_prefix_iff
#print axioms nonnegative_flow_sufficient
#print axioms zero_fund_positive_cost_shortfall
end KnowledgeFunding
