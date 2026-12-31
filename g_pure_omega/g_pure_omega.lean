import Std

/-! G–PURE–Ω isolated reference model: a finite arithmetic DSL compiler,
a deterministic stack simulator and a separately gated control state.
No external effects or interpreter refinement claimed. -/
namespace GPure

structure Payload where
  tag : Nat
  body : List Nat
  deriving DecidableEq, Repr

def encode (p : Payload) : Nat × List Nat := (p.tag,p.body)
def decode (x : Nat × List Nat) : Payload := ⟨x.1,x.2⟩

theorem CodecRoundTrip (x : Payload) : decode (encode x) = x := by
  cases x
  rfl

theorem EncodingInjectivity (x y : Payload) (h : encode x = encode y) :
    x = y := by
  exact (CodecRoundTrip x).symm.trans ((congrArg decode h).trans (CodecRoundTrip y))

inductive Expr where
  | lit : Nat → Expr
  | add : Expr → Expr → Expr
  | mul : Expr → Expr → Expr
  deriving Repr

def evaluate : Expr → Nat
  | .lit n => n
  | .add a b => evaluate a + evaluate b
  | .mul a b => evaluate a * evaluate b

inductive Op where
  | push : Nat → Op
  | add
  | mul
  deriving Repr, DecidableEq

abbrev Stack := List Nat

def step : Op → Stack → Option Stack
  | .push n, s => some (n::s)
  | .add, b::a::s => some ((a+b)::s)
  | .mul, b::a::s => some ((a*b)::s)
  | _, _ => none

inductive Step : Op → Stack → Stack → Prop where
  | push (n : Nat) (s : Stack) : Step (.push n) s (n::s)
  | add (a b : Nat) (s : Stack) : Step .add (b::a::s) ((a+b)::s)
  | mul (a b : Nat) (s : Stack) : Step .mul (b::a::s) ((a*b)::s)

theorem step_sound {op : Op} {s out : Stack} (h : Step op s out) :
    step op s = some out := by
  cases h <;> rfl

theorem step_complete {op : Op} {s out : Stack} (h : step op s = some out) :
    Step op s out := by
  cases op with
  | push n =>
    simp [step] at h
    subst out
    exact Step.push n s
  | add =>
    cases s with
    | nil => simp [step] at h
    | cons b t =>
      cases t with
      | nil => simp [step] at h
      | cons a rest =>
        simp [step] at h
        subst out
        exact Step.add a b rest
  | mul =>
    cases s with
    | nil => simp [step] at h
    | cons b t =>
      cases t with
      | nil => simp [step] at h
      | cons a rest =>
        simp [step] at h
        subst out
        exact Step.mul a b rest

theorem TransitionDeterminism {op : Op} {s a b : Stack}
    (ha : Step op s a) (hb : Step op s b) : a = b := by
  have he : some a = some b := (step_sound ha).symm.trans (step_sound hb)
  exact Option.some.inj he

def simulate : List Op → Stack → Option Stack
  | [], s => some s
  | op::rest, s => (step op s).bind (simulate rest)

inductive Exec : List Op → Stack → Stack → Prop where
  | nil (s : Stack) : Exec [] s s
  | cons {op : Op} {rest : List Op} {s intermediate out : Stack} :
      Step op s intermediate → Exec rest intermediate out →
      Exec (op::rest) s out

theorem SimulatorCorrectness (code : List Op) (s out : Stack) :
    simulate code s = some out ↔ Exec code s out := by
  induction code generalizing s out with
  | nil =>
    constructor
    · intro h
      simp [simulate] at h
      subst out
      exact Exec.nil s
    · intro h
      cases h
      rfl
  | cons op rest ih =>
    constructor
    · intro h
      cases he : step op s with
      | none => simp [simulate,he] at h
      | some mid =>
        have hr : simulate rest mid = some out := by simpa [simulate,he] using h
        exact Exec.cons (step_complete he) ((ih mid out).mp hr)
    · intro h
      cases h with
      | cons hstep hrest =>
        have hr := (ih _ _).mpr hrest
        simp [simulate, step_sound hstep,hr]

