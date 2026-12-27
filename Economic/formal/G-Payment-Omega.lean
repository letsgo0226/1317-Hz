import Std

/- Synthetic, single-currency, one-order ledger. Integers are exact money minor
   units; evidence authentication and external banking are outside this model. -/
namespace GPayment

structure Terms where
  order : Nat
  merchant : Nat
  currency : Nat
  product : Nat
  amount : Nat
  deriving DecidableEq, Repr

structure Receipt where
  order : Nat
  merchant : Nat
  currency : Nat
  product : Nat
  amount : Nat
  deriving DecidableEq, Repr

def receiptMatches (t : Terms) (r : Receipt) : Bool :=
  decide (t.order = r.order ∧ t.merchant = r.merchant ∧
          t.currency = r.currency ∧ t.product = r.product ∧ t.amount = r.amount ∧ 0 < t.amount)

structure Ledger where
  pending : Nat := 0
  available : Nat := 0
  reserved : Nat := 0
  lost : Nat := 0
  transit : Nat := 0
  bank : Nat := 0
  refunded : Nat := 0
  fees : Nat := 0
  gross : Nat := 0
  captured : Bool := false
  released : Bool := false
  fulfilled : Bool := false
  seen : List Nat := []
  deriving DecidableEq, Repr

def zero : Ledger := {}

def accounted (s : Ledger) : Nat :=
  s.pending + s.available + s.reserved + s.lost + s.transit + s.bank + s.refunded + s.fees

def conserved (s : Ledger) : Prop := s.gross = accounted s

inductive Kind where
  | capture (r : Receipt) (fee : Nat)
  | release
  | refund (amount : Nat)
  | disputeOpen (amount : Nat)
  | disputeClose (amount : Nat) (won : Bool)
  | withdrawalFail (amount : Nat)
  | withdrawal (amount fee : Nat) (humanApproved : Bool)
  | settlement (amount : Nat)
  | fulfill
  deriving DecidableEq, Repr

structure Event where
  id : Nat
  authenticated : Bool
  kind : Kind
  deriving DecidableEq, Repr

def delta (t : Terms) (s : Ledger) (k : Kind) : Ledger :=
  match k with
  | .capture r fee =>
    if receiptMatches t r = true ∧ s.captured = false ∧ fee < r.amount then
      { s with pending := s.pending + (r.amount - fee), fees := s.fees + fee, gross := s.gross + r.amount, captured := true }
    else s
  | .release =>
    if s.captured && !s.released then
      { s with pending := 0, available := s.available + s.pending, released := true }
    else s
  | .refund n =>
    if n ≤ s.available then
      { s with available := s.available - n, refunded := s.refunded + n }
    else s
  | .disputeOpen n =>
    if n ≤ s.available then
      { s with available := s.available - n, reserved := s.reserved + n }
    else s
  | .disputeClose n won =>
    if n ≤ s.reserved then
      { s with reserved := s.reserved - n, available := s.available + (if won then n else 0), lost := s.lost + (if won then 0 else n) }
    else s
  | .withdrawalFail n =>
    if n ≤ s.transit then
      { s with transit := s.transit - n, available := s.available + n }
    else s
  | .withdrawal n fee approved =>
    if approved = true ∧ 0 < n ∧ fee ≤ n ∧ n ≤ s.available then
      { s with available := s.available - n, transit := s.transit + (n - fee), fees := s.fees + fee }
    else s
  | .settlement n =>
    if n ≤ s.transit then
      { s with transit := s.transit - n, bank := s.bank + n }
    else s
  | .fulfill =>
    if s.captured && s.released && (s.refunded == 0) && (s.lost == 0) && (s.reserved == 0) then
      { s with fulfilled := true }
    else s

/- Authenticated notifications may consume an ID even when their payload does
   not pass the semantic guard. Unauthenticated notifications consume no ID.
   Seen IDs are scoped to one order, never a global cryptographic assertion. -/
def step (t : Terms) (s : Ledger) (e : Event) : Ledger :=
  if e.authenticated = true ∧ e.id ∉ s.seen then
    { delta t s e.kind with seen := e.id :: s.seen }
  else s

