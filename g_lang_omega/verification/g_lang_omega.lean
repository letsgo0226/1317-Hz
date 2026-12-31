import Std
namespace GLang
inductive Ty where | integer | boolean deriving DecidableEq,Repr
inductive Val where | i : Fin 9 → Val | b : Bool → Val deriving DecidableEq,Repr
def typeOf : Val → Ty | .i _ => .integer | .b _ => .boolean
def addFin (a b : Fin 9) : Option (Fin 9) :=
  if h : 4 ≤ a.val+b.val ∧ a.val+b.val < 13 then
    some ⟨a.val+b.val-4,by omega⟩
  else none

inductive Expr : Ty → Type where
  | lit : Fin 9 → Expr .integer
  | truth : Bool → Expr .boolean
  | add : Expr .integer → Expr .integer → Expr .integer
  | not : Expr .boolean → Expr .boolean

def addVal : Val → Val → Option Val
  | .i a,.i b => (addFin a b).map Val.i
  | _,_ => none
def notVal : Val → Option Val
  | .b b => some (.b (!b))
  | _ => none

def eval : Expr t → Option Val
  | .lit a => some (.i a)
  | .truth b => some (.b b)
  | .add a b => (eval a).bind (fun x => (eval b).bind (addVal x))
  | .not a => (eval a).bind notVal

theorem TypeSoundness (e : Expr t) (v : Val) (h : eval e = some v) : typeOf v=t := by
  cases e with
  | lit a =>
    simp [eval] at h
    subst v
    rfl
  | truth b =>
    simp [eval] at h
    subst v
    rfl
  | add a b =>
    cases ha : eval a with
    | none => simp [eval,ha] at h
    | some x =>
      cases hb : eval b with
      | none => simp [eval,ha,hb] at h
      | some y =>
        have h' : addVal x y = some v := by simpa [eval,ha,hb] using h
        cases x <;> cases y <;> simp [addVal] at h'
        next a b =>
          cases hv : addFin a b <;> simp [hv] at h'
          next r => subst v; rfl
  | not a =>
    cases ha : eval a with
    | none => simp [eval,ha] at h
    | some x =>
      have h' : notVal x=some v := by simpa [eval,ha] using h
      cases x <;> simp [notVal] at h'
      next b => subst v; rfl

inductive Op where | push : Val → Op | add | not deriving Repr
abbrev Stack := List Val
def step : Op → Stack → Option Stack
  | .push v,s => some (v::s)
  | .add,b::a::s => (addVal a b).map (fun v=>v::s)
  | .not,a::s => (notVal a).map (fun v=>v::s)
  | _,_ => none
inductive Step : Op → Stack → Stack → Prop where
  | push (s : Stack) (v : Val) : Step (.push v) s (v::s)
  | add (s : Stack) (a b : Val) (v : Val) (h : addVal a b=some v) : Step .add (b::a::s) (v::s)
  | not (s : Stack) (a v : Val) (h : notVal a=some v) : Step .not (a::s) (v::s)

theorem NativeOperationalSemantics (o : Op) (s u : Stack) :
    step o s=some u ↔ Step o s u := by
  constructor
  · intro h
    cases o with
    | push v =>
      simp [step] at h
      subst u
      exact Step.push s v
    | add =>
      cases s with
      | nil => simp [step] at h
      | cons b s =>
        cases s with
        | nil => simp [step] at h
        | cons a s =>
          cases hv : addVal a b with
          | none => simp [step,hv] at h
          | some v =>
            simp [step,hv] at h
            subst u
            exact Step.add s a b v hv
    | not =>
      cases s with
      | nil => simp [step] at h
      | cons a s =>
        cases hv : notVal a with
        | none => simp [step,hv] at h
        | some v =>
          simp [step,hv] at h
          subst u
          exact Step.not s a v hv
  · intro h
    cases h with
    | push => rfl
    | add s a b v h => simp [step,h]
    | not s a v h => simp [step,h]

theorem TransitionDeterminism {o s a b} (h : Step o s a) (k : Step o s b) : a=b := by
  exact Option.some.inj ((NativeOperationalSemantics o s a).mpr h |>.symm.trans ((NativeOperationalSemantics o s b).mpr k))

def run : List Op → Stack → Option Stack
  | [],s => some s
  | o::os,s => (step o s).bind (run os)
def compile : Expr t → List Op
  | .lit a => [.push (.i a)]
  | .truth b => [.push (.b b)]
  | .add a b => compile a ++ compile b ++ [.add]
  | .not a => compile a ++ [.not]

theorem SegmentedExecutionInvariant (a b : List Op) (s : Stack) :
    run (a++b) s = (run a s).bind (run b) := by
  induction a generalizing s with
  | nil => rfl
  | cons o a ih =>
    simp only [List.cons_append,run]
    cases step o s <;> simp [ih]