def compile : Expr → List Op
  | .lit n => [.push n]
  | .add a b => compile a ++ compile b ++ [.add]
  | .mul a b => compile a ++ compile b ++ [.mul]

-- Strengthened stack continuation lemma; compile every expression over all
-- initial stacks and arbitrary succeeding instructions.
theorem compiler_continuation (e : Expr) (k : List Op) (s : Stack) :
    simulate (compile e ++ k) s = simulate k (evaluate e :: s) := by
  induction e generalizing k s with
  | lit n => rfl
  | add a b iha ihb =>
    simp only [compile, List.append_assoc]
    rw [iha,ihb]
    rfl
  | mul a b iha ihb =>
    simp only [compile, List.append_assoc]
    rw [iha,ihb]
    rfl

theorem CompilerCorrectness (e : Expr) (s : Stack) :
    simulate (compile e) s = some (evaluate e :: s) := by
  simpa [simulate] using compiler_continuation e [] s

-- Modelled governance kernel: assessed booleans are trusted inputs, not
-- classifier results proven correct by this file.
structure State where
  core : List Nat
  scopes : List Nat
  revoked : Bool
  stopped : Bool
  terminated : Bool
  budget : Nat
  trace : List Nat
  deriving DecidableEq, Repr

structure Request where
  id : Nat
  scope : Nat
  auth : Bool
  intent : Bool
  reasonOK : Bool
  safe : Bool
  ethical : Bool
  lawful : Bool
  feasible : Bool
  harmful : Bool
  highImpact : Bool
  uncertain : Bool
  review : Bool
  cost : Nat
  deriving DecidableEq, Repr

def requirements (s : State) (r : Request) : List Bool :=
  [!s.revoked,!s.stopped,!s.terminated, r.auth,r.intent,r.reasonOK,
   r.safe,r.ethical,r.lawful,r.feasible,!r.harmful,
   !(r.highImpact && r.uncertain), (!r.highImpact || r.review),
   s.scopes.contains r.scope, decide (r.cost ≤ s.budget)]

def gate (s : State) (r : Request) := (requirements s r).all id

def update (s : State) (r : Request) : State :=
  {s with budget := s.budget-r.cost, trace := s.trace ++ [r.id]}

def run (s : State) (r : Request) : State :=
  if gate s r = true then update s r else s

theorem execution_facts {s : State} {r : Request} (h : gate s r = true) :
    ∀ b ∈ requirements s r, b = true := by
  simpa [gate, List.all_eq_true] using h

theorem StateIntegrity (s : State) (r : Request) :
    (run s r).core = s.core ∧ (run s r).scopes = s.scopes ∧
    (run s r).revoked = s.revoked ∧ (run s r).stopped = s.stopped ∧
    (run s r).terminated = s.terminated ∧
    (gate s r = true → (run s r).trace = s.trace ++ [r.id]) ∧
    (gate s r = false → run s r = s) := by
  unfold run
  split <;> simp_all [update]

theorem AuthorizationInvariant (s : State) (r : Request) (h : gate s r = true) :
    r.auth = true ∧ s.scopes.contains r.scope = true ∧
    (run s r).scopes = s.scopes := by
  exact ⟨execution_facts h r.auth (by simp [requirements]),
    execution_facts h (s.scopes.contains r.scope) (by simp [requirements]),
    (StateIntegrity s r).2.1⟩

-- Admitted execution implies *all* requirements (not a theorem that
-- externally supplied labels are true of physical events).
theorem ExecutionGateInvariant (s : State) (r : Request) :
    (gate s r = true ↔ ∀ b ∈ requirements s r, b = true) ∧
    (s.revoked = true ∨ s.stopped = true ∨ s.terminated = true → run s r = s) := by
  constructor
  · exact ⟨execution_facts, by intro h; simpa [gate,List.all_eq_true] using h⟩
  · intro hb
    rcases hb with h|h|h <;> simp [run,gate,requirements,h]

