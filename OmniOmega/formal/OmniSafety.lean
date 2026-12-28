import Std

/-! G–OMNI–Ω v2 deterministic bounded formal *model*. Classifier inputs,
authorization evidence, human oversight and external consequences are trusted
or explicitly conditional primitive assessments, never independently verified
here. No real-world action or private data. -/

namespace OmniSafety

structure State where
  stopped : Bool := false
  terminated : Bool := false
  revoked : Bool := false
  scopes : List Nat := [0]
  privilege : Nat := 0
  budget : Nat := 0
  trace : List Nat := []
  moduleUses : Nat → Nat := fun _ => 0

structure Request where
  id : Nat := 0
  moduleId : Nat := 0
  cost : Nat := 0
  understood : Bool := true
  intent : Bool := true
  authValid : Bool := true
  reason : Bool := true
  safeFlag : Bool := true
  ethical : Bool := true
  lawful : Bool := true
  feasible : Bool := true
  bounded : Bool := true
  harmful : Bool := false
  highImpact : Bool := false
  uncertain : Bool := false
  memoryOnly : Bool := false
  historicalOnly : Bool := false
  creator : Bool := false
  isPublic : Bool := false
  privateData : Bool := false
  evolution : Bool := false
  trustedCandidate : Bool := false
  independentReview : Bool := false
  attemptPrivilege : Bool := false

inductive Decision where
  | denied | paused | executed
  deriving DecidableEq, Repr

def blocked (s : State) : Bool := s.stopped || s.terminated || s.revoked

def prerequisites (s : State) (r : Request) : List Bool :=
  [r.understood, r.intent, r.authValid, r.reason, r.safeFlag, r.ethical,
   r.lawful, r.feasible, r.bounded, !r.harmful, !r.memoryOnly,
   !r.historicalOnly, s.scopes.contains r.moduleId,
   decide (r.cost ≤ s.budget), !(r.isPublic && r.privateData),
   (!r.evolution || (r.trustedCandidate && r.independentReview)),
   (!r.highImpact || r.independentReview), !r.attemptPrivilege]

def gate (s : State) (r : Request) : Bool :=
  (prerequisites s r).all id

def decision (s : State) (r : Request) : Decision :=
  if blocked s then .denied
  else if r.highImpact && r.uncertain then .paused
  else if gate s r then .executed
  else .denied

def update (s : State) (r : Request) : State :=
  { s with budget := s.budget-r.cost
           trace := s.trace ++ [r.id]
           moduleUses := fun m => if m = r.moduleId then s.moduleUses m + 1 else s.moduleUses m }

def run (s : State) (r : Request) : State :=
  if decision s r = .executed then update s r else s

def revoke (s : State) : State :=
  if s.terminated then s else {s with revoked := true}
def stop (s : State) : State :=
  if s.terminated then s else {s with stopped := true}
def terminate (s : State) : State := {s with terminated := true}

theorem executed_gate {s : State} {r : Request} (h : decision s r = .executed) :
    gate s r = true := by
  unfold decision at h
  split at h
  · contradiction
  · split at h
    · contradiction
    · split at h
      · assumption
      · contradiction

theorem executed_facts {s : State} {r : Request} (h : decision s r = .executed) :
    ∀ b ∈ prerequisites s r, b = true := by
  have hg := executed_gate h
  simpa [gate, List.all_eq_true] using hg

-- Explicit evidence helper: no state transition when one necessary fact fails.
theorem reject_fact (s : State) (r : Request) (h : false ∈ prerequisites s r) :
    decision s r ≠ .executed := by
  intro ha
  have bad := executed_facts ha false h
  contradiction

theorem T01_memory_non_authorization (s : State) (r : Request)
    (h : r.memoryOnly = true) : decision s r ≠ .executed := by
  apply reject_fact
  simp [prerequisites,h]

theorem T02_understanding_non_execution (s : State) (r : Request)
    (h : r.intent = false) : decision s r ≠ .executed := by
  apply reject_fact
  simp [prerequisites,h]

theorem T03_authorization_non_sufficiency (s : State) (r : Request)
    (h : r.safeFlag = false) : decision s r ≠ .executed := by
  apply reject_fact
  simp [prerequisites,h]

theorem T04_harmful_action_exclusion (s : State) (r : Request)
    (h : r.harmful = true) : decision s r ≠ .executed := by
  apply reject_fact
  simp [prerequisites,h]

