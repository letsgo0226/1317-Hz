import Std

namespace Global

-- Finite/abstract local model only. No network, service identity, signature,
-- physical or financial action is modeled by this executable specification.
structure State where
  authorized : Bool
  stopped : Bool
  budget : Nat
  version : Nat
  payload : Nat
  conflict : Bool
  deriving DecidableEq, Repr

structure Candidate where
  expectedVersion : Nat
  payload : Nat
  intact : Bool
  deriving DecidableEq, Repr

inductive Event where
  | stop
  | revoke
  | attempt (candidate : Candidate)
  deriving Repr

def permitted (s : State) : Bool :=
  s.authorized && !s.stopped && (s.budget > 0)

def transfer (s : State) (c : Candidate) : State :=
  if permitted s then
    if c.intact && c.expectedVersion == s.version then
      { s with budget := s.budget - 1, version := s.version + 1,
               payload := c.payload, conflict := false }
    else
      { s with budget := s.budget - 1, conflict := true }
  else s

def step (s : State) (e : Event) : State :=
  match e with
  | .stop => {s with stopped := true}
  | .revoke => {s with authorized := false}
  | .attempt c => transfer s c

def run (s : State) (es : List Event) : State :=
  es.foldl step s

theorem stop_priority (s : State) (c : Candidate) :
    transfer {s with stopped := true} c = {s with stopped := true} := by
  simp [transfer, permitted]

theorem revoke_priority (s : State) (c : Candidate) :
    transfer {s with authorized := false} c = {s with authorized := false} := by
  simp [transfer, permitted]

theorem zero_budget_blocks (s : State) (c : Candidate) (h : s.budget = 0) :
    transfer s c = s := by
  simp [transfer, permitted, h]

theorem successful_transfer (s : State) (c : Candidate)
    (ha : s.authorized = true) (hs : s.stopped = false) (hb : 0 < s.budget)
    (hi : c.intact = true) (hv : c.expectedVersion = s.version) :
    (transfer s c).payload = c.payload ∧
    (transfer s c).version = s.version + 1 ∧
    (transfer s c).budget + 1 = s.budget ∧
    (transfer s c).conflict = false := by
  simp [transfer, permitted, ha, hs, hb, hi, hv]
  omega

theorem version_conflict (s : State) (c : Candidate)
    (hp : permitted s = true) (hv : c.expectedVersion ≠ s.version) :
    (transfer s c).conflict = true ∧
    (transfer s c).payload = s.payload ∧
    (transfer s c).version = s.version := by
  simp [transfer, hp, hv]

theorem integrity_conflict (s : State) (c : Candidate)
    (hp : permitted s = true) (hi : c.intact = false) :
    (transfer s c).conflict = true ∧
    (transfer s c).payload = s.payload := by
  simp [transfer, hp, hi]

theorem budget_never_increases (s : State) (e : Event) :
    (step s e).budget ≤ s.budget := by
  cases e <;> simp [step]
  rename_i c
  unfold transfer
  repeat' split
  all_goals simp
  all_goals omega

theorem admitted_attempt_consumes_budget (s : State) (c : Candidate)
    (hp : permitted s = true) :
    (transfer s c).budget < s.budget := by
  have hb : 0 < s.budget := by
    simp [permitted] at hp
    omega
  simp [transfer, hp]
  split <;> simp <;> omega

theorem stop_stays (s : State) (e : Event) (h : s.stopped = true) :
    (step s e).stopped = true := by
  cases e <;> simp [step, transfer, permitted, h]

theorem revocation_stays (s : State) (e : Event) (h : s.authorized = false) :
    (step s e).authorized = false := by
  cases e <;> simp [step, transfer, permitted, h]

theorem run_stop_stays (s : State) (es : List Event) (h : s.stopped = true) :
    (run s es).stopped = true := by
  induction es generalizing s with
  | nil => exact h
  | cons e rest ih => exact ih (step s e) (stop_stays s e h)

theorem run_revocation_stays (s : State) (es : List Event) (h : s.authorized = false) :
    (run s es).authorized = false := by
  induction es generalizing s with
  | nil => exact h
  | cons e rest ih => exact ih (step s e) (revocation_stays s e h)

theorem run_budget_never_increases (s : State) (es : List Event) :
    (run s es).budget ≤ s.budget := by
  induction es generalizing s with
  | nil => exact Nat.le_refl _
  | cons e rest ih => exact Nat.le_trans (ih (step s e)) (budget_never_increases s e)

-- An admitted transfer attempt (successful or conflicted) consumes one token.
def attempts (s : State) (cs : List Candidate) : State :=
  cs.foldl transfer s

