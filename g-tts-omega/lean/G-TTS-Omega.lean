import Std

/-!
G–TTS–Ω v0.1: executable finite specification.

No claims about acoustic quality, perceptual fidelity or cryptographic
collision resistance are derivable from these lemmas. The integer codec
is a mathematical model of G's prefix-1, big-endian byte representation.
The bounded decoder is an independently specified algorithm, not a
formal refinement proof of the Python or POSIX Shell implementation.
-/
namespace GTTS

def ByteValid (xs : List Nat) : Prop := ∀ b ∈ xs, b < 256

/-- Least significant byte first. The empty string has integer code 1. -/
def encodeLE : List Nat → Nat
  | [] => 1
  | b :: bs => encodeLE bs * 256 + b

/-- Finite decoder: every recursive call consumes one unit of fuel. -/
def decodeLE : Nat → Nat → Option (List Nat)
  | 0, n => if n = 1 then some [] else none
  | fuel + 1, n =>
    if n = 1 then some []
    else (decodeLE fuel (n / 256)).map (fun bs => n % 256 :: bs)

def encodeBE (xs : List Nat) : Nat := encodeLE xs.reverse

def decodeBE (fuel n : Nat) : Option (List Nat) :=
  (decodeLE fuel n).map List.reverse

theorem encodeLE_positive (xs : List Nat) : 1 ≤ encodeLE xs := by
  induction xs with
  | nil => simp [encodeLE]
  | cons x xs ih =>
    simp only [encodeLE]
    omega

theorem encodeLE_cons_not_sentinel (x : Nat) (xs : List Nat) :
    encodeLE (x :: xs) ≠ 1 := by
  have hp := encodeLE_positive xs
  simp only [encodeLE]
  omega

theorem decodeLE_encodeLE (xs : List Nat) (fuel : Nat)
    (valid : ByteValid xs) (enough : xs.length ≤ fuel) :
    decodeLE fuel (encodeLE xs) = some xs := by
  induction xs generalizing fuel with
  | nil =>
    cases fuel <;> simp [encodeLE, decodeLE]
  | cons x xs ih =>
    have hx : x < 256 := valid x (by simp)
    have hs : ByteValid xs := by
      intro b hb
      exact valid b (by simp [hb])
    have hp := encodeLE_positive xs
    have hnot : encodeLE xs * 256 + x ≠ 1 := by omega
    have hdiv : (encodeLE xs * 256 + x) / 256 = encodeLE xs := by omega
    have hmod : (encodeLE xs * 256 + x) % 256 = x := by omega
    cases fuel with
    | zero => simp at enough
    | succ n =>
      have hn : xs.length ≤ n := by simp at enough; omega
      simp only [encodeLE, decodeLE, if_neg hnot, hdiv, hmod]
      rw [ih n hs hn]
      rfl

theorem decodeBE_encodeBE (xs : List Nat) (fuel : Nat)
    (valid : ByteValid xs) (enough : xs.length ≤ fuel) :
    decodeBE fuel (encodeBE xs) = some xs := by
  have hvalid : ByteValid xs.reverse := by
    intro x hx
    exact valid x (by simpa using hx)
  have hlen : xs.reverse.length ≤ fuel := by simpa using enough
  simp only [decodeBE, encodeBE]
  rw [decodeLE_encodeLE xs.reverse fuel hvalid hlen]
  simp

/-- Byte-count fuel is not part of the encoded integer: any sufficient fuel works. -/
theorem bigEndian_fuel_independent (xs : List Nat) (f g : Nat)
    (h : ByteValid xs) (hf : xs.length ≤ f) (hg : xs.length ≤ g) :
    decodeBE f (encodeBE xs) = decodeBE g (encodeBE xs) := by
  rw [decodeBE_encodeBE xs f h hf, decodeBE_encodeBE xs g h hg]

