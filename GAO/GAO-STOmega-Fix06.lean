import Std

/- G–Anamnesis–Ω: candidate formal model, not yet checked by Lean.
   No claim about human cognition or physical audio transmission. -/
namespace GAO

abbrev Text := List (Fin 256)

-- Abstract reversible transport: the hypothesis is explicit.
structure Codec (A B : Type) where
  encode : A → B
  decode : B → A
  roundtrip : ∀ a, decode (encode a) = a

def Codec.comp {A B C : Type} (f : Codec A B) (g : Codec B C) : Codec A C where
  encode := fun a => g.encode (f.encode a)
  decode := fun c => f.decode (g.decode c)
  roundtrip := by
    intro a
    rw [g.roundtrip, f.roundtrip]

theorem codec_injective {A B : Type} (c : Codec A B) {a b : A}
    (h : c.encode a = c.encode b) : a = b := by
  have h' := congrArg c.decode h
  rw [c.roundtrip, c.roundtrip] at h'
  exact h'

-- A constructive natural-number encoding (base 257, nonzero digits).
-- This is an alternative to the Python prototype's shortlex rank.
def encodeText : Text → Nat
  | [] => 0
  | b :: bs => 257 * encodeText bs + (b.val + 1)

theorem encodeText_mod (b : Fin 256) (bs : Text) :
    encodeText (b :: bs) % 257 = b.val + 1 := by
  change (257 * encodeText bs + (b.val + 1)) % 257 = b.val + 1
  have hb : b.val < 256 := b.isLt
  omega

-- Prime marking needs only p ≥ 2 for distinguishability.
def mark (p : Nat) (b : Bool) : Nat := if b then p else p * p

def recover (p c : Nat) : Bool := c == p

theorem mark_roundtrip (p : Nat) (hp : 2 ≤ p) (b : Bool) :
    recover p (mark p b) = b := by
  cases b with
  | false =>
    have h : p * p ≠ p := by
      have hh : p * 2 ≤ p * p := Nat.mul_le_mul_left p hp
      omega
    simp [recover, mark, h]
  | true => simp [recover, mark]

-- Discrete multiplicative retention model; not a real exponential proof.
def retention (r : Nat) (t : Nat) : Nat := r ^ t

theorem retention_semigroup (r t s : Nat) :
    retention r (t + s) = retention r t * retention r s := by
  exact Nat.pow_add r t s

-- A fixed state remains fixed under every finite iteration.
def evolve {A : Type} (f : A → A) : Nat → A → A
  | 0, x => x
  | n+1, x => f (evolve f n x)

theorem fixed_evolve {A : Type} (f : A → A) (x : A)
    (h : f x = x) (n : Nat) : evolve f n x = x := by
  induction n with
  | zero => rfl
  | succ n ih => simp [evolve, ih, h]

#print axioms codec_injective
#print axioms encodeText_mod
#print axioms mark_roundtrip
#print axioms retention_semigroup
#print axioms fixed_evolve

-- Full injectivity of the base-257 text encoding.
theorem encodeText_injective (xs ys : Text)
    (h : encodeText xs = encodeText ys) : xs = ys := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => rfl
    | cons b bs =>
      change 0 = 257 * encodeText bs + (b.val + 1) at h
      omega
  | cons a as ih =>
    cases ys with
    | nil =>
      change 257 * encodeText as + (a.val + 1) = 0 at h
      omega
    | cons b bs =>
      have hm := congrArg (fun n : Nat => n % 257) h
      change encodeText (a :: as) % 257 = encodeText (b :: bs) % 257 at hm
      rw [encodeText_mod, encodeText_mod] at hm
      have hv : a.val = b.val := by omega
      have hab : a = b := Fin.ext hv
      subst b
      change 257 * encodeText as + (a.val + 1) =
        257 * encodeText bs + (a.val + 1) at h
      have ht : encodeText as = encodeText bs := by omega
      rw [ih bs ht]

-- A fixed finite signal cannot encode two different texts reversibly.
theorem distinct_signals {S : Type} (c : Codec Text S)
    (a b : Text) (h : a ≠ b) : c.encode a ≠ c.encode b := by
  intro he
  exact h (codec_injective c he)

#print axioms Codec.comp
#print axioms encodeText_injective
#print axioms distinct_signals


-- Executable bounded decoder; zero or invalid digits stop decoding.
def decodeFuel : Nat → Nat → Text
  | 0, _ => []
  | k+1, n =>
    if h : 0 < n % 257 ∧ n % 257 ≤ 256 then
      ⟨n % 257 - 1, by omega⟩ :: decodeFuel k (n / 257)
    else []

theorem encodeText_div (b : Fin 256) (bs : Text) :
    encodeText (b :: bs) / 257 = encodeText bs := by
  change (257 * encodeText bs + (b.val + 1)) / 257 = encodeText bs
  have hb := b.isLt
  omega

