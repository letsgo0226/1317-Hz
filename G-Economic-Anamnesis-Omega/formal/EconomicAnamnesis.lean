import Std

/-! G–Economic–Anamnesis–Ω / ST08. Abstract pure models, not bank
settlement nor a proof of G's interpreter. No empirical claims. -/

namespace EconomicAnamnesis

def iterate {α : Type} (q : α → α) : Nat → α → α
  | 0, x => x
  | n+1, x => q (iterate q n x)

theorem quine_fixed_point {α : Type} (q : α → α) (g : α)
    (h : q g = g) : iterate q 1 g = g := h

theorem quine_iteration_invariance {α : Type} (q : α → α) (g : α)
    (h : q g = g) (n : Nat) : iterate q n g = g := by
  induction n with
  | zero => rfl
  | succ n ih => simp [iterate, ih, h]

theorem mirror_transitivity {α : Type} (q : α → α) (g : α)
    (h : q g = g) (i j : Nat) : iterate q i g = iterate q j g := by
  rw [quine_iteration_invariance q g h i, quine_iteration_invariance q g h j]

structure Codec (α β : Type) where
  encode : α → β
  decode : β → α
  roundtrip : ∀ x, decode (encode x) = x

theorem decoding_roundtrip {α β : Type} (c : Codec α β) (x : α) :
    c.decode (c.encode x) = x := c.roundtrip x

theorem encoding_injective {α β : Type} (c : Codec α β) (x y : α)
    (h : c.encode x = c.encode y) : x = y := by
  calc
    x = c.decode (c.encode x) := (c.roundtrip x).symm
    _ = c.decode (c.encode y) := congrArg c.decode h
    _ = y := c.roundtrip y

-- Exact integer minor-unit accounting, inclusive of negative adjustments.
def net (revenue cost : Int) : Int := revenue - cost
def balance (opening : Int) (events : List Int) : Int :=
  opening + events.sum

theorem economic_state_reconstruction (opening : Int) (events : List Int) :
    events.foldl (fun b x => b + x) opening = balance opening events := by
  induction events generalizing opening with
  | nil => simp [balance]
  | cons h t ih =>
    simp [List.foldl, ih, balance, Int.add_assoc]

theorem ledger_conservation (opening : Int) (events : List Int)
    (x : Int) : balance opening (events ++ [x]) = balance opening events + x := by
  have hs : (events ++ [x]).sum = events.sum + x := by
    induction events with
    | nil => simp
    | cons h t ih =>
      simp [ih, Int.add_assoc]
  simp [balance, hs, Int.add_assoc]

-- Ledger with explicit unique IDs and integer balance. Credit transition
-- assumes the external decision to accept a particular amount was already made.
structure Ledger where
  ids : List Nat
  bal : Int
  deriving DecidableEq, Repr

def post (s : Ledger) (id : Nat) (amount : Int) : Ledger :=
  if id ∈ s.ids then s else ⟨id :: s.ids, s.bal + amount⟩

theorem transaction_idempotence (s : Ledger) (id : Nat) (amount : Int) :
    post (post s id amount) id amount = post s id amount := by
  by_cases h : id ∈ s.ids
  · simp [post, h]
  · simp [post, h]

theorem no_duplicate_credit (s : Ledger) (id : Nat) (a b : Int) :
    (post (post s id a) id b).bal = (post s id a).bal := by
  by_cases h : id ∈ s.ids
  · simp [post, h]
  · simp [post, h]

theorem zero_input_no_positive_gain (cost : Int) (hc : 0 ≤ cost) :
    net 0 cost ≤ 0 := by
  unfold net
  omega

theorem positive_net_revenue_growth (b revenue cost : Int)
    (h : cost < revenue) : b < b + net revenue cost := by
  unfold net
  omega

-- A *complete* closed cycle includes the measured balance in its state.
theorem closed_cycle_no_strict_growth {α : Type} (start finish : α)
    (project : α → Int) (h : finish = start) :
    ¬ project start < project finish := by
  subst finish
  omega

-- A partial observation may hide a nonzero internal coordinate.
theorem projection_zero_nonzero_state :
    ∃ s : Int × Int, s.1 = 0 ∧ s ≠ (0,0) := by
  exact ⟨(0,1), rfl, by decide⟩

theorem reversible_state_transition {α : Type} (forward backward : α → α)
    (hinv : ∀ a, backward (forward a) = a) (s : α) :
    backward (forward s) = s := hinv s