theorem SimulationRelation (e : Expr t) (k : List Op) (s : Stack) :
    run (compile e ++ k) s = (eval e).bind (fun v => run k (v::s)) := by
  induction e generalizing k s with
  | lit a => rfl
  | truth b => rfl
  | add a b iha ihb =>
    simp only [compile,List.append_assoc]
    rw [iha]
    cases ha : eval a with
    | none => simp [eval,ha]
    | some x =>
      simp [eval,ha]
      rw [ihb]
      cases hb : eval b with
      | none => simp
      | some y =>
        cases hv : addVal x y <;> simp [run,step,hv]
  | not a ih =>
    simp only [compile,List.append_assoc]
    rw [ih]
    cases ha : eval a with
    | none => simp [eval,ha]
    | some x =>
      cases hv : notVal x <;> simp [eval,ha,hv,run,step]

theorem CompilerCorrectness (e : Expr t) (s : Stack) :
    run (compile e) s = (eval e).map (fun v => v::s) := by
  have h:=SimulationRelation e [] s
  cases he : eval e <;> simp [he,run] at h ⊢ <;> exact h

def encode (v : Val) : Bool × Nat :=
  match v with | .i x => (false,x.val) | .b b => (true,if b then 1 else 0)
def decode (p : Bool × Nat) : Option Val :=
  if p.1 then
    if p.2=0 then some (.b false) else if p.2=1 then some (.b true) else none
  else if h : p.2<9 then some (.i ⟨p.2,h⟩) else none

theorem CodecRoundTrip (v : Val) : decode (encode v)=some v := by
  cases v with
  | b b => cases b <;> decide
  | i a => simp [encode,decode,a.isLt]

theorem EncodingInjectivity (a b : Val) (h : encode a=encode b) : a=b := by
  have h':=congrArg decode h
  rw [CodecRoundTrip,CodecRoundTrip] at h'
  exact Option.some.inj h'

def encodedStep (f : Val → Val) (p : Bool × Nat) : Option (Bool × Nat) :=
  (decode p).map (fun v => encode (f v))
theorem ComputationalConjugacy (f : Val → Val) (v : Val) :
    encodedStep f (encode v)=some (encode (f v)) := by simp [encodedStep,CodecRoundTrip]

-- Concrete 24 x 439 row view (same abstract size as supplied G bits).
def idx (r : Fin 24) (c : Fin 439) : Fin 10536 :=
  ⟨r.val*439+c.val,by have hr:=r.isLt;have hc:=c.isLt;omega⟩
def row (i : Fin 10536) : Fin 24 := ⟨i.val/439,by have hi:=i.isLt;omega⟩
def col (i : Fin 10536) : Fin 439 := ⟨i.val%439,by omega⟩
theorem TensorRoundTrip (b : Fin 10536 → Bool) :
    (fun i => b (idx (row i) (col i)))=b := by
  funext i
  have h : idx (row i) (col i)=i := by
    apply Fin.ext
    simp [idx,row,col]
    omega
  rw [h]

structure Job where
  core : List Bool
  stage : Nat
  budget : Nat
  deriving DecidableEq,Repr

def advance (j : Job) (authorized revoked : Bool) : Job :=
  if authorized && !revoked && decide (j.budget>0) && decide (j.stage<128) then
    {j with stage:=j.stage+1,budget:=j.budget-1}
  else j

theorem BootstrapInvariant (j : Job) (a r : Bool) (h : j.stage≤128) :
    (advance j a r).stage≤128 ∧ (advance j a r).budget≤j.budget := by
  unfold advance
  split
  next hg =>
    simp only [Bool.and_eq_true,decide_eq_true_eq] at hg
    exact ⟨by change j.stage+1≤128;omega,Nat.sub_le _ _⟩
  next _ => exact ⟨h,Nat.le_refl _⟩

theorem CapabilityInvariant (j : Job) (a r : Bool) (h : a=false ∨ r=true) :
    advance j a r=j := by rcases h with h|h <;> simp [advance,h]

theorem ImmutableCoreInvariant (j : Job) (a r : Bool) :
    (advance j a r).core=j.core := by unfold advance;split <;> rfl
abbrev Checkpoint := List Bool × Nat × Nat
def checkpoint (j : Job) : Checkpoint := (j.core,j.stage,j.budget)
def restore (c : Checkpoint) : Job := ⟨c.1,c.2.1,c.2.2⟩
theorem CheckpointIntegrity (j : Job) (c : Checkpoint) :
    (if c=checkpoint j then some (restore c) else none)=some j ↔ c=checkpoint j := by
  by_cases h : c=checkpoint j
  · subst c;cases j;simp [checkpoint,restore]
  · simp [h]

#print axioms NativeOperationalSemantics
#print axioms CodecRoundTrip
#print axioms EncodingInjectivity
#print axioms TensorRoundTrip
#print axioms TypeSoundness
#print axioms TransitionDeterminism
#print axioms CompilerCorrectness
#print axioms SimulationRelation
#print axioms ComputationalConjugacy
#print axioms SegmentedExecutionInvariant
#print axioms BootstrapInvariant
#print axioms CapabilityInvariant
#print axioms ImmutableCoreInvariant
#print axioms CheckpointIntegrity
end GLang
