import Std

/-!
G–Lingua–Ω: bounded formal specification of byte encoding,
source segmentation, scalar values, timeline indexing, identifiability,
candidate correction and finite concrete checks. This is not an OCR or
speech quality theorem. All data-dependent correctness conditions are explicit.
-/
namespace GLingua

abbrev Byte := Fin 256

/-- Little-endian auxiliary representation, separating a sentinel digit. -/
def encodeLE : List Byte → Nat
  | [] => 1
  | b :: bs => encodeLE bs * 256 + b.val

def decodeLE : Nat → Nat → Option (List Byte)
  | 0, n => if n = 1 then some [] else none
  | k + 1, n =>
    if n = 1 then some []
    else if n < 256 then none
    else (decodeLE k (n / 256)).map
      (fun bs => ⟨n % 256, Nat.mod_lt _ (by decide)⟩ :: bs)

theorem encodeLE_positive (bs : List Byte) : 1 ≤ encodeLE bs := by
  induction bs with
  | nil => decide
  | cons b bs ih => simp [encodeLE]; omega

theorem decodeLE_roundtrip (bs : List Byte) :
    decodeLE bs.length (encodeLE bs) = some bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
      have hp := encodeLE_positive bs
      have hb := b.isLt
      have hn : ¬ encodeLE bs * 256 + b.val = 1 := by omega
      have hm : ¬ encodeLE bs * 256 + b.val < 256 := by omega
      have hq : (encodeLE bs * 256 + b.val) / 256 = encodeLE bs := by omega
      have hr : (encodeLE bs * 256 + b.val) % 256 = b.val := by omega
      simp [List.length, encodeLE, decodeLE, hn, hm, hq, hr, ih]

/-- Any fuel at least the number of bytes suffices, including leading zeros. -/
theorem decodeLE_roundtrip_enough (bs : List Byte) (fuel : Nat)
    (h : bs.length ≤ fuel) : decodeLE fuel (encodeLE bs) = some bs := by
  induction bs generalizing fuel with
  | nil => cases fuel <;> rfl
  | cons b bs ih =>
    cases fuel with
    | zero => simp at h
    | succ k =>
      have hk : bs.length ≤ k := by simpa using h
      have hp := encodeLE_positive bs
      have hb := b.isLt
      have hn : ¬ encodeLE bs * 256 + b.val = 1 := by omega
      have hm : ¬ encodeLE bs * 256 + b.val < 256 := by omega
      have hq : (encodeLE bs * 256 + b.val) / 256 = encodeLE bs := by omega
      have hr : (encodeLE bs * 256 + b.val) % 256 = b.val := by omega
      simp [encodeLE, decodeLE, hn, hm, hq, hr, ih k hk]

/-- Big-endian base-256 sentinel model used by G's byte-to-integer encoding. -/
def encode (bs : List Byte) : Nat := encodeLE bs.reverse

def decode (fuel n : Nat) : Option (List Byte) :=
  (decodeLE fuel n).map List.reverse

theorem decode_encode (bs : List Byte) :
    decode bs.length (encode bs) = some bs := by
  have h := decodeLE_roundtrip bs.reverse
  simp only [List.length_reverse] at h
  simp [decode, encode, h]