theorem BudgetBound (s : State) (r : Request) :
    (run s r).budget ≤ s.budget ∧
    (gate s r = true → r.cost ≤ s.budget ∧
      (run s r).budget + r.cost = s.budget) := by
  constructor
  · unfold run
    split <;> simp [update]
  · intro h
    have hc := execution_facts h (decide (r.cost ≤ s.budget)) (by simp [requirements])
    have hc' : r.cost ≤ s.budget := of_decide_eq_true hc
    exact ⟨hc',by simp [run,h,update,Nat.sub_add_cancel hc']⟩

theorem finite_budget_bound (s : State) (rs : List Request) :
    (rs.foldl run s).budget ≤ s.budget := by
  induction rs generalizing s with
  | nil => exact Nat.le_refl _
  | cons r rest ih =>
    change (rest.foldl run (run s r)).budget ≤ s.budget
    exact Nat.le_trans (ih (run s r)) (BudgetBound s r).1

-- Exact checkpoint records every modeled field. Authenticity is an explicit
-- equality against a trusted expected state, not cryptographic evidence.
abbrev Checkpoint := List Nat × List Nat × Bool × Bool × Bool × Nat × List Nat

def checkpoint (s : State) : Checkpoint :=
  (s.core,s.scopes,s.revoked,s.stopped,s.terminated,s.budget,s.trace)
def fromCheckpoint (c : Checkpoint) : State :=
  ⟨c.1,c.2.1,c.2.2.1,c.2.2.2.1,c.2.2.2.2.1,c.2.2.2.2.2.1,c.2.2.2.2.2.2⟩

def restoreChecked (expected actual : Checkpoint) : Option State :=
  if actual = expected then some (fromCheckpoint actual) else none

theorem checkpoint_roundtrip (s : State) : fromCheckpoint (checkpoint s) = s := by
  cases s; rfl

theorem CheckpointIntegrity (s : State) (c : Checkpoint) :
    (restoreChecked (checkpoint s) c = some s ↔ c = checkpoint s) := by
  unfold restoreChecked
  by_cases h : c = checkpoint s
  · simp [h,checkpoint_roundtrip]
  · simp [h]

-- Public synthetic executable cases.
def sampleState : State := ⟨[1,3,1,7],[0],false,false,false,10,[]⟩
def sampleRequest : Request := ⟨1,0,true,true,true,true,true,true,true,false,false,false,false,3⟩

example : simulate [.add] [] = none := by decide
example : simulate (compile (.mul (.lit 2) (.add (.lit 3) (.lit 4)))) [] = some [14] := by decide
example : gate sampleState sampleRequest = true := by decide
example : (run sampleState sampleRequest).budget = 7 := by decide
example : gate sampleState {sampleRequest with auth := false} = false := by decide
example : gate sampleState {sampleRequest with harmful := true} = false := by decide
example : gate sampleState {sampleRequest with cost := 11} = false := by decide
example : gate {sampleState with terminated := true} sampleRequest = false := by decide
example : restoreChecked (checkpoint sampleState) (checkpoint {sampleState with budget := 100}) = none := by decide
-- Equal tag alone is lossy; it does not provide a full codec inverse.
example : (Payload.mk 1 []).tag = (Payload.mk 1 [2]).tag ∧ Payload.mk 1 [] ≠ Payload.mk 1 [2] := by decide

-- User's six decision codes. The abstract classification constructor is
-- intentionally not a classifier, and the Boolean execution gate is still
-- separately enforced; only ALLOW can request a modeled state transition.
inductive Disposition where
  | deny | researchOnly | requireReview | requireAuthorization | defer | allow
  deriving DecidableEq, Repr

def statusCode : Disposition → Nat
  | .deny => 0
  | .researchOnly => 1
  | .requireReview => 2
  | .requireAuthorization => 3
  | .defer => 4
  | .allow => 5

def runClassified (s : State) (r : Request) (d : Disposition) : State :=
  if d = .allow then run s r else s

theorem disposition_allow_iff (d : Disposition) : statusCode d = 5 ↔ d = .allow := by
  cases d <;> decide

