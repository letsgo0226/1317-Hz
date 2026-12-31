import Std
namespace GAxis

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

theorem CodecRoundTrip (bs : List Byte) : decode (encode bs) = some bs := by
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
  exact ⟨rfl,CodecRoundTrip _⟩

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

theorem SegmentedExecutionInvariant (s : State) (a b : List Bool) :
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
  exact CodecRoundTrip bs


theorem EncodingInjectivity (a b : List Byte) (h : encode a = encode b) : a = b := by
  have e := congrArg decode h
  rw [CodecRoundTrip,CodecRoundTrip] at e
  exact Option.some.inj e

abbrev Index := Fin 10536
abbrev Row := Fin 24
abbrev Col := Fin 439
def coordIndex (r : Row) (c : Col) : Index :=
  ⟨r.val*439+c.val,by have hr := r.isLt; have hc := c.isLt; omega⟩
def row (i : Index) : Row := ⟨i.val/439,by have h := i.isLt; omega⟩
def col (i : Index) : Col := ⟨i.val%439,by omega⟩
theorem coord_roundtrip (i : Index) : coordIndex (row i) (col i) = i := by
  apply Fin.ext
  simp [coordIndex,row,col]
  omega
theorem coord_inverse (r : Row) (c : Col) :
    row (coordIndex r c) = r ∧ col (coordIndex r c) = c := by
  constructor <;> apply Fin.ext <;> simp [row,col,coordIndex] <;>
    have hc := c.isLt <;> omega

def reshape (b : Index → Bool) : Row → Col → Bool := fun r c => b (coordIndex r c)
def flatten (t : Row → Col → Bool) : Index → Bool := fun i => t (row i) (col i)
theorem TensorReshapeRoundTrip (b : Index → Bool) : flatten (reshape b) = b := by
  funext i
  simp [flatten,reshape,coord_roundtrip]
theorem CoordinateProjection (b : Index → Bool) (r : Row) (c : Col) :
    flatten (reshape b) (coordIndex r c) = reshape b r c := by
  rw [TensorReshapeRoundTrip]
  rfl

-- Additional rank-3 and rank-5 views factor the same row coordinate.
def row3 (a : Fin 8) (b : Fin 3) : Row :=
  ⟨a.val*3+b.val,by have ha:=a.isLt; have hb:=b.isLt; omega⟩
def outer3 (r : Row) : Fin 8 := ⟨r.val/3,by have h:=r.isLt; omega⟩
def inner3 (r : Row) : Fin 3 := ⟨r.val%3,by omega⟩
theorem row3_roundtrip (r : Row) : row3 (outer3 r) (inner3 r)=r := by
  apply Fin.ext
  simp [row3,outer3,inner3]
  omega

def reshape3 (b : Index → Bool) : Fin 8 → Fin 3 → Col → Bool :=
  fun a c d => b (coordIndex (row3 a c) d)
def flatten3 (t : Fin 8 → Fin 3 → Col → Bool) : Index → Bool :=
  fun i => t (outer3 (row i)) (inner3 (row i)) (col i)
theorem reshape3_roundtrip (b : Index → Bool) : flatten3 (reshape3 b)=b := by
  funext i
  simp [flatten3,reshape3,row3_roundtrip,coord_roundtrip]

def row5 (a b c : Fin 2) (d : Fin 3) : Row :=
  ⟨((a.val*2+b.val)*2+c.val)*3+d.val,by
    have ha:=a.isLt;have hb:=b.isLt;have hc:=c.isLt;have hd:=d.isLt;omega⟩
def outer5a (r : Row) : Fin 2 := ⟨r.val/12,by have h:=r.isLt;omega⟩
def outer5b (r : Row) : Fin 2 := ⟨(r.val/6)%2,by omega⟩
def outer5c (r : Row) : Fin 2 := ⟨(r.val/3)%2,by omega⟩
theorem row5_roundtrip (r : Row) :
    row5 (outer5a r) (outer5b r) (outer5c r) (inner3 r)=r := by
  apply Fin.ext
  simp [row5,outer5a,outer5b,outer5c,inner3]
  omega
def reshape5 (b : Index → Bool) : Fin 2 → Fin 2 → Fin 2 → Fin 3 → Col → Bool :=
  fun a c d e f => b (coordIndex (row5 a c d e) f)
def flatten5 (t : Fin 2 → Fin 2 → Fin 2 → Fin 3 → Col → Bool) : Index → Bool :=
  fun i => t (outer5a (row i)) (outer5b (row i)) (outer5c (row i)) (inner3 (row i)) (col i)
theorem reshape5_roundtrip (b : Index → Bool) : flatten5 (reshape5 b)=b := by
  funext i
  simp [flatten5,reshape5,row5_roundtrip,coord_roundtrip]

inductive Axis where | S | L | M | T | W | N deriving DecidableEq, Repr
-- Separate functional product, no identification with bit tensor.
def Functional (_ : Axis) := List Bool × Nat
abbrev Product := (a : Axis) → Functional a
def inject (p : Product) (a : Axis) (v : Functional a) : Product :=
  fun i => if h : i=a then h.symm ▸ v else p i
theorem injection_projection (p : Product) (a : Axis) (v : Functional a) :
    inject p a v a = v := by simp [inject]
def Operator (a b : Axis) := Functional a → Functional b
def composeOp {a b c : Axis} (g : Operator b c) (f : Operator a b) : Operator a c :=
  fun x => g (f x)