theorem encodeBE_injective_valid (xs ys : List Nat)
    (hx : ByteValid xs) (hy : ByteValid ys)
    (heq : encodeBE xs = encodeBE ys) : xs = ys := by
  have hxf : xs.length ≤ xs.length + ys.length := by omega
  have hyf : ys.length ≤ xs.length + ys.length := by omega
  have ax := decodeBE_encodeBE xs (xs.length + ys.length) hx hxf
  have ay := decodeBE_encodeBE ys (xs.length + ys.length) hy hyf
  rw [heq] at ax
  rw [ay] at ax
  exact Option.some.inj ax.symm

/-- Reproducible metadata, using byte offsets (not Unicode code-point offsets). -/
structure Segment where
  startByte : Nat
  bytes : List Nat
deriving Repr, DecidableEq

def packFrom (start : Nat) : List (List Nat) → List Segment
  | [] => []
  | b :: bs => ⟨start, b⟩ :: packFrom (start + b.length) bs

def payloads (segs : List Segment) : List (List Nat) :=
  segs.map Segment.bytes

def concat (chunks : List (List Nat)) : List Nat :=
  chunks.foldr List.append []

def reconstruct (segs : List Segment) : List Nat :=
  concat (payloads segs)

def totalBytes (chunks : List (List Nat)) : Nat :=
  chunks.foldr (fun xs n => xs.length + n) 0

def contiguousFrom (start : Nat) : List Segment → Prop
  | [] => True
  | seg :: rest =>
    seg.startByte = start ∧ contiguousFrom (start + seg.bytes.length) rest

theorem payloads_packFrom (chunks : List (List Nat)) (start : Nat) :
    payloads (packFrom start chunks) = chunks := by
  induction chunks generalizing start with
  | nil => rfl
  | cons x xs ih =>
    simp only [packFrom, payloads, List.map_cons, List.cons.injEq, true_and]
    exact ih (start + x.length)

theorem reconstruct_packFrom (chunks : List (List Nat)) (start : Nat) :
    reconstruct (packFrom start chunks) = concat chunks := by
  simp [reconstruct, payloads_packFrom]

theorem concat_length (chunks : List (List Nat)) :
    (concat chunks).length = totalBytes chunks := by
  induction chunks with
  | nil => rfl
  | cons x xs ih =>
    change (x ++ concat xs).length = x.length + totalBytes xs
    rw [List.length_append, ih]

theorem packFrom_contiguous (chunks : List (List Nat)) (start : Nat) :
    contiguousFrom start (packFrom start chunks) := by
  induction chunks generalizing start with
  | nil => trivial
  | cons x xs ih =>
    simp only [packFrom, contiguousFrom, true_and]
    exact ih (start + x.length)

theorem packFrom_segment_count (chunks : List (List Nat)) (start : Nat) :
    (packFrom start chunks).length = chunks.length := by
  induction chunks generalizing start with
  | nil => rfl
  | cons x xs ih =>
    simp [packFrom, ih]

/-- Metadata validity and exact reconstruction for arbitrary source subdivisions.
The caller must independently establish that `chunks` is a subdivision of source. -/
theorem packFrom_exact_source (source : List Nat) (chunks : List (List Nat))
    (h : concat chunks = source) :
    reconstruct (packFrom 0 chunks) = source ∧
      contiguousFrom 0 (packFrom 0 chunks) ∧
      (reconstruct (packFrom 0 chunks)).length = totalBytes chunks := by
  constructor
  · rw [reconstruct_packFrom, h]
  constructor
  · exact packFrom_contiguous chunks 0
  · rw [reconstruct_packFrom, concat_length]

/-- Exactly the signed PCM16 integer range, no perception assumptions. -/
def PCM16 (xs : List Int) : Prop :=
  ∀ x ∈ xs, -32768 ≤ x ∧ x ≤ 32767

theorem pcm16_nil : PCM16 [] := by simp [PCM16]

