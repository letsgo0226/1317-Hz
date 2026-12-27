import Std

namespace GOntologyST08

-- A fixed point only says the state repeats. Gain compares two states.
def Consistent (f : Nat → Nat) : Prop := ∃ x, f x = x
def Creates (f : Nat → Nat) : Prop := ∃ x, x < f x

theorem consistency_insufficient :
    ¬ (∀ f : Nat → Nat, Consistent f → Creates f) := by
  intro h
  obtain ⟨x, hx⟩ := h (fun x => x) ⟨0, rfl⟩
  exact Nat.lt_irrefl x hx

theorem unique_zero_still_no_gain :
    (∀ x : Nat, (0 = x ↔ x = 0)) ∧ ¬ Creates (fun _ => 0) := by
  constructor
  · intro x
    omega
  · rintro ⟨x, hx⟩
    exact Nat.not_lt_zero x hx

theorem fixed_point_gain (f : Nat → Nat) (x : Nat) (h : f x = x) :
    ¬ x < f x := by
  rw [h]
  exact Nat.lt_irrefl x

-- Even a supplied future signal cannot override a per-step budget constraint.
-- The signal type may contain an entire future history.
theorem no_growth_with_signal {A S : Type} (value : S → Nat)
    (step : A → S → S) (budget : ∀ a s, value (step a s) ≤ value s)
    (signal : Nat → A) (path : Nat → S)
    (evolve : ∀ n, path (n+1) = step (signal n) (path n)) (n : Nat) :
    value (path n) ≤ value (path 0) := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [evolve n]
    exact Nat.le_trans (budget _ _) ih

theorem zero_resources {A S : Type} (value : S → Nat)
    (step : A → S → S) (budget : ∀ a s, value (step a s) ≤ value s)
    (signal : Nat → A) (path : Nat → S)
    (evolve : ∀ n, path (n+1) = step (signal n) (path n))
    (empty : value (path 0) = 0) (n : Nat) : value (path n) = 0 := by
  have h := no_growth_with_signal value step budget signal path evolve n
  omega

-- Two nonnegative accounts. No overdraft, no third account, no fees.
def transfer (now later amount : Nat) : Nat × Nat :=
  if amount ≤ later then (now + amount, later - amount) else (now, later)

theorem transfer_conserves (x y k : Nat) :
    (transfer x y k).1 + (transfer x y k).2 = x + y := by
  unfold transfer
  split
  · change x + k + (y - k) = x + y
    omega
  · rfl

theorem no_funding_from_empty (x k : Nat) : transfer x 0 k = (x, 0) := by
  by_cases h : k = 0
  · subst k
    simp [transfer]
  · have hk : ¬ k ≤ 0 := by omega
    simp [transfer, hk]

-- flow n is the amount received by n from n+1. Index 0 pays nothing.
-- net is signed. The first n accounts exclude the payer of the boundary edge.
def net (flow : Nat → Int) : Nat → Int
  | 0 => flow 0
  | n+1 => flow (n+1) - flow n

def subtotal (flow : Nat → Int) : Nat → Int
  | 0 => net flow 0
  | n+1 => subtotal flow n + net flow (n+1)

theorem boundary_balance (flow : Nat → Int) (n : Nat) :
    subtotal flow n = flow n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [subtotal, ih, net]
    omega

theorem include_last_payer (flow : Nat → Int) (n : Nat) :
    subtotal flow n + (-flow n) = 0 := by
  rw [boundary_balance]
  omega

theorem no_tail_no_surplus (flow : Nat → Int)
    (h : ∃ N, ∀ n, N ≤ n → flow n = 0) :
    ∃ N, ∀ n, N ≤ n → subtotal flow n = 0 := by
  obtain ⟨N, hN⟩ := h
  exact ⟨N, fun n hn => (boundary_balance flow n).trans (hN n hn)⟩

theorem persistent_boundary (n : Nat) :
    subtotal (fun _ => 100) n = 100 ∧ net (fun _ => 100) (n+1) = 0 := by
  constructor
  · exact boundary_balance (fun _ => 100) n
  · simp [net]

end GOntologyST08
#print axioms GOntologyST08.consistency_insufficient
#print axioms GOntologyST08.unique_zero_still_no_gain
#print axioms GOntologyST08.fixed_point_gain
#print axioms GOntologyST08.no_growth_with_signal
#print axioms GOntologyST08.zero_resources
#print axioms GOntologyST08.transfer_conserves
#print axioms GOntologyST08.no_funding_from_empty
#print axioms GOntologyST08.boundary_balance
#print axioms GOntologyST08.include_last_payer
#print axioms GOntologyST08.no_tail_no_surplus
#print axioms GOntologyST08.persistent_boundary