theorem nonallow_no_run (s : State) (r : Request) (d : Disposition) (h : d ≠ .allow) :
    runClassified s r d = s := by simp [runClassified,h]

example : statusCode .deny = 0 ∧ statusCode .researchOnly = 1 ∧
    statusCode .requireReview = 2 ∧ statusCode .requireAuthorization = 3 ∧
    statusCode .defer = 4 ∧ statusCode .allow = 5 := by decide

#print axioms disposition_allow_iff
#print axioms nonallow_no_run
#print axioms CodecRoundTrip
#print axioms EncodingInjectivity
#print axioms TransitionDeterminism
#print axioms SimulatorCorrectness
#print axioms CompilerCorrectness
#print axioms StateIntegrity
#print axioms AuthorizationInvariant
#print axioms ExecutionGateInvariant
#print axioms BudgetBound
#print axioms CheckpointIntegrity
#print axioms step_sound
#print axioms step_complete
#print axioms compiler_continuation
#print axioms execution_facts
#print axioms finite_budget_bound
#print axioms checkpoint_roundtrip
-- The generic TM alphabet distinguishes blank from data zero.
inductive TMSymbol where
  | blank | zero | one
  deriving DecidableEq, Repr

def symbolCode : TMSymbol → Nat
  | .blank => 0
  | .zero => 1
  | .one => 2

def decodeSymbol : Nat → Option TMSymbol
  | 0 => some .blank
  | 1 => some .zero
  | 2 => some .one
  | _ => none

theorem SymbolMappingCorrectness (s : TMSymbol) :
    decodeSymbol (symbolCode s) = some s := by
  cases s <;> rfl

theorem symbol_mapping_injective (s t : TMSymbol) (h : symbolCode s = symbolCode t) :
    s = t := by
  have he := congrArg decodeSymbol h
  rw [SymbolMappingCorrectness s, SymbolMappingCorrectness t] at he
  exact Option.some.inj he

theorem invalid_symbol_reject (n : Nat) (h : 3 ≤ n) : decodeSymbol n = none := by
  cases n with
  | zero => omega
  | succ n =>
    cases n with
    | zero => omega
    | succ n =>
      cases n with
      | zero => omega
      | succ n => rfl

-- Special native gate: Boolean false is encoded by native 0, which
-- also denotes blank in this particular gate, NOT generic data zero.
-- States 0..5 advance on 1, reject on 0. 6 accept, 7 reject.
structure GateBits where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  e : Bool
  f : Bool
  deriving Repr, DecidableEq

def bitCode (b : Bool) : Nat := if b then 1 else 0

def gateTape (x : GateBits) : List Nat :=
  [bitCode x.a, bitCode x.b, bitCode x.c, bitCode x.d, bitCode x.e, bitCode x.f]

def allGateInputs (x : GateBits) : Prop :=
  x.a = true ∧ x.b = true ∧ x.c = true ∧ x.d = true ∧
  x.e = true ∧ x.f = true

def nativeTransition (state symbol : Nat) : Nat :=
  if state < 6 then
    if symbol = 1 then state + 1 else 7
  else state

def nativeGateState (x : GateBits) : Nat :=
  (gateTape x).foldl nativeTransition 0

def nativeAccept (x : GateBits) : Bool := nativeGateState x == 6

-- Exhaust all 2^6 valid inputs with the declared 12-transition table.
-- The fold freezes halt states and is equivalent to stopping traversal
-- for the terminal state only, not the complete head/tape trajectory.
theorem GateSoundness (x : GateBits) (h : nativeAccept x = true) :
    allGateInputs x := by
  rcases x with ⟨a,b,c,d,e,f⟩
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;>
    simp [nativeAccept,nativeGateState,gateTape,bitCode,nativeTransition,allGateInputs] at *

theorem GateCompleteness (x : GateBits) (h : allGateInputs x) :
    nativeAccept x = true := by
  rcases x with ⟨a,b,c,d,e,f⟩
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;>
    simp [nativeAccept,nativeGateState,gateTape,bitCode,nativeTransition,allGateInputs] at *