theorem pcm16_append (xs ys : List Int) (hx : PCM16 xs) (hy : PCM16 ys) :
    PCM16 (xs ++ ys) := by
  intro x h
  rcases List.mem_append.mp h with h | h
  · exact hx x h
  · exact hy x h

theorem pcm16_append_iff (xs ys : List Int) :
    PCM16 (xs ++ ys) ↔ PCM16 xs ∧ PCM16 ys := by
  constructor
  · intro h
    constructor
    · intro x hx
      exact h x (List.mem_append.mpr (Or.inl hx))
    · intro x hy
      exact h x (List.mem_append.mpr (Or.inr hy))
  · intro h
    exact pcm16_append xs ys h.1 h.2

def concatPCM (chunks : List (List Int)) : List Int :=
  chunks.foldr List.append []

def sampleCount (chunks : List (List Int)) : Nat :=
  chunks.foldr (fun c n => c.length + n) 0

theorem pcm16_concat (chunks : List (List Int))
    (h : ∀ c ∈ chunks, PCM16 c) : PCM16 (concatPCM chunks) := by
  induction chunks with
  | nil => exact pcm16_nil
  | cons x xs ih =>
    have hx : PCM16 x := h x (by simp)
    have hr : ∀ c ∈ xs, PCM16 c := by
      intro c hc
      exact h c (by simp [hc])
    exact pcm16_append x (concatPCM xs) hx (ih hr)

theorem concatPCM_length (chunks : List (List Int)) :
    (concatPCM chunks).length = sampleCount chunks := by
  induction chunks with
  | nil => rfl
  | cons x xs ih =>
    change (x ++ concatPCM xs).length = x.length + sampleCount xs
    rw [List.length_append, ih]

/-- Subdivision length and byte encoding roundtrip preserve exact input.
Audio output quality is deliberately not an output of this theorem. -/
theorem source_pipeline_roundtrip (source : List Nat) (chunks : List (List Nat))
    (h : concat chunks = source) (valid : ByteValid source) :
    decodeBE source.length (encodeBE (reconstruct (packFrom 0 chunks))) =
      some source := by
  rw [reconstruct_packFrom, h]
  exact decodeBE_encodeBE source source.length valid (by omega)

/-- Empty and singleton, leading and trailing NUL, UTF-8 example and PCM bounds. -/
example : encodeBE [] = 1 := by decide
example : encodeBE [0] = 256 := by decide
example : encodeBE [0, 255] = 65791 := by decide
example : decodeBE 2 65791 = some [0, 255] := by decide
example : decodeBE 2 (encodeBE [255, 0]) = some [255, 0] := by decide
example : decodeBE 3 (encodeBE [231, 144, 134]) = some [231, 144, 134] := by decide
example : decodeBE 0 256 = none := by decide
example : reconstruct (packFrom 0 [[0], [], [255, 128]]) = [0, 255, 128] := by decide
example : sampleCount [[-32768, 0], [], [32767]] = 3 := by decide
example : contiguousFrom 0 (packFrom 0 [[0], [], [255, 128]]) := by
  exact packFrom_contiguous _ _
example : PCM16 (concatPCM [[-32768, 0], [], [32767]]) := by
  intro x hx
  simp [concatPCM] at hx
  rcases hx with h | h | h <;> subst x <;> omega

#print axioms encodeLE_positive
#print axioms encodeLE_cons_not_sentinel
#print axioms decodeLE_encodeLE
#print axioms decodeBE_encodeBE
#print axioms bigEndian_fuel_independent
#print axioms encodeBE_injective_valid
#print axioms payloads_packFrom
#print axioms reconstruct_packFrom
#print axioms concat_length
#print axioms packFrom_contiguous
#print axioms packFrom_segment_count
#print axioms packFrom_exact_source
#print axioms pcm16_nil
#print axioms pcm16_append
#print axioms pcm16_append_iff
#print axioms pcm16_concat
#print axioms concatPCM_length
#print axioms source_pipeline_roundtrip

end GTTS