theorem decodeFuel_roundtrip (xs : Text) (k : Nat)
    (hk : xs.length ≤ k) : decodeFuel k (encodeText xs) = xs := by
  induction xs generalizing k with
  | nil =>
    cases k <;> simp [decodeFuel, encodeText]
  | cons b bs ih =>
    cases k with
    | zero => simp at hk
    | succ k =>
      have hb := b.isLt
      have hd : 0 < encodeText (b :: bs) % 257 ∧
          encodeText (b :: bs) % 257 ≤ 256 := by
        rw [encodeText_mod]
        omega
      have ht : bs.length ≤ k := by
        simp only [List.length_cons] at hk
        omega
      simp only [decodeFuel, dite_eq_left hd, encodeText_div, ih k ht]
      congr 1
      apply Fin.ext
      change encodeText (b :: bs) % 257 - 1 = b.val
      rw [encodeText_mod]
      omega

theorem length_le_encodeText (xs : Text) : xs.length ≤ encodeText xs := by
  induction xs with
  | nil => simp [encodeText]
  | cons b bs ih =>
    simp only [List.length_cons, encodeText]
    omega

def decodeText (n : Nat) : Text := decodeFuel n n

theorem decodeText_roundtrip (xs : Text) : decodeText (encodeText xs) = xs :=
  decodeFuel_roundtrip xs (encodeText xs) (length_le_encodeText xs)

def textNatCodec : Codec Text Nat where
  encode := encodeText
  decode := decodeText
  roundtrip := decodeText_roundtrip

#print axioms encodeText_div
#print axioms decodeFuel_roundtrip
#print axioms length_le_encodeText
#print axioms decodeText_roundtrip
#print axioms textNatCodec


-- A total computable enumeration, allowing repetitions and invalid codes.
def generateText (n : Nat) : Text := decodeText n

theorem generateText_complete (xs : Text) :
    ∃ n : Nat, generateText n = xs := by
  exact ⟨encodeText xs, decodeText_roundtrip xs⟩

theorem generateText_at_code (xs : Text) :
    generateText (encodeText xs) = xs :=
  decodeText_roundtrip xs

theorem distinct_text_indices (xs ys : Text) (h : xs ≠ ys) :
    encodeText xs ≠ encodeText ys := by
  intro he
  exact h (encodeText_injective xs ys he)

#print axioms generateText_complete
#print axioms generateText_at_code
#print axioms distinct_text_indices


-- Ideal discrete sample symbols, not a physical waveform or neural decoder.
abbrev Sample := Fin 256
abbrev Signal := List Sample

def encodeSample (b : Fin 256) : Sample := b
def decodeSample (s : Sample) : Fin 256 := s

def encodeSignal (xs : Text) : Signal := xs.map encodeSample
def decodeSignal (ss : Signal) : Text := ss.map decodeSample

theorem signal_roundtrip (xs : Text) :
    decodeSignal (encodeSignal xs) = xs := by
  induction xs with
  | nil => rfl
  | cons b bs ih =>
    simp [decodeSignal, encodeSignal, encodeSample, decodeSample] at *
    exact ih

def discreteSignalCodec : Codec Text Signal where
  encode := encodeSignal
  decode := decodeSignal
  roundtrip := signal_roundtrip

theorem signal_length (xs : Text) :
    (encodeSignal xs).length = xs.length := by
  simp [encodeSignal]

theorem generated_signal_complete (xs : Text) :
    ∃ n : Nat, decodeSignal (encodeSignal (generateText n)) = xs := by
  refine ⟨encodeText xs, ?_⟩
  rw [signal_roundtrip, generateText_at_code]

#print axioms signal_roundtrip
#print axioms discreteSignalCodec
#print axioms signal_length
#print axioms generated_signal_complete


-- G's sentinel encoding uses big-endian base 256 with initial accumulator 1.
def gStep (n : Nat) (b : Fin 256) : Nat := 256 * n + b.val
def gEncode (xs : Text) : Nat := xs.foldl gStep 1

theorem gStep_mod (n : Nat) (b : Fin 256) :
    gStep n b % 256 = b.val := by
  unfold gStep
  have hb := b.isLt
  omega

theorem gStep_div (n : Nat) (b : Fin 256) :
    gStep n b / 256 = n := by
  unfold gStep
  have hb := b.isLt
  omega

theorem gStep_injective (n m : Nat) (a b : Fin 256)
    (h : gStep n a = gStep m b) : n = m ∧ a = b := by
  constructor
  · have hh := congrArg (fun x : Nat => x / 256) h
    simpa only [gStep_div] using hh
  · apply Fin.ext
    have hh := congrArg (fun x : Nat => x % 256) h
    simpa only [gStep_mod] using hh

#print axioms gStep_mod
#print axioms gStep_div
#print axioms gStep_injective

end GAO