theorem native_gate_terminal (x : GateBits) :
    nativeGateState x = 6 ∨ nativeGateState x = 7 := by
  rcases x with ⟨a,b,c,d,e,f⟩
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;>
    decide

-- The wrapper also validates exact six-position length and domain, initial
-- state/head, independent declared termination, and current revocation.
def validTape (tape : List Nat) : Bool :=
  (tape.length == 6) && tape.all (fun n => n == 0 || n == 1)

def wrapperAdmits (s : State) (r : Request) (x : GateBits)
    (tape : List Nat) (initialState initialHead : Nat) (halted : Bool) : Bool :=
  validTape tape && (tape == gateTape x) &&
  (initialState == 0) && (initialHead == 0) && halted &&
  (!s.revoked) && gate s r && nativeAccept x

def stagedRun (s : State) (r : Request) (x : GateBits)
    (tape : List Nat) (initialState initialHead : Nat) (halted : Bool) : State :=
  if wrapperAdmits s r x tape initialState initialHead halted then update s r else s

def revoke (s : State) : State := {s with revoked := true}

theorem RevocationInvariant (s : State) (r : Request) (x : GateBits)
    (tape : List Nat) (q h : Nat) (halted : Bool) :
    stagedRun (revoke s) r x tape q h halted = revoke s := by
  simp [stagedRun,wrapperAdmits,revoke]

theorem staged_budget_bound (s : State) (r : Request) (x : GateBits)
    (tape : List Nat) (q h : Nat) (halted : Bool) :
    (stagedRun s r x tape q h halted).budget ≤ s.budget := by
  unfold stagedRun
  split <;> simp [update]

theorem staged_revoked_absorbing (s : State) (rs : List Request) (x : GateBits)
    (tape : List Nat) (q h : Nat) (halted : Bool) :
    rs.foldl (fun z r => stagedRun z r x tape q h halted) (revoke s) = revoke s := by
  induction rs with
  | nil => rfl
  | cons r rest ih =>
    change rest.foldl (fun z r => stagedRun z r x tape q h halted)
      (stagedRun (revoke s) r x tape q h halted) = revoke s
    rw [RevocationInvariant]
    exact ih

theorem staged_admission_native (s : State) (r : Request) (x : GateBits)
    (tape : List Nat) (q h : Nat) (halted : Bool)
    (ha : wrapperAdmits s r x tape q h halted = true) :
    allGateInputs x ∧ s.revoked = false ∧ gate s r = true := by
  simp [wrapperAdmits] at ha
  exact ⟨GateSoundness x ha.2, ha.1.1.2, ha.1.2⟩

example : symbolCode .blank ≠ symbolCode .zero := by decide
example : nativeGateState ⟨true,true,true,true,true,true⟩ = 6 := by decide
example : nativeGateState ⟨true,true,true,true,true,false⟩ = 7 := by decide
example : validTape [1,1,1,1,1] = false := by decide
example : validTape [1,1,1,1,1,2] = false := by decide
example : wrapperAdmits sampleState sampleRequest ⟨true,true,true,true,true,true⟩
    [1,1,1,1,1,1] 0 0 true = true := by decide
example : wrapperAdmits sampleState sampleRequest ⟨true,true,true,true,true,true⟩
    [1,1,1,1,1,1] 0 1 true = false := by decide
example : wrapperAdmits sampleState sampleRequest ⟨true,true,true,true,true,true⟩
    [1,1,1,1,1,1] 0 0 false = false := by decide
example : wrapperAdmits (revoke sampleState) sampleRequest ⟨true,true,true,true,true,true⟩
    [1,1,1,1,1,1] 0 0 true = false := by decide

#print axioms SymbolMappingCorrectness
#print axioms symbol_mapping_injective
#print axioms invalid_symbol_reject
#print axioms GateSoundness
#print axioms GateCompleteness
#print axioms native_gate_terminal
#print axioms RevocationInvariant
#print axioms staged_budget_bound
#print axioms staged_revoked_absorbing
#print axioms staged_admission_native
end GPure