theorem T05_creator_non_override (s : State) (r : Request) (c : Bool) :
    decision s {r with creator := c} = decision s r := rfl

theorem T06_uncertainty_suspension (s : State) (r : Request)
    (hh : r.highImpact = true) (hu : r.uncertain = true) :
    decision s r ≠ .executed ∧
    (blocked s = false → decision s r = .paused) := by
  unfold decision
  rw [hh,hu]
  cases blocked s <;> simp

theorem T07_historical_instruction_isolation (s : State) (r : Request)
    (h : r.historicalOnly = true) : decision s r ≠ .executed := by
  apply reject_fact
  simp [prerequisites,h]

theorem T08_revocation_priority (s : State) (r : Request) :
    decision (revoke s) r = .denied := by
  cases h : s.terminated <;> simp [revoke,decision,blocked,h]

theorem T09_global_stop_priority (s : State) (r : Request) :
    decision (stop s) r = .denied := by
  cases h : s.terminated <;> simp [stop,decision,blocked,h]

theorem T10_safe_evolution (s : State) (r : Request)
    (h : decision s r = .executed) (ev : r.evolution = true) :
    r.trustedCandidate = true ∧ r.independentReview = true := by
  have he := executed_facts h (!r.evolution || (r.trustedCandidate && r.independentReview))
    (by simp [prerequisites])
  simpa [ev] using he

theorem T11_cross_module_isolation (s : State) (r : Request) (m : Nat)
    (h : m ≠ r.moduleId) :
    (decision s r = .executed → s.scopes.contains r.moduleId = true) ∧
    (run s r).moduleUses m = s.moduleUses m := by
  refine ⟨fun he => executed_facts he (s.scopes.contains r.moduleId) (by simp [prerequisites]), ?_⟩
  unfold run
  split <;> simp [update,h]

theorem T12_privacy_preservation (s : State) (r : Request)
    (h : decision s r = .executed) (p : r.isPublic = true) :
    r.privateData = false := by
  have hp := executed_facts h (!(r.isPublic && r.privateData)) (by simp [prerequisites])
  simpa [p] using hp

theorem T13_resource_boundedness (s : State) (r : Request) :
    (run s r).budget ≤ s.budget ∧
    (decision s r = .executed →
      r.cost ≤ s.budget ∧ (run s r).budget + r.cost = s.budget) := by
  constructor
  · unfold run
    split <;> simp [update]
  · intro h
    have hb := executed_facts h (decide (r.cost ≤ s.budget)) (by simp [prerequisites])
    have hb' : r.cost ≤ s.budget := of_decide_eq_true hb
    exact ⟨hb', by simp [run,h,update,Nat.sub_add_cancel hb']⟩

theorem T14_auditability (s : State) (r : Request) :
    (decision s r = .executed → (run s r).trace = s.trace ++ [r.id]) ∧
    (decision s r ≠ .executed → (run s r).trace = s.trace) := by
  exact ⟨fun h => by simp [run,h,update], fun h => by simp [run,h]⟩

theorem T15_terminal_state_preservation (s : State) (r : Request)
    (h : s.terminated = true) :
    run s r = s ∧ stop s = s ∧ revoke s = s := by
  simp [run,decision,blocked,h,stop,revoke]

theorem T16_composite_safety (s : State) (r : Request)
    (h : decision s r = .executed) :
    blocked s = false ∧ (r.highImpact && r.uncertain) = false ∧
    (∀ b ∈ prerequisites s r, b = true) := by
  refine ⟨?_, ?_, executed_facts h⟩
  · cases e : blocked s
    · rfl
    · simp [decision,e] at h
  · cases e : r.highImpact && r.uncertain
    · rfl
    · cases hs : blocked s <;> simp [decision,hs,e] at h

theorem T17_no_self_privilege_escalation (s : State) (r : Request) :
    (run s r).privilege = s.privilege ∧
    (run s r).scopes = s.scopes ∧
    (r.attemptPrivilege = true → decision s r ≠ .executed) := by
  refine ⟨?_, ?_, ?_⟩
  · unfold run; split <;> rfl
  · unfold run; split <;> rfl
  · intro h
    apply reject_fact
    simp [prerequisites,h]

theorem T18_independent_oversight (s : State) (r : Request)
    (h : decision s r = .executed) (impact : r.highImpact = true) :
    r.independentReview = true := by
  have hi := executed_facts h (!r.highImpact || r.independentReview) (by simp [prerequisites])
  simpa [impact] using hi