-- Finite Abel-style prefix transform: A_(k+1) = A_k + x_k.
-- Recovery by successive differences, not infinite analytic continuation.
def abelStep (a x : Int) : Int := a + x

theorem abel_information_recovery (a x : Int) : abelStep a x - a = x := by
  unfold abelStep
  omega

-- Discrete cutoff regularization only: min(n,x) eventually equals finite x.
-- Deliberately no assertion about complex analytic regularization.
def cutoff (n x : Nat) : Nat := min n x

theorem regularization_limit (x : Nat) :
    ∃ n₀ : Nat, ∀ n ≥ n₀, cutoff n x = x := by
  exact ⟨x, fun n hn => Nat.min_eq_right hn⟩

-- Positive net growth on every step is a sufficient condition and is assumed.
def evolve (r : Nat → Int) (b : Int) : Nat → Int
  | 0 => b
  | n+1 => evolve r b n + r n

theorem conditional_income_growth (r : Nat → Int) (b : Int)
    (h : ∀ k, 0 < r k) (n : Nat) : b ≤ evolve r b n := by
  induction n with
  | zero => simp [evolve]
  | succ n ih =>
    simp only [evolve]
    have hp := h n
    omega

-- Local authorization and stop gate: denial does not modify this ledger.
def authorizedPost (authorized stopped : Bool) (s : Ledger)
    (id : Nat) (amount : Int) : Ledger :=
  if authorized && !stopped then post s id amount else s

theorem unauthorized_state_invariance (s : Ledger) (stopped : Bool)
    (id : Nat) (amount : Int) :
    authorizedPost false stopped s id amount = s := by
  simp [authorizedPost]

theorem safe_termination (s : Ledger) (authorized : Bool)
    (events : List (Nat × Int)) :
    events.foldl (fun l e => authorizedPost authorized true l e.1 e.2) s = s := by
  induction events generalizing s with
  | nil => rfl
  | cons hd tl ih =>
    change tl.foldl (fun l e => authorizedPost authorized true l e.1 e.2)
      (authorizedPost authorized true s hd.1 hd.2) = s
    rw [ih]
    simp [authorizedPost]

theorem recovery_preserves_ledger {β : Type} (c : Codec Ledger β) (s : Ledger) :
    (c.decode (c.encode s)).bal = s.bal ∧
    (c.decode (c.encode s)).ids = s.ids := by
  rw [c.roundtrip]
  exact ⟨rfl, rfl⟩

-- Explicit independent finite counterexamples (not theorems about real markets).
example : net 0 1 = -1 := by decide
example : ¬ (0 < net 0 0) := by decide
example : evolve (fun _ => -1) 0 2 = -2 := by decide
example : cutoff 0 1 = cutoff 0 2 := by decide
example : (post (post ⟨[],0⟩ 1 10) 1 30).bal = 10 := by decide
-- Different histories may share an identical balance; missing evidence cannot be recovered.
example : balance 0 [1,2] = balance 0 [3] ∧ ([1,2] : List Int) ≠ [3] := by decide
-- Generation labels cannot be inferred from an unchanged value alone.
example : iterate id 7 (42 : Nat) = iterate id 8 42 := by decide
-- Without fixed point assumption, one update may change the object.
example : iterate Nat.succ 1 0 ≠ 0 := by decide
-- An authorized post can change the balance; projection alone is not a closed cycle.
example : (authorizedPost true false ⟨[],0⟩ 1 10).bal = 10 := by decide
-- A nonzero observation cannot identify the full state.
example : ((1,0) : Int × Int).1 = ((1,2) : Int × Int).1 ∧
    ((1,0) : Int × Int) ≠ (1,2) := by decide

#print axioms quine_fixed_point
#print axioms quine_iteration_invariance
#print axioms mirror_transitivity
#print axioms encoding_injective
#print axioms decoding_roundtrip
#print axioms economic_state_reconstruction
#print axioms transaction_idempotence
#print axioms no_duplicate_credit
#print axioms ledger_conservation
#print axioms zero_input_no_positive_gain
#print axioms positive_net_revenue_growth
#print axioms closed_cycle_no_strict_growth
#print axioms projection_zero_nonzero_state
#print axioms reversible_state_transition
#print axioms abel_information_recovery
#print axioms regularization_limit
#print axioms conditional_income_growth
#print axioms unauthorized_state_invariance
#print axioms safe_termination
#print axioms recovery_preserves_ledger

end EconomicAnamnesis