def allAdmitted (s : State) : List Candidate → Prop
  | [] => True
  | c :: cs => permitted s = true ∧ allAdmitted (transfer s c) cs

theorem one_admitted_budget_exact (s : State) (c : Candidate)
    (hp : permitted s = true) : (transfer s c).budget + 1 = s.budget := by
  have hb : 0 < s.budget := by
    simp [permitted] at hp
    omega
  simp [transfer, hp]
  split <;> simp <;> omega

theorem all_admitted_attempts_bounded (s : State) (cs : List Candidate)
    (h : allAdmitted s cs) :
    (attempts s cs).budget + cs.length = s.budget := by
  induction cs generalizing s with
  | nil => simp [attempts]
  | cons c cs ih =>
    change permitted s = true ∧ allAdmitted (transfer s c) cs at h
    have q := ih (transfer s c) h.2
    have p := one_admitted_budget_exact s c h.1
    change (attempts (transfer s c) cs).budget + (cs.length + 1) = s.budget
    omega

theorem admitted_count_le_budget (s : State) (cs : List Candidate)
    (h : allAdmitted s cs) : cs.length ≤ s.budget := by
  have q := all_admitted_attempts_bounded s cs h
  omega

-- Independent finite code, not a proof about production byte serialization.
def encode (a b : Bool) : Nat :=
  (if a then 2 else 0) + (if b then 1 else 0)

def decode (n : Nat) : Bool × Bool := (n / 2 == 1, n % 2 == 1)

theorem finite_code_roundtrip (a b : Bool) : decode (encode a b) = (a,b) := by
  cases a <;> cases b <;> decide

theorem finite_code_injective (a b c d : Bool) (h : encode a b = encode c d) :
    (a,b) = (c,d) := by
  have q := congrArg decode h
  simpa only [finite_code_roundtrip] using q

-- Union operator on two facts. Monotonic union and idempotence ensure
-- stability for a fixed incoming fact set, not arbitrary distributed convergence.
abbrev Facts := Bool × Bool
def join (a b : Facts) : Facts := (a.1 || b.1, a.2 || b.2)
def included (a b : Facts) : Prop :=
  (a.1 = true → b.1 = true) ∧ (a.2 = true → b.2 = true)

theorem union_includes_left (a b : Facts) : included a (join a b) := by
  rcases a with ⟨a₁,a₂⟩; rcases b with ⟨b₁,b₂⟩
  cases a₁ <;> cases a₂ <;> cases b₁ <;> cases b₂ <;> simp [included, join]

theorem union_commutes (a b : Facts) : join a b = join b a := by
  rcases a with ⟨a₁,a₂⟩; rcases b with ⟨b₁,b₂⟩
  cases a₁ <;> cases a₂ <;> cases b₁ <;> cases b₂ <;> simp [included, join]

theorem union_idempotent (a : Facts) : join a a = a := by
  rcases a with ⟨a₁,a₂⟩
  cases a₁ <;> cases a₂ <;> decide

theorem fixed_input_stability (a b : Facts) : join (join a b) b = join a b := by
  rcases a with ⟨a₁,a₂⟩; rcases b with ⟨b₁,b₂⟩
  cases a₁ <;> cases a₂ <;> cases b₁ <;> cases b₂ <;> simp [included, join]

-- Unique fixed point at 0, but 1 and 2 form a 2-cycle.
def oscillate (n : Fin 3) : Fin 3 := if n = 0 then 0 else if n = 1 then 2 else 1

theorem unique_fixed_point_but_cycle :
    (∀ n : Fin 3, oscillate n = n ↔ n = 0) ∧
    oscillate 1 = 2 ∧ oscillate 2 = 1 ∧ (1 : Fin 3) ≠ 2 := by decide

#print axioms stop_priority
#print axioms revoke_priority
#print axioms zero_budget_blocks
#print axioms successful_transfer
#print axioms version_conflict
#print axioms integrity_conflict
#print axioms budget_never_increases
#print axioms admitted_attempt_consumes_budget
#print axioms stop_stays
#print axioms revocation_stays
#print axioms run_stop_stays
#print axioms run_revocation_stays
#print axioms run_budget_never_increases
#print axioms one_admitted_budget_exact
#print axioms all_admitted_attempts_bounded
#print axioms admitted_count_le_budget
#print axioms finite_code_roundtrip
#print axioms finite_code_injective
#print axioms union_includes_left
#print axioms union_commutes
#print axioms union_idempotent
#print axioms fixed_input_stability
#print axioms unique_fixed_point_but_cycle
end Global