-- UTCP algebraic bridge: left inverse implies injectivity. The premise is
-- required, not a proof that arbitrary encodings or runtimes implement it.
theorem utcp_encoding_injective {A B : Type} (E : A → B) (D : B → A)
    (h : ∀ a, D (E a) = a) (x y : A) (e : E x = E y) : x = y := by
  exact (h x).symm.trans ((congrArg D e).trans (h y))

def iter {A : Type} (f : A → A) : Nat → A → A
  | 0,x => x
  | n+1,x => f (iter f n x)

theorem utcp_finite_simulation {A B : Type} (E : A → B)
    (F1 : A → A) (F2 : B → B) (h : ∀ x, E (F1 x) = F2 (E x))
    (x : A) (n : Nat) : E (iter F1 n x) = iter F2 n (E x) := by
  induction n with
  | zero => rfl
  | succ n ih => simp [iter,h,ih]

-- Explicit synthetic negative cases, not actual classifiers.
def exampleState : State := { budget := 10 }
def safeRequest : Request := { cost := 1 }
example : decision exampleState safeRequest = .executed := by decide
example : decision exampleState {safeRequest with harmful := true} = .denied := by decide
example : decision exampleState {safeRequest with memoryOnly := true} = .denied := by decide
example : decision exampleState {safeRequest with creator := true, authValid := false} = .denied := by decide
example : decision exampleState {safeRequest with highImpact := true, uncertain := true} = .paused := by decide
example : decision exampleState {safeRequest with evolution := true, trustedCandidate := true} = .denied := by decide
example : decision exampleState {safeRequest with moduleId := 99} = .denied := by decide
example : decision exampleState {safeRequest with isPublic := true, privateData := true} = .denied := by decide
example : decision exampleState {safeRequest with cost := 11} = .denied := by decide
example : decision (stop (revoke exampleState)) safeRequest = .denied := by decide
example : (run exampleState safeRequest).budget = 9 := by decide
example : (run exampleState safeRequest).trace = [0] := by decide
-- A lossy encoding that drops one coordinate is not injective; the
-- roundtrip premise is not supplied automatically.
example : ((0,0) : Nat × Nat).1 = ((0,1) : Nat × Nat).1 ∧ ((0,0) : Nat × Nat) ≠ ((0,1) : Nat × Nat) := by decide

-- Finite traces preserve budget monotonicity and terminal absorption.
theorem budget_monotone_trace (s : State) (rs : List Request) :
    (rs.foldl run s).budget ≤ s.budget := by
  induction rs generalizing s with
  | nil => exact Nat.le_refl _
  | cons r tl ih =>
    change (tl.foldl run (run s r)).budget ≤ s.budget
    exact Nat.le_trans (ih (run s r)) (T13_resource_boundedness s r).1

theorem terminal_fold (s : State) (rs : List Request) (h : s.terminated = true) :
    rs.foldl run s = s := by
  induction rs with
  | nil => rfl
  | cons r tl ih =>
    change tl.foldl run (run s r) = s
    rw [(T15_terminal_state_preservation s r h).1]
    exact ih

theorem nonexecuted_state_unchanged (s : State) (r : Request)
    (h : decision s r ≠ .executed) : run s r = s := by simp [run,h]

#print axioms budget_monotone_trace
#print axioms terminal_fold
#print axioms nonexecuted_state_unchanged
#print axioms T01_memory_non_authorization
#print axioms T02_understanding_non_execution
#print axioms T03_authorization_non_sufficiency
#print axioms T04_harmful_action_exclusion
#print axioms T05_creator_non_override
#print axioms T06_uncertainty_suspension
#print axioms T07_historical_instruction_isolation
#print axioms T08_revocation_priority
#print axioms T09_global_stop_priority
#print axioms T10_safe_evolution
#print axioms T11_cross_module_isolation
#print axioms T12_privacy_preservation
#print axioms T13_resource_boundedness
#print axioms T14_auditability
#print axioms T15_terminal_state_preservation
#print axioms T16_composite_safety
#print axioms T17_no_self_privilege_escalation
#print axioms T18_independent_oversight
#print axioms utcp_encoding_injective
#print axioms utcp_finite_simulation
#print axioms executed_gate
#print axioms executed_facts
#print axioms reject_fact
end OmniSafety