def validDelivery (s : Ledger) : Prop :=
  s.fulfilled = true → s.captured = true ∧ s.released = true

theorem zero_conserved : conserved zero := by rfl

theorem match_requires_exact (t : Terms) (r : Receipt) (h : receiptMatches t r = true) :
    t.order = r.order ∧ t.merchant = r.merchant ∧
    t.currency = r.currency ∧ t.product = r.product ∧ t.amount = r.amount ∧ 0 < t.amount := by
  simpa [receiptMatches] using h

theorem unverified_no_effect (t : Terms) (s : Ledger) (e : Event)
    (h : e.authenticated = false) : step t s e = s := by simp [step, h]

theorem duplicate_no_effect (t : Terms) (s : Ledger) (e : Event)
    (h : e.id ∈ s.seen) : step t s e = s := by simp [step, h]

theorem replay_idempotent (t : Terms) (s : Ledger) (e : Event) :
    step t (step t s e) e = step t s e := by
  unfold step
  split
  · simp
  · simp_all

theorem distinct_payload_same_authenticated_id_rejected
    (t : Terms) (s : Ledger) (e f : Event)
    (he : e.authenticated = true) (hi : f.id = e.id) :
    step t (step t s e) f = step t s e := by
  by_cases h : e.id ∈ s.seen
  · simp [step, he, hi, h]
  · simp [step, he, hi, h]

theorem capture_mismatch_no_credit (t : Terms) (s : Ledger) (r : Receipt) (fee : Nat)
    (h : receiptMatches t r = false) : delta t s (.capture r fee) = s := by
  simp [delta, h]

theorem duplicate_capture_no_credit (t : Terms) (s : Ledger) (r : Receipt) (fee : Nat)
    (h : s.captured = true) : delta t s (.capture r fee) = s := by
  simp [delta, h]

theorem capture_pending_not_available (t : Terms) (s : Ledger) (r : Receipt) (fee : Nat) :
    (delta t s (.capture r fee)).available = s.available := by
  simp [delta]; split <;> rfl

theorem capture_not_deposit (t : Terms) (s : Ledger) (r : Receipt) (fee : Nat) :
    (delta t s (.capture r fee)).bank = s.bank := by
  simp [delta]; split <;> rfl

theorem release_pending_to_available (t : Terms) (s : Ledger)
    (hc : s.captured = true) (hr : s.released = false) :
    (delta t s .release).pending = 0 ∧
    (delta t s .release).available = s.available + s.pending := by
  simp [delta, hc, hr]

theorem withdrawal_needs_approval (t : Terms) (s : Ledger) (n fee : Nat) :
    delta t s (.withdrawal n fee false) = s := by simp [delta]

theorem withdrawal_rejects_overdraft (t : Terms) (s : Ledger) (n fee : Nat)
    (h : s.available < n) :
    delta t s (.withdrawal n fee true) = s := by
  simp [delta, Nat.not_le_of_lt h]

theorem withdrawal_rejects_excess_fee (t : Terms) (s : Ledger) (n fee : Nat)
    (h : n < fee) :
    delta t s (.withdrawal n fee true) = s := by
  simp [delta, Nat.not_le_of_lt h]

theorem withdrawal_not_settlement (t : Terms) (s : Ledger) (n fee : Nat) (a : Bool) :
    (delta t s (.withdrawal n fee a)).bank = s.bank := by
  simp [delta]; split <;> rfl

theorem settlement_requires_transit (t : Terms) (s : Ledger) (n : Nat)
    (h : s.transit < n) : delta t s (.settlement n) = s := by
  simp [delta, Nat.not_le_of_lt h]

theorem settlement_moves_exact_amount (t : Terms) (s : Ledger) (n : Nat)
    (h : n ≤ s.transit) :
    (delta t s (.settlement n)).bank = s.bank + n ∧
    (delta t s (.settlement n)).transit + n = s.transit := by
  simp [delta, h] <;> omega

theorem refund_requires_cover (t : Terms) (s : Ledger) (n : Nat)
    (h : s.available < n) : delta t s (.refund n) = s := by
  simp [delta, Nat.not_le_of_lt h]

