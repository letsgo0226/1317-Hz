import «G-Payment-Omega»
import «G-Fiscal-Omega»
import «G-Lingua-Omega»

namespace GEconomic

/- Model integration: source codec, independent bank evidence, discrete cash-flow
   stability. No assertion that a computational encoding generates wealth. -/
theorem core_codec_roundtrip (bs : List GLingua.Byte) :
    GLingua.decode bs.length (GLingua.encode bs) = some bs :=
  GLingua.decode_encode bs

structure BankEvidence where
  authenticated : Bool
  independent : Bool
  accountMatch : Bool
  orderMatch : Bool
  currency : Nat
  expectedCurrency : Nat
  observedAmount : Nat
  expectedAmount : Nat
  deriving DecidableEq, Repr

def settlementReady (e : BankEvidence) : Bool :=
  e.authenticated && e.independent && e.accountMatch && e.orderMatch &&
  decide (e.currency = e.expectedCurrency ∧
    e.observedAmount = e.expectedAmount ∧ 0 < e.observedAmount)

theorem bank_evidence_all_conditions (e : BankEvidence) :
    settlementReady e = true ↔
    e.authenticated = true ∧ e.independent = true ∧
    e.accountMatch = true ∧ e.orderMatch = true ∧
    e.currency = e.expectedCurrency ∧ e.observedAmount = e.expectedAmount ∧
    0 < e.observedAmount := by
  simp [settlementReady,and_assoc]

def verifiedSettlement (t : GPayment.Terms) (s : GPayment.Ledger)
    (eventId : Nat) (e : BankEvidence) : GPayment.Ledger :=
  if settlementReady e then
    GPayment.step t s ⟨eventId,true,.settlement e.observedAmount⟩
  else s

theorem no_independent_bank_evidence_no_settlement
    (t : GPayment.Terms) (s : GPayment.Ledger) (id : Nat) (e : BankEvidence)
    (h : e.independent = false) : verifiedSettlement t s id e = s := by
  simp [verifiedSettlement,settlementReady,h]

theorem mismatched_bank_amount_no_settlement
    (t : GPayment.Terms) (s : GPayment.Ledger) (id : Nat) (e : BankEvidence)
    (h : e.observedAmount ≠ e.expectedAmount) :
    verifiedSettlement t s id e = s := by
  simp [verifiedSettlement,settlementReady,h]

theorem mismatched_bank_currency_no_settlement
    (t : GPayment.Terms) (s : GPayment.Ledger) (id : Nat) (e : BankEvidence)
    (h : e.currency ≠ e.expectedCurrency) :
    verifiedSettlement t s id e = s := by
  simp [verifiedSettlement,settlementReady,h]

theorem verified_settlement_conserved
    (t : GPayment.Terms) (s : GPayment.Ledger) (id : Nat) (e : BankEvidence)
    (h : GPayment.conserved s) :
    GPayment.conserved (verifiedSettlement t s id e) := by
  unfold verifiedSettlement
  split
  · exact GPayment.step_conserved _ _ _ h
  · exact h

theorem verified_settlement_replay
    (t : GPayment.Terms) (s : GPayment.Ledger) (id : Nat) (e : BankEvidence) :
    verifiedSettlement t (verifiedSettlement t s id e) id e =
    verifiedSettlement t s id e := by
  by_cases h : settlementReady e = true
  · simp [verifiedSettlement,h,GPayment.replay_idempotent]
  · simp [verifiedSettlement,h]

/-- Distinguish modelled bank credit from pending, available, and in-transit. -/
def confirmedBankCredit (s : GPayment.Ledger) : Nat := s.bank

theorem pending_balance_not_bank_credit (t : GPayment.Terms) (s : GPayment.Ledger)
    (r : GPayment.Receipt) (fee : Nat) :
    confirmedBankCredit (GPayment.delta t s (.capture r fee)) =
    confirmedBankCredit s :=
  GPayment.capture_not_deposit t s r fee

theorem withdrawal_request_not_bank_credit (t : GPayment.Terms) (s : GPayment.Ledger)
    (n fee : Nat) (a : Bool) :
    confirmedBankCredit (GPayment.delta t s (.withdrawal n fee a)) =
    confirmedBankCredit s :=
  GPayment.withdrawal_not_settlement t s n fee a

