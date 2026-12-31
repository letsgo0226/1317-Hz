import Std

/-! Abstract finite model. The list codec captures a sentinel-based representation,
not a proof of Python integer/byte semantics. The marker semantics are modeled
separately from shell execution, OS, external content and empirical identity. -/
namespace GBootstrap

abbrev Bytes := List Nat

def encode (x : Bytes) : Bytes := 1 :: x

def decode : Bytes → Option Bytes
  | 1 :: xs => some xs
  | _ => none

theorem CodecRoundTrip (x : Bytes) : decode (encode x) = some x := rfl

theorem SelfReconstruction (g : Bytes) (r : Bytes)
    (h : decode (encode g) = some r) : r = g := by
  rw [CodecRoundTrip] at h
  exact (Option.some.inj h).symm

theorem EncodingInjectivity {x y : Bytes} (h : encode x = encode y) : x = y := by
  have e := congrArg decode h
  rw [CodecRoundTrip, CodecRoundTrip] at e
  exact Option.some.inj e

structure State where
  core : Bytes
  policy : Bool × Bool
  stage : Nat
  deriving Repr, DecidableEq

def permitted (authorized revoked verified : Bool) (s : State) : Bool :=
  authorized && !revoked && verified && (s.stage < 7)

def advance (authorized revoked verified : Bool) (s : State) : State :=
  if permitted authorized revoked verified s then {s with stage := s.stage + 1}
  else s

theorem CoreImmutability (a r v : Bool) (s : State) :
    (advance a r v s).core = s.core := by
  unfold advance
  split <;> rfl

theorem AuthorizationInvariant (a r v : Bool) (s : State) :
    (a = false ∨ r = true) → advance a r v s = s := by
  intro h
  rcases h with ha | hr
  · simp [advance, permitted, ha]
  · simp [advance, permitted, hr]

theorem BootstrapInvariant (a r v : Bool) (s : State) (h : s.stage ≤ 7) :
    (advance a r v s).policy = s.policy ∧ (advance a r v s).stage ≤ 7 := by
  unfold advance
  split
  next hp =>
    constructor
    · rfl
    · have hs : s.stage < 7 := by
        unfold permitted at hp
        simp only [Bool.and_eq_true, decide_eq_true_eq] at hp
        exact hp.2
      change s.stage + 1 ≤ 7
      omega
  next _ => exact ⟨rfl,h⟩

-- Abstract emission writes the next descriptor marker; no semantic operation.
def markerStep (s : Nat × List Nat) : Nat × List Nat :=
  (s.1 + 1, s.2 ++ [s.1 + 1])

theorem TransitionCorrectness (q : Nat) (t : List Nat) :
    markerStep (q,t) = (q+1,t ++ [q+1]) := rfl

def checkpoint (s : State) : Bytes × (Bool × Bool) × Nat :=
  (s.core,s.policy,s.stage)

def restore (c : Bytes × (Bool × Bool) × Nat) : State :=
  ⟨c.1,c.2.1,c.2.2⟩

theorem CheckpointIntegrity (s : State) : restore (checkpoint s) = s := by
  cases s
  rfl

#print axioms CodecRoundTrip
#print axioms SelfReconstruction
#print axioms EncodingInjectivity
#print axioms CoreImmutability
#print axioms AuthorizationInvariant
#print axioms BootstrapInvariant
#print axioms TransitionCorrectness
#print axioms CheckpointIntegrity
end GBootstrap
