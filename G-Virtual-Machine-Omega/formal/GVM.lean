import Std
namespace GVM

def iter {α : Type} (f : α → α) : Nat → α → α
  | 0,x => x
  | n+1,x => f (iter f n x)

theorem quine_fixed_point {α : Type} (q : α → α) (g : α)
    (h : q g = g) : iter q 1 g = g := h
theorem quine_iteration_invariance {α : Type} (q : α → α) (g : α)
    (h : q g = g) (n : Nat) : iter q n g = g := by
  induction n with
  | zero => rfl
  | succ n ih => simp [iter, ih, h]
theorem mirror_transitivity {α : Type} (q : α → α) (g : α)
    (h : q g = g) (i j : Nat) : iter q i g = iter q j g := by
  rw [quine_iteration_invariance q g h i, quine_iteration_invariance q g h j]

structure VM where
  core : List Nat
  mem : List Nat
  history : List Nat
  deriving DecidableEq, Repr

def tick (v : VM) (x : Nat) : VM :=
  {v with mem := x :: v.mem, history := v.history ++ [x]}

def replay (v : VM) (xs : List Nat) : VM := xs.foldl tick v

theorem virtual_machine_identity (v : VM) (xs : List Nat) :
    (replay v xs).core = v.core := by
  induction xs generalizing v with
  | nil => rfl
  | cons x t ih =>
    change (replay (tick v x) t).core = v.core
    rw [ih]
    rfl

-- Functional independent memories in separate VM values, not OS isolation.
def updateLeft (p : VM × VM) (x : Nat) : VM × VM := (tick p.1 x, p.2)
theorem independent_memory_isolation (p : VM × VM) (x : Nat) :
    (updateLeft p x).2 = p.2 := rfl

def snapshot (v : VM) : List Nat × List Nat × List Nat :=
  (v.core,v.mem,v.history)
def restore (s : List Nat × List Nat × List Nat) : VM :=
  ⟨s.1,s.2.1,s.2.2⟩
theorem snapshot_roundtrip (v : VM) : restore (snapshot v) = v := by
  cases v
  rfl
theorem restore_preserves_state (v : VM) :
    (restore (snapshot v)).mem = v.mem ∧ (restore (snapshot v)).history = v.history := by
  rw [snapshot_roundtrip]
  exact ⟨rfl,rfl⟩

def fork (v : VM) (a b : Nat) : VM × VM := (tick v a,tick v b)
theorem fork_shared_history (v : VM) (a b : Nat) :
    (fork v a b).1.history = v.history ++ [a] ∧
    (fork v a b).2.history = v.history ++ [b] := ⟨rfl,rfl⟩

-- A relational replay specification determines a unique output for the same inputs.
inductive Replay : VM → List Nat → VM → Prop where
  | nil (v : VM) : Replay v [] v
  | cons (v : VM) (x : Nat) (xs : List Nat) (out : VM) :
      Replay (tick v x) xs out → Replay v (x::xs) out

theorem replay_determinism {v : VM} {xs : List Nat} {a b : VM}
    (ha : Replay v xs a) (hb : Replay v xs b) : a = b := by
  induction ha generalizing b with
  | nil => cases hb; rfl
  | cons v x xs out h ih =>
    cases hb with
    | cons _ _ _ _ h2 => exact ih h2

-- An asset ID is registered at most once in the global registry.
def mint (ids : List Nat) (id : Nat) : List Nat :=
  if id ∈ ids then ids else id :: ids
theorem no_duplicate_asset (ids : List Nat) (id : Nat) (h : ids.Nodup) :
    (mint ids id).Nodup ∧ mint (mint ids id) id = mint ids id := by
  by_cases hi : id ∈ ids
  · simp [mint,hi,h]
  · simp [mint,hi,h]

structure Ledger where
  ids : List Nat
  bal : Int
  deriving DecidableEq, Repr
def credit (l : Ledger) (id : Nat) (x : Int) : Ledger :=
  if id ∈ l.ids then l else ⟨id :: l.ids,l.bal+x⟩
theorem no_duplicate_credit (l : Ledger) (id : Nat) (a b : Int) :
    credit (credit l id a) id b = credit l id a := by
  by_cases hi : id ∈ l.ids <;> simp [credit,hi]

-- Internal transfer moves funds, not creates assets. Guard enforces funding.
def transfer (p : Nat × Nat) (n : Nat) : Nat × Nat :=
  if n ≤ p.1 then (p.1 - n,p.2 + n) else p