theorem refund_exact (t : Terms) (s : Ledger) (n : Nat) (h : n ≤ s.available) :
    (delta t s (.refund n)).available + n = s.available ∧
    (delta t s (.refund n)).refunded = s.refunded + n := by
  simp [delta, h] <;> omega

theorem unconfirmed_no_fulfillment (t : Terms) (s : Ledger)
    (h : s.released = false) : delta t s .fulfill = s := by
  simp [delta, h]

theorem uncaptured_no_fulfillment (t : Terms) (s : Ledger)
    (h : s.captured = false) : delta t s .fulfill = s := by
  simp [delta, h]

theorem refunded_no_new_fulfillment (t : Terms) (s : Ledger)
    (h : 0 < s.refunded) : delta t s .fulfill = s := by
  have hn : s.refunded ≠ 0 := by omega
  simp [delta, hn]

theorem delta_conserved (t : Terms) (s : Ledger) (k : Kind)
    (h : conserved s) : conserved (delta t s k) := by
  cases k <;> simp only [delta] <;> split <;> simp_all [conserved, accounted] <;> try omega
  split <;> simp_all <;> omega

theorem step_conserved (t : Terms) (s : Ledger) (e : Event)
    (h : conserved s) : conserved (step t s e) := by
  unfold step
  split
  · exact delta_conserved t s e.kind h
  · exact h

theorem delta_delivery_safe (t : Terms) (s : Ledger) (k : Kind)
    (h : validDelivery s) : validDelivery (delta t s k) := by
  cases k <;> simp only [delta] <;> split <;> simp_all [validDelivery]

theorem step_delivery_safe (t : Terms) (s : Ledger) (e : Event)
    (h : validDelivery s) : validDelivery (step t s e) := by
  unfold step
  split
  · exact delta_delivery_safe t s e.kind h
  · exact h

def run (t : Terms) (s : Ledger) (events : List Event) : Ledger :=
  events.foldl (step t) s

theorem run_preserves_conservation (t : Terms) (s : Ledger) (events : List Event)
    (h : conserved s) : conserved (run t s events) := by
  induction events generalizing s with
  | nil => exact h
  | cons e es ih => exact ih (step t s e) (step_conserved t s e h)

theorem run_preserves_delivery (t : Terms) (s : Ledger) (events : List Event)
    (h : validDelivery s) : validDelivery (run t s events) := by
  induction events generalizing s with
  | nil => exact h
  | cons e es ih => exact ih (step t s e) (step_delivery_safe t s e h)

theorem capture_fee_exact (t : Terms) (s : Ledger) (r : Receipt) (fee : Nat)
    (hm : receiptMatches t r = true) (hc : s.captured = false) (hf : fee < r.amount) :
    (delta t s (.capture r fee)).pending = s.pending + (r.amount - fee) ∧
    (delta t s (.capture r fee)).fees = s.fees + fee ∧
    (delta t s (.capture r fee)).gross = s.gross + r.amount := by
  simp [delta, hm, hc, hf]

theorem dispute_reserves_not_settles (t : Terms) (s : Ledger) (n : Nat)
    (h : n ≤ s.available) :
    (delta t s (.disputeOpen n)).reserved = s.reserved + n ∧
    (delta t s (.disputeOpen n)).bank = s.bank := by
  simp [delta, h]

theorem dispute_no_fulfillment (t : Terms) (s : Ledger) (h : 0 < s.reserved) :
    delta t s .fulfill = s := by
  have hn : s.reserved ≠ 0 := by omega
  simp [delta, hn]

theorem loss_no_fulfillment (t : Terms) (s : Ledger) (h : 0 < s.lost) :
    delta t s .fulfill = s := by
  have hn : s.lost ≠ 0 := by omega
  simp [delta, hn]

theorem dispute_lost_exact (t : Terms) (s : Ledger) (n : Nat)
    (h : n ≤ s.reserved) :
    (delta t s (.disputeClose n false)).reserved + n = s.reserved ∧
    (delta t s (.disputeClose n false)).lost = s.lost + n := by
  simp [delta, h] <;> omega

