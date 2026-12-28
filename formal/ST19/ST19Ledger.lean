import Std

namespace ST19Ledger

/-- A finite-step bookkeeping recurrence, not a physical money creation law. -/
def FlowRecurrence (b : Nat → Nat) (a : Nat) : Prop :=
  ∀ n, b (n + 1) = b n + a

theorem periodic_transfer_accumulation (b : Nat → Nat) (a : Nat)
    (h : FlowRecurrence b a) (n : Nat) :
    b n = b 0 + n * a := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [h n, ih, Nat.succ_mul]
    omega

/-- Unbounded positive arithmetic flow contradicts a uniform finite balance cap. -/
theorem infinite_flow_boundary (b : Nat → Nat) (a cap : Nat)
    (hflow : FlowRecurrence b a) (ha : 0 < a) :
    ¬ (∀ n, b n ≤ cap) := by
  intro hc
  have h1 : cap + 1 ≤ (cap + 1) * a := by
    calc
      cap + 1 = (cap + 1) * 1 := by simp
      _ ≤ (cap + 1) * a := Nat.mul_le_mul_left _ (by omega)
  have h2 := periodic_transfer_accumulation b a hflow (cap + 1)
  have h3 := hc (cap + 1)
  omega

/-- Transfers redistribute a closed two-account ledger; amount need not be positive
for algebraic conservation, but legitimate funded transfers need separate constraints. -/
theorem closed_ledger_conservation (payer receiver amount : Int) :
    (payer - amount) + (receiver + amount) = payer + receiver := by omega

def funded (payer amount : Nat) : Prop := amount ≤ payer

theorem zero_capital_no_funded_transfer (amount : Nat)
    (h : funded 0 amount) : amount = 0 := by
  unfold funded at h
  omega

/-- Valid external receipt evidence is deliberately separate from knowledge.
The Boolean gate is an abstract model, not a real provider certification procedure. -/
def creditAmount (_perfectInformation receiptEvidence : Bool) (amount : Nat) : Nat :=
  if receiptEvidence then amount else 0

theorem perfect_information_no_payment (amount : Nat) :
    creditAmount true false amount = 0 := by
  rfl

/-- Positive net income is sufficient for balance growth given an actual credited
income and all relevant modeled costs; the premises are not inferred from a quine. -/
theorem positive_net_income_growth (before income cost : Int)
    (h : cost < income) :
    before < before + income - cost := by omega

/-- A finite reserve and positive per-transfer amount bound funded transfers,
assuming no reserve replenishment. -/
theorem finite_reserve_exhaustion (reserve amount n : Nat)
    (ha : 0 < amount) (hfund : n * amount ≤ reserve) :
    n ≤ reserve := by
  have hn : n ≤ n * amount := by
    calc
      n = n * 1 := by simp
      _ ≤ n * amount := Nat.mul_le_mul_left _ (by omega)
  omega

/-- In a complete closed redistributive cycle, if the payer returns to its
initial balance, conservation forces recipient balance to return as well. -/
theorem complete_cycle_no_strict_growth
    (payer0 receiver0 payer1 receiver1 : Int)
    (hconserve : payer1 + receiver1 = payer0 + receiver0)
    (hreturn : payer1 = payer0) :
    ¬ (receiver0 < receiver1) := by omega

#print axioms periodic_transfer_accumulation
#print axioms infinite_flow_boundary
#print axioms closed_ledger_conservation
#print axioms zero_capital_no_funded_transfer
#print axioms perfect_information_no_payment
#print axioms positive_net_income_growth
#print axioms finite_reserve_exhaustion
#print axioms complete_cycle_no_strict_growth
end ST19Ledger