theorem ledger_conservation (p : Nat × Nat) (n : Nat) :
    (transfer p n).1 + (transfer p n).2 = p.1+p.2 := by
  unfold transfer
  split <;> simp_all
  omega

-- Every finite loop composed solely of conservative internal transfers
-- preserves aggregate assets; in particular any such closed cycle has zero
-- net aggregate gain. Individual account balances may vary.
theorem closed_cycle_zero_net_gain (p : Nat × Nat) (amounts : List Nat) :
    let out := amounts.foldl transfer p
    out.1 + out.2 = p.1 + p.2 := by
  induction amounts generalizing p with
  | nil => rfl
  | cons n tl ih =>
    change (tl.foldl transfer (transfer p n)).1 +
      (tl.foldl transfer (transfer p n)).2 = p.1 + p.2
    rw [ih, ledger_conservation]
theorem zero_capital_no_funded_transfer (recipient n : Nat) (h : 0 < n) :
    transfer (0,recipient) n = (0,recipient) := by
  unfold transfer
  have hn : ¬ n ≤ 0 := by omega
  simp [hn]

-- One paid unit per successful step, at most initial available units.
def reserve (initial steps : Nat) : Nat := initial - steps
theorem finite_reserve_exhaustion (initial steps : Nat) (h : initial ≤ steps) :
    reserve initial steps = 0 := by
  simp [reserve, Nat.sub_eq_zero_of_le h]
-- Any fixed finite reserve fails to provide one positive unit for every step.
theorem infinite_boundary_condition (initial : Nat) :
    ¬ ∀ n, 0 < reserve initial n := by
  intro h
  have bad := h initial
  simp [reserve] at bad

-- Append-only history; past cannot be changed by this update.
theorem temporal_consistency (v : VM) (x : Nat) :
    ∃ tail : List Nat, (tick v x).history = v.history ++ tail :=
  ⟨[x], rfl⟩

-- Constructive example, not universal fixed-point existence.
theorem fixed_point_existence : ∃ n : Nat, n / 2 = n :=
  ⟨0,rfl⟩

-- Hartley exponent model: learning k independent bits reduces the number
-- of remaining bits from n to n-k, assuming those bits really are learned.
theorem conditional_entropy_reduction (n k : Nat) (h₁ : 0 < k) (h₂ : k ≤ n) :
    n-k < n ∧ 2^(n-k) < 2^n := by
  have lt : n-k < n := by omega
  exact ⟨lt,Nat.pow_lt_pow_right (by decide : 1 < 2) lt⟩
theorem information_acquisition_bound (n : Nat) (codes : List Nat)
    (distinct : codes.Nodup) (bounded : ∀ x ∈ codes, x < 2^n) :
    codes.length ≤ 2^n := by
  have sub : codes ⊆ List.range (2^n) := fun x hx => List.mem_range.mpr (bounded x hx)
  simpa using distinct.length_le_of_subset sub

-- Prediction writes only a separate channel; not a payment confirmation.
structure Record where
  ledger : Ledger
  forecast : Int
  deriving DecidableEq, Repr
def predict (r : Record) (x : Int) : Record := {r with forecast := x}
theorem prediction_neutrality (r : Record) (x : Int) :
    (predict r x).ledger = r.ledger := rfl

theorem positive_net_income_growth (bal receipts costs : Int) (h : costs < receipts) :
    bal < bal + receipts - costs := by omega

structure Control where
  ledger : Ledger
  terminated : Bool
  deriving DecidableEq, Repr
def guardedCredit (s : Control) (authorized : Bool) (id : Nat) (x : Int) : Control :=
  if authorized && !s.terminated then {s with ledger := credit s.ledger id x} else s
theorem unauthorized_action_invariance (s : Control) (id : Nat) (x : Int) :
    guardedCredit s false id x = s := by simp [guardedCredit]
def shutdown (s : Control) : Control := {s with terminated := true}
theorem safe_shutdown (s : Control) (events : List (Nat × Int)) :
    events.foldl (fun a e => guardedCredit a true e.1 e.2) (shutdown s) = shutdown s := by
  induction events with
  | nil => rfl
  | cons e tl ih =>
    change tl.foldl (fun a e => guardedCredit a true e.1 e.2)
        (guardedCredit (shutdown s) true e.1 e.2) = shutdown s
    simp only [guardedCredit, shutdown, Bool.not_true, Bool.and_false, Bool.false_eq_true,
      ite_false]
    exact ih

