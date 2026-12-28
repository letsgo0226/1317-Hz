import Std
namespace InfinityResource
theorem finite_work (done budget unit : Nat) (hu:0<unit) (h:done*unit≤budget) :
    done ≤ budget/unit := (Nat.le_div_iff_mul_le hu).2 h
theorem finite_host_no_infinite_steps (budget:Nat) :
    ¬ ∀ n:Nat,n≤budget := by
  intro h
  have h1:=h (budget+1)
  omega
theorem finite_rate_bound (time rate done:Nat) (h:done≤time*rate) : ¬ time*rate<done := by omega
theorem fork_no_budget_mint (p a b fee:Nat) (h:a+b+fee≤p) : a+b≤p := by omega
theorem no_zero_resource (n:Nat) (h:n≤0) : n=0 := by omega
#print axioms finite_work
#print axioms finite_host_no_infinite_steps
#print axioms finite_rate_bound
#print axioms fork_no_budget_mint
#print axioms no_zero_resource
end InfinityResource
