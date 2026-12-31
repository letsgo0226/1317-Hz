import Std
namespace GBit

-- An explicit eight-coordinate byte, MSB first.
structure Byte where
  b7 : Bool
  b6 : Bool
  b5 : Bool
  b4 : Bool
  b3 : Bool
  b2 : Bool
  b1 : Bool
  b0 : Bool
  deriving DecidableEq, Repr

def byteBits (b : Byte) : List Bool :=
  [b.b7,b.b6,b.b5,b.b4,b.b3,b.b2,b.b1,b.b0]

def encode : List Byte → List Bool
  | [] => []
  | b::bs => byteBits b ++ encode bs

def decode : List Bool → Option (List Byte)
  | [] => some []
  | a::b::c::d::e::f::g::h::tail =>
      (decode tail).map (fun bs => Byte.mk a b c d e f g h :: bs)
  | _ => none

theorem BitByteRoundTrip (bs : List Byte) : decode (encode bs) = some bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    cases b
    simp [encode,byteBits,decode,ih]

theorem BitLengthCorrectness (bs : List Byte) : (encode bs).length = 8 * bs.length := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    simp [encode,byteBits,ih,Nat.mul_succ,Nat.add_comm]
    omega

def zeroByte : Byte := ⟨false,false,false,false,false,false,false,false⟩

theorem LeadingZeroPreservation (bs : List Byte) :
    encode (zeroByte::bs) = List.replicate 8 false ++ encode bs ∧
    decode (encode (zeroByte::bs)) = some (zeroByte::bs) := by
  exact ⟨rfl,BitByteRoundTrip _⟩

inductive Symbol where | blank | zero | one deriving DecidableEq, Repr

def code : Symbol → Nat
  | .blank => 0
  | .zero => 1
  | .one => 2

theorem SymbolEncodingInjectivity (a b : Symbol) (h : code a = code b) : a = b := by
  cases a <;> cases b <;> simp_all [code]

structure State where
  q : Nat
  head : Nat
  emitted : List Bool
  deriving DecidableEq, Repr

-- Only the identity scan, not an arbitrary TM.
inductive Transition : State → Bool → State → Prop where
  | scan (s : State) (b : Bool) :
    Transition s b ⟨s.q,s.head+1,s.emitted++[b]⟩

theorem TransitionDeterminism (s a c : State) (b : Bool)
    (ha : Transition s b a) (hc : Transition s b c) : a = c := by
  cases ha
  cases hc
  rfl

def step (s : State) (b : Bool) : State :=
  ⟨s.q,s.head+1,s.emitted++[b]⟩

def scan (s : State) (bits : List Bool) : State := bits.foldl step s

theorem SegmentedExecutionEquivalence (s : State) (a b : List Bool) :
    scan s (a++b) = scan (scan s a) b := by
  simp [scan,List.foldl_append]

theorem scan_output (s : State) (bits : List Bool) :
    (scan s bits).emitted = s.emitted ++ bits := by
  induction bits generalizing s with
  | nil => simp [scan]
  | cons b bs ih =>
    change (scan (step s b) bs).emitted = _
    simp [ih,step,List.append_assoc]

theorem OutputDecodingCorrectness (bs : List Byte) :
    decode (scan ⟨0,0,[]⟩ (encode bs)).emitted = some bs := by
  rw [scan_output]
  exact BitByteRoundTrip bs

structure Job where
  core : List Byte
  output : List Bool
  deriving DecidableEq, Repr

def generate (j : Job) (rules : List Byte) (approved revoked verified : Bool) : Job :=
  if approved && !revoked && verified then {j with output := encode rules} else j

theorem CoreImmutability (j : Job) (rules : List Byte) (a r v : Bool) :
    (generate j rules a r v).core = j.core := by
  unfold generate
  split <;> rfl

-- Separate explicit external generation rules; not inferred intelligence.
theorem TranslationReproducibility (j k : Job) (rules : List Byte)
    (h : j.core = k.core) :
    generate j rules true false true = generate k rules true false true := by
  cases j
  cases k
  simp [generate] at *
  exact h

theorem AuthorizationInvariant (j : Job) (rules : List Byte) (a r v : Bool)
    (h : a = false ∨ r = true ∨ v = false) : generate j rules a r v = j := by
  rcases h with h|h|h <;> simp [generate,h]

#print axioms BitByteRoundTrip
#print axioms BitLengthCorrectness
#print axioms LeadingZeroPreservation
#print axioms SymbolEncodingInjectivity
#print axioms TransitionDeterminism
#print axioms SegmentedExecutionEquivalence
#print axioms scan_output
#print axioms OutputDecodingCorrectness
#print axioms CoreImmutability
#print axioms TranslationReproducibility
#print axioms AuthorizationInvariant
end GBit