theorem failed_withdrawal_restores (t : Terms) (s : Ledger) (n : Nat)
    (h : n ≤ s.transit) :
    (delta t s (.withdrawalFail n)).transit + n = s.transit ∧
    (delta t s (.withdrawalFail n)).available = s.available + n ∧
    (delta t s (.withdrawalFail n)).bank = s.bank := by
  simp [delta, h] <;> omega

theorem no_duplicate_fulfillment_state (t : Terms) (s : Ledger) :
    delta t (delta t s .fulfill) .fulfill = delta t s .fulfill := by
  simp [delta]
  split <;> simp_all

/- Bounded tests are examples not additions to theorem count. -/
def t0 : Terms := ⟨1,2,840,1,1000⟩
def receipt0 : Receipt := ⟨1,2,840,1,1000⟩
def pay0 : Event := ⟨1,true,.capture receipt0 0⟩
def clear0 : Event := ⟨2,true,.release⟩
def deliver0 : Event := ⟨3,true,.fulfill⟩
def refund0 : Event := ⟨4,true,.refund 100⟩
def transfer0 : Event := ⟨5,true,.withdrawal 500 25 true⟩
def settled0 : Event := ⟨6,true,.settlement 475⟩
def exampleLedger : Ledger := run t0 zero [pay0,pay0,clear0,deliver0,refund0,transfer0,settled0]
example : (step t0 zero pay0).pending = 1000 := by decide
example : (step t0 zero pay0).available = 0 := by decide
example : (run t0 zero [pay0,deliver0]).fulfilled = false := by decide
example : (run t0 zero [pay0,clear0,deliver0]).fulfilled = true := by decide
example : (run t0 zero [pay0,clear0,refund0,deliver0]).fulfilled = false := by decide
example : (run t0 zero [pay0,pay0,⟨8,true,.capture receipt0 0⟩]).gross = 1000 := by decide
example : (run t0 zero [⟨8,true,.capture ⟨1,2,901,1,1000⟩ 0⟩]).gross = 0 := by decide
example : (run t0 zero [⟨8,false,.capture receipt0 0⟩]).seen = [] := by decide
example : (run t0 zero [pay0,clear0,⟨5,true,.withdrawal 500 25 false⟩]).available = 1000 := by decide
example : (run t0 zero [pay0,clear0,transfer0]).bank = 0 := by decide
example : exampleLedger.gross = 1000 := by decide
example : exampleLedger.available = 400 := by decide
example : exampleLedger.refunded = 100 := by decide
example : exampleLedger.fees = 25 := by decide
example : exampleLedger.bank = 475 := by decide
example : exampleLedger.transit = 0 := by decide
example : exampleLedger.pending = 0 := by decide
example : conserved exampleLedger := by unfold conserved accounted; decide

#print axioms capture_fee_exact
#print axioms dispute_reserves_not_settles
#print axioms dispute_no_fulfillment
#print axioms loss_no_fulfillment
#print axioms dispute_lost_exact
#print axioms failed_withdrawal_restores
#print axioms no_duplicate_fulfillment_state
#print axioms zero_conserved
#print axioms match_requires_exact
#print axioms unverified_no_effect
#print axioms duplicate_no_effect
#print axioms replay_idempotent
#print axioms distinct_payload_same_authenticated_id_rejected
#print axioms capture_mismatch_no_credit
#print axioms duplicate_capture_no_credit
#print axioms capture_pending_not_available
#print axioms capture_not_deposit
#print axioms release_pending_to_available
#print axioms withdrawal_needs_approval
#print axioms withdrawal_rejects_overdraft
#print axioms withdrawal_rejects_excess_fee
#print axioms withdrawal_not_settlement
#print axioms settlement_requires_transit
#print axioms settlement_moves_exact_amount
#print axioms refund_requires_cover
#print axioms refund_exact
#print axioms unconfirmed_no_fulfillment
#print axioms uncaptured_no_fulfillment
#print axioms refunded_no_new_fulfillment
#print axioms delta_conserved
#print axioms step_conserved
#print axioms delta_delivery_safe
#print axioms step_delivery_safe
#print axioms run_preserves_conservation
#print axioms run_preserves_delivery

end GPayment