theorem TypedOperatorComposition (a b c : Axis) (f : Operator a b) (g : Operator b c)
    (x : Functional a) : composeOp g f x = g (f x) := rfl

structure Job where
  core : List Byte
  axis : Axis
  stage : Nat
  budget : Nat
  deriving DecidableEq, Repr

def advance (j : Job) (a : Axis) (authorized revoked valid : Bool) : Job :=
  if authorized && !revoked && valid && decide (j.budget>0) &&
    decide (j.stage<100000) then {j with axis:=a,stage:=j.stage+1,budget:=j.budget-1}
  else j

theorem BootstrapInvariant (j : Job) (a : Axis) (ok r valid : Bool) (h : j.stage≤100000) :
    (advance j a ok r valid).stage≤100000 ∧ (advance j a ok r valid).budget≤j.budget := by
  unfold advance
  split
  next h' =>
    simp only [Bool.and_eq_true,decide_eq_true_eq] at h'
    constructor
    · change j.stage+1≤100000
      omega
    · exact Nat.sub_le _ _
  next _ => exact ⟨h,Nat.le_refl _⟩

theorem ImmutableCoreInvariant (j : Job) (a : Axis) (ok r valid : Bool) :
    (advance j a ok r valid).core=j.core := by
  unfold advance
  split <;> rfl

theorem AuthorizationInvariant (j : Job) (a : Axis) (ok r valid : Bool)
    (h : ok=false ∨ r=true ∨ valid=false) : advance j a ok r valid=j := by
  rcases h with h|h|h <;> simp [advance,h]

abbrev Checkpoint := List Byte × Axis × Nat × Nat
def checkpoint (j : Job) : Checkpoint := (j.core,j.axis,j.stage,j.budget)
def restore (c : Checkpoint) : Job := ⟨c.1,c.2.1,c.2.2.1,c.2.2.2⟩
theorem CheckpointIntegrity (j : Job) (c : Checkpoint) :
    (if c=checkpoint j then some (restore c) else none)=some j ↔ c=checkpoint j := by
  by_cases h : c=checkpoint j
  · subst c
    cases j
    simp [checkpoint,restore]
  · simp [h]

#print axioms CodecRoundTrip
#print axioms BitLengthCorrectness
#print axioms LeadingZeroPreservation
#print axioms SymbolEncodingInjectivity
#print axioms TransitionDeterminism
#print axioms SegmentedExecutionInvariant
#print axioms scan_output
#print axioms OutputDecodingCorrectness
#print axioms EncodingInjectivity
#print axioms coord_roundtrip
#print axioms coord_inverse
#print axioms TensorReshapeRoundTrip
#print axioms CoordinateProjection
#print axioms row3_roundtrip
#print axioms reshape3_roundtrip
#print axioms row5_roundtrip
#print axioms reshape5_roundtrip
#print axioms injection_projection
#print axioms TypedOperatorComposition
#print axioms BootstrapInvariant
#print axioms ImmutableCoreInvariant
#print axioms AuthorizationInvariant
#print axioms CheckpointIntegrity
end GAxis
namespace GOntology
open GAxis
-- Native semantics specification only of deterministic finite modeled scan; not shell semantics.
theorem NativeSemanticSpecification (s : State) (b : Bool) :
    ∃ out : State, out = step s b := ⟨step s b,rfl⟩
theorem SelfReconstruction (bs : List Byte) : decode (encode bs) = some bs :=
  GAxis.CodecRoundTrip bs
theorem TensorRoundTrip (b : Index → Bool) : flatten (reshape b) = b :=
  GAxis.TensorReshapeRoundTrip b
theorem CoordinateIsomorphism (i : Index) : coordIndex (row i) (col i) = i :=
  GAxis.coord_roundtrip i
structure Codec (A B : Type) where
  f : A → B
  g : B → A
  left : ∀ x, g (f x) = x
  right : ∀ y, f (g y) = y
def transform {A B C : Type} (a : Codec A B) (b : Codec A C) (x : B) : C := b.f (a.g x)
theorem CoordinateComposition {A B C D : Type} (b : Codec A B) (c : Codec A C) (d : Codec A D) (x : B) :
    transform c d (transform b c x) = transform b d x := by
  simp [transform, c.left]
def transported {A B : Type} (e : Codec A B) (f : A → A) (x : B) : B := e.f (f (e.g x))
theorem ComputationalConjugacy {A B : Type} (e : Codec A B) (f : A → A) (x : A) :
    transported e f (e.f x) = e.f (f x) := by
  simp [transported,e.left]
theorem transported_iteration {A B : Type} (e : Codec A B) (f : A → A) (x : A) (n : Nat) :
    Nat.rec (e.f x) (fun _ y => transported e f y) n =
      e.f (Nat.rec x (fun _ y => f y) n) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change transported e f (Nat.rec (e.f x) (fun _ y => transported e f y) n) = e.f (f (Nat.rec x (fun _ y => f y) n))
    rw [ih,ComputationalConjugacy]
#print axioms NativeSemanticSpecification
#print axioms SelfReconstruction
#print axioms TensorRoundTrip
#print axioms CoordinateIsomorphism
#print axioms CoordinateComposition
#print axioms ComputationalConjugacy
#print axioms transported_iteration
end GOntology