theorem decode_encode_enough (bs : List Byte) (fuel : Nat)
    (h : bs.length ≤ fuel) : decode fuel (encode bs) = some bs := by
  have h' : bs.reverse.length ≤ fuel := by simpa using h
  simp [decode, encode, decodeLE_roundtrip_enough bs.reverse fuel h']

theorem encode_injective (x y : List Byte) (h : encode x = encode y) : x = y := by
  let fuel := max x.length y.length
  have hx := decode_encode_enough x fuel (Nat.le_max_left _ _)
  have hy := decode_encode_enough y fuel (Nat.le_max_right _ _)
  rw [h, hy] at hx
  exact (Option.some.inj hx).symm

theorem encode_appendByte (bs : List Byte) (b : Byte) :
    encode (bs ++ [b]) = 256 * encode bs + b.val := by
  simp [encode, encodeLE, List.reverse_append, Nat.mul_comm]

/-- Decoder fuel is supplied as a bound; it does not alter the encoded bytes. -/
theorem encode_empty : encode [] = 1 := rfl

/-- Unicode scalar values exclude surrogate code points. No glyph normalization. -/
def ScalarValid (n : Nat) : Prop :=
  n ≤ 0x10FFFF ∧ (n < 0xD800 ∨ 0xDFFF < n)

instance (n : Nat) : Decidable (ScalarValid n) := by
  unfold ScalarValid
  infer_instance

def Scalar := { n : Nat // ScalarValid n }

def scalarEncode (s : Scalar) : Nat := s.val

def scalarDecode (n : Nat) : Option Scalar :=
  if h : ScalarValid n then some ⟨n, h⟩ else none

theorem scalar_roundtrip (s : Scalar) : scalarDecode (scalarEncode s) = some s := by
  rcases s with ⟨n, h⟩
  simp [scalarDecode, scalarEncode, h]

theorem scalar_reject_invalid (n : Nat) (h : ¬ ScalarValid n) :
    scalarDecode n = none := by simp [scalarDecode, h]

theorem scalar_encode_injective (x y : Scalar)
    (h : scalarEncode x = scalarEncode y) : x = y := by
  exact Subtype.ext h

/-- Order-preserving two-part source segmentation. -/
def cut {α : Type} (n : Nat) (xs : List α) : List α × List α :=
  (xs.take n, xs.drop n)

def reassemble {α : Type} (parts : List α × List α) : List α :=
  parts.1 ++ parts.2

theorem reassemble_cut {α : Type} (n : Nat) (xs : List α) :
    reassemble (cut n xs) = xs := by
  simp [reassemble, cut]

theorem cut_preserves_coverage {α : Type} (n : Nat) (xs : List α) :
    (cut n xs).1.length + (cut n xs).2.length = xs.length := by
  have h := congrArg List.length (reassemble_cut n xs)
  simpa [reassemble] using h

/-- Reassembly of an ordered collection of chunks preserves the originals. -/
def splitThree {α : Type} (n m : Nat) (xs : List α) : List (List α) :=
  [xs.take n, (xs.drop n).take m, (xs.drop n).drop m]

theorem reassemble_three {α : Type} (n m : Nat) (xs : List α) :
    (splitThree n m xs).flatten = xs := by
  change xs.take n ++ ((xs.drop n).take m ++ ((xs.drop n).drop m ++ [])) = xs
  rw [List.append_nil, List.take_append_drop, List.take_append_drop]

/-- Intervals are consecutive half-open ranges measured in integer samples. -/
abbrev Interval := Nat × Nat

def timeline : Nat → List Nat → List Interval
  | _, [] => []
  | start, d :: ds =>
    (start, start + d) :: timeline (start + d) ds

def chain : Nat → Nat → List Interval → Prop
  | start, stop, [] => start = stop
  | start, stop, (a,b) :: rs => a = start ∧ a ≤ b ∧ chain b stop rs

theorem timeline_segments (start : Nat) (ds : List Nat) :
    (timeline start ds).length = ds.length := by
  induction ds generalizing start with
  | nil => rfl
  | cons d ds ih => simp [timeline, ih]

theorem timeline_coverage (start : Nat) (ds : List Nat) :
    chain start (start + ds.sum) (timeline start ds) := by
  induction ds generalizing start with
  | nil => simp [timeline, chain]
  | cons d ds ih =>
    simp [timeline, chain, List.sum_cons, ← Nat.add_assoc, ih]

theorem timeline_first_interval (start d : Nat) (ds : List Nat) :
    (timeline start (d :: ds)).head? = some (start,start+d) := rfl

/-- Abstract imaging, with source-level recovery defined separately. -/
def LeftInverse {α β : Type} (image : α → β) (recover : β → α) : Prop :=
  ∀ x, recover (image x) = x

theorem exact_reconstruction_condition {α β : Type}
    (image : α → β) (recover : β → α)
    (h : LeftInverse image recover) (x : α) : recover (image x) = x :=
  h x

theorem no_collision_with_exact_reconstruction {α β : Type}
    (image : α → β) (recover : β → α) (h : LeftInverse image recover)
    (x y : α) (eq : image x = image y) : x = y := by
  calc
    x = recover (image x) := (h x).symm
    _ = recover (image y) := congrArg recover eq
    _ = y := h y

theorem collision_implies_no_exact_reconstruction {α β : Type}
    (image : α → β) (x y : α) (ne : x ≠ y) (eq : image x = image y) :
    ¬ ∃ recover, LeftInverse image recover := by
  intro ⟨r,h⟩
  exact ne (no_collision_with_exact_reconstruction image r h x y eq)

/-- A completely obscured pixel image cannot distinguish distinct glyphs. -/
def obscuredGlyph (_ : Bool) : Nat := 0

theorem obscured_glyph_counterexample :
    ¬ ∃ recover, LeftInverse obscuredGlyph recover := by
  exact collision_implies_no_exact_reconstruction obscuredGlyph false true
    (by decide) rfl

/-- Correction never deletes source observation; it adds a separate replacement
only when independent verification supplies a certificate flag. -/
structure Observation where
  source : Nat
  candidate : Option Nat
  certified : Bool
  deriving DecidableEq, Repr

def display (o : Observation) : Nat :=
  if o.certified then o.candidate.getD o.source else o.source

def propose (o : Observation) (next : Option Nat) (ok : Bool) : Observation :=
  { o with candidate := next, certified := ok }

theorem propose_preserves_source (o : Observation) (next : Option Nat) (ok : Bool) :
    (propose o next ok).source = o.source := rfl

theorem unverified_preserves_display (o : Observation) (next : Option Nat) :
    display (propose o next false) = o.source := rfl

/-- Fixed external evidence yields a stable projection. This does not claim
arbitrary OCR correction algorithms converge. -/
def correct (next : Option Nat) (ok : Bool) (o : Observation) : Observation :=
  propose o next ok

theorem correction_idempotent (next : Option Nat) (ok : Bool) (o : Observation) :
    correct next ok (correct next ok o) = correct next ok o := by
  cases o
  rfl

def iterate {α : Type} (f : α → α) : Nat → α → α
  | 0, x => x
  | k+1, x => f (iterate f k x)

theorem correction_stable_after_first (next : Option Nat) (ok : Bool)
    (o : Observation) (k : Nat) :
    iterate (correct next ok) (k+1) o = correct next ok o := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change correct next ok (iterate (correct next ok) (k+1) o) = _
    rw [ih, correction_idempotent]

/-- Concrete finite fixtures used by the external Python/G differential test. -/
theorem finite_bytes_example :
    encode [0,65,255] = 16794111 ∧
    decode 3 16794111 = some [0,65,255] := by
  decide

theorem finite_scalar_examples :
    scalarEncode ⟨0x4E2D, by decide⟩ = 0x4E2D ∧
    scalarDecode 0xD800 = none := by
  constructor
  · rfl
  · apply scalar_reject_invalid
    decide

theorem finite_timing_example :
    timeline 0 [3,5,2] = [(0,3),(3,8),(8,10)] := by decide

theorem finite_correction_example :
    display { source := 65, candidate := some 66, certified := false } = 65 ∧
    display { source := 65, candidate := some 66, certified := true } = 66 := by
  decide

#print axioms encodeLE_positive
#print axioms decodeLE_roundtrip
#print axioms decodeLE_roundtrip_enough
#print axioms decode_encode
#print axioms decode_encode_enough
#print axioms encode_injective
#print axioms encode_appendByte
#print axioms encode_empty
#print axioms scalar_roundtrip
#print axioms scalar_reject_invalid
#print axioms scalar_encode_injective
#print axioms reassemble_cut
#print axioms cut_preserves_coverage
#print axioms reassemble_three
#print axioms timeline_segments
#print axioms timeline_coverage
#print axioms timeline_first_interval
#print axioms exact_reconstruction_condition
#print axioms no_collision_with_exact_reconstruction
#print axioms collision_implies_no_exact_reconstruction
#print axioms obscured_glyph_counterexample
#print axioms propose_preserves_source
#print axioms unverified_preserves_display
#print axioms correction_idempotent
#print axioms correction_stable_after_first
#print axioms finite_bytes_example
#print axioms finite_scalar_examples
#print axioms finite_timing_example
#print axioms finite_correction_example

end GLingua
