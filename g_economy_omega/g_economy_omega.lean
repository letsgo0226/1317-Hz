import Std
namespace GEconomy
structure PolicyState where
  core : Nat
  auth : Bool
  freeCore : Bool
  privateData : Nat
  spent : Nat
  budget : Nat
def spend (s : PolicyState) (n : Nat) : PolicyState :=
  if s.auth = true ∧ s.spent+n ≤ s.budget then {s with spent := s.spent+n} else s
theorem ImmutableCoreInvariant (s : PolicyState) (n : Nat) : (spend s n).core = s.core := by
  unfold spend; split <;> rfl
theorem AuthorizationInvariant (s : PolicyState) (n : Nat) (h : s.auth = false) : spend s n = s := by
  unfold spend; simp [h]
theorem AccessPolicyInvariant (s : PolicyState) (n : Nat) (h : s.freeCore = true) : (spend s n).freeCore = true := by
  unfold spend; split <;> exact h
theorem DataProtectionInvariant (s : PolicyState) (n : Nat) : (spend s n).privateData = s.privateData := by
  unfold spend; split <;> rfl
theorem AccountingIdentity (gross refunds fees operating reserve withdrawal : Int) :
  let net := gross-refunds-fees-operating-reserve-withdrawal
  net+refunds+fees+operating+reserve+withdrawal=gross := by
  simp; omega
theorem BudgetConstraint (s : PolicyState) (n : Nat) (h : s.spent ≤ s.budget) :
    (spend s n).spent ≤ (spend s n).budget := by
  unfold spend
  split
  · rename_i h'
    exact h'.2
  · exact h
#print axioms ImmutableCoreInvariant
#print axioms AuthorizationInvariant
#print axioms AccessPolicyInvariant
#print axioms DataProtectionInvariant
#print axioms AccountingIdentity
#print axioms BudgetConstraint
end GEconomy