def ledgerSnap (l : Ledger) : List Nat × Int := (l.ids,l.bal)
def ledgerRestore (p : List Nat × Int) : Ledger := ⟨p.1,p.2⟩
theorem recovery_preserves_ledger (l : Ledger) : ledgerRestore (ledgerSnap l) = l := by
  cases l; rfl

-- Simulation holdings and actual holdings occupy distinct model fields.
structure Dual where
  simulated : Int
  actual : Int
  deriving DecidableEq, Repr
def simulate (d : Dual) (gain : Int) : Dual := {d with simulated := d.simulated+gain}
theorem simulation_reality_separation (d : Dual) (gain : Int) :
    (simulate d gain).actual = d.actual := rfl

-- Without external receipts and with nonnegative costs no positive net gain.
theorem external_value_requirement (receipts cost : Int) (hc : 0 ≤ cost)
    (hg : 0 < receipts-cost) : 0 < receipts := by omega

structure Bridge (A B : Type) (fa : A → A) (fb : B → B) where
  relates : A → B → Prop
  commute : ∀ a b, relates a b → relates (fa a) (fb b)
theorem embodiment_requires_bridge {A B : Type} (fa : A → A) (fb : B → B)
    (bridge : Bridge A B fa fb) (a : A) (b : B) (h : bridge.relates a b) :
    ∀ n, bridge.relates (iter fa n a) (iter fb n b) := by
  intro n
  induction n with
  | zero => exact h
  | succ n ih => exact bridge.commute _ _ ih

-- Evidence is a Boolean in this abstraction, assumed supplied by a trusted
-- separately authorized verifier; not forged or automatically granted.
def settle (l : Ledger) (evidence authorized : Bool) (id : Nat) (x : Int) : Ledger :=
  if evidence && authorized then credit l id x else l
theorem settlement_requires_evidence (l : Ledger) (evidence authorized : Bool)
    (id : Nat) (x : Int) (h : settle l evidence authorized id x ≠ l) :
    evidence = true ∧ authorized = true := by
  cases evidence <;> cases authorized <;> simp [settle] at h ⊢

-- Feedback spends no more than remaining budget, and denied work changes nothing.
def feedback (r : Nat) (authorized : Bool) (cost : Nat) : Nat × Nat :=
  if authorized && decide (cost ≤ r) then (r-cost,cost) else (r,0)
theorem economic_feedback_safety (r cost : Nat) (authorized : Bool) :
    (feedback r authorized cost).1 + (feedback r authorized cost).2 = r ∧
    (feedback r authorized cost).2 ≤ r ∧
    (authorized = false → feedback r authorized cost = (r,0)) := by
  cases authorized with
  | false => simp [feedback]
  | true =>
    by_cases h : cost ≤ r
    · simp [feedback,h]
    · simp [feedback,h]

-- Nontrivial examples: duplicated ID cannot create new assets; simulator
-- can report arbitrary gain without changing actual holdings.
example : credit (credit ⟨[],0⟩ 1 7) 1 8 = ⟨[1],7⟩ := by decide
example : (simulate ⟨0,0⟩ 1000).actual = 0 := by decide
example : (transfer (0,10) 1) = (0,10) := by decide
example : reserve 2 3 = 0 := by decide
example : ¬ ∃ n : Nat, n+1=n := by
  rintro ⟨n,h⟩
  omega

#print axioms quine_fixed_point
#print axioms quine_iteration_invariance
#print axioms mirror_transitivity
#print axioms virtual_machine_identity
#print axioms independent_memory_isolation
#print axioms snapshot_roundtrip
#print axioms restore_preserves_state
#print axioms fork_shared_history
#print axioms replay_determinism
#print axioms no_duplicate_asset
#print axioms no_duplicate_credit
#print axioms ledger_conservation
#print axioms closed_cycle_zero_net_gain
#print axioms zero_capital_no_funded_transfer
#print axioms finite_reserve_exhaustion
#print axioms infinite_boundary_condition
#print axioms temporal_consistency
#print axioms fixed_point_existence
#print axioms conditional_entropy_reduction
#print axioms information_acquisition_bound
#print axioms prediction_neutrality
#print axioms positive_net_income_growth
#print axioms unauthorized_action_invariance
#print axioms safe_shutdown
#print axioms recovery_preserves_ledger
#print axioms simulation_reality_separation
#print axioms external_value_requirement
#print axioms embodiment_requires_bridge
#print axioms settlement_requires_evidence
#print axioms economic_feedback_safety
end GVM