structure Cashflow where
  settledIncome : Nat
  operating : Nat
  living : Nat
  reserve : Nat
  taxes : Nat
  unexpected : Nat
  deriving DecidableEq, Repr

def cost (c : Cashflow) : Nat :=
  c.operating + c.living + c.reserve + c.taxes + c.unexpected

def net (c : Cashflow) : Int := (c.settledIncome : Int) - (cost c : Int)

def wealthStep (c : Cashflow) (w : Int) : Int := w + net c

theorem wealth_step_conservation (c : Cashflow) (w : Int) :
    wealthStep c w + (cost c : Int) = w + (c.settledIncome : Int) := by
  simp [wealthStep,net]; omega

theorem exact_stability_iff (c : Cashflow) (w : Int) :
    wealthStep c w = w ↔ c.settledIncome = cost c := by
  unfold wealthStep net
  omega

theorem one_period_sustainable_iff (c : Cashflow) (w : Int) :
    w ≤ wealthStep c w ↔ cost c ≤ c.settledIncome := by
  unfold wealthStep net
  omega

theorem reserve_floor_preserved (c : Cashflow) (w floor : Int)
    (hw : floor ≤ w) (hf : cost c ≤ c.settledIncome) : floor ≤ wealthStep c w := by
  have h := (one_period_sustainable_iff c w).2 hf
  omega

def wealthRun (c : Cashflow) (w : Int) : Nat → Int
  | 0 => w
  | n+1 => wealthStep c (wealthRun c w n)

theorem wealth_constant_iff (c : Cashflow) (w : Int) :
    (∀ n, wealthRun c w n = w) ↔ c.settledIncome = cost c := by
  constructor
  · intro h
    have h1 := h 1
    exact (exact_stability_iff c w).1 h1
  · intro h n
    induction n with
    | zero => rfl
    | succ n ih =>
        rw [wealthRun, ih]
        exact (exact_stability_iff c w).2 h

theorem reserve_floor_all_periods (c : Cashflow) (w floor : Int)
    (hw : floor ≤ w) (hf : cost c ≤ c.settledIncome) :
    ∀ n, floor ≤ wealthRun c w n := by
  intro n
  induction n with
  | zero => exact hw
  | succ n ih => exact reserve_floor_preserved c _ floor ih hf

/-- Conditional monotonic repair of a supplied (not observed) budget deficit. -/
def fundingTarget (income required : Nat) : Nat := max income required

theorem funding_target_meets_required (income required : Nat) :
    required ≤ fundingTarget income required := Nat.le_max_right _ _

theorem funding_target_idempotent (income required : Nat) :
    fundingTarget (fundingTarget income required) required =
    fundingTarget income required := by
  unfold fundingTarget
  exact Nat.max_eq_left (Nat.le_max_right _ _)

theorem funding_target_least (income required target : Nat)
    (hi : income ≤ target) (hr : required ≤ target) :
    fundingTarget income required ≤ target := by
  exact Nat.max_le.mpr ⟨hi,hr⟩

example : wealthStep ⟨0,0,20,0,0,0⟩ 100 = 80 := by decide
example : wealthRun ⟨100,20,70,5,4,1⟩ 100 10 = 100 := by decide
example : wealthRun ⟨90,20,70,5,4,1⟩ 100 10 = 0 := by decide
example : settlementReady ⟨true,false,true,true,901,901,100,100⟩ = false := by decide
example : settlementReady ⟨true,true,true,true,840,901,100,100⟩ = false := by decide
example : settlementReady ⟨true,true,true,true,901,901,100,100⟩ = true := by decide

#print axioms core_codec_roundtrip
#print axioms bank_evidence_all_conditions
#print axioms no_independent_bank_evidence_no_settlement
#print axioms mismatched_bank_amount_no_settlement
#print axioms mismatched_bank_currency_no_settlement
#print axioms verified_settlement_conserved
#print axioms verified_settlement_replay
#print axioms pending_balance_not_bank_credit
#print axioms withdrawal_request_not_bank_credit
#print axioms wealth_step_conservation
#print axioms exact_stability_iff
#print axioms one_period_sustainable_iff
#print axioms reserve_floor_preserved
#print axioms wealth_constant_iff
#print axioms reserve_floor_all_periods
#print axioms funding_target_meets_required
#print axioms funding_target_idempotent
#print axioms funding_target_least

end GEconomic
