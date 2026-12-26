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


-- Big-endian sentinel encoding, with a structurally recursive inverse.
def gDecodeFuel : Nat → Nat → Text
  | 0, _ => []
  | k+1, n =>
    if n ≤ 1 then [] else
      gDecodeFuel k (n / 256) ++ [⟨n % 256, Nat.mod_lt _ (by decide)⟩]

theorem gEncode_append_byte (xs : Text) (b : Fin 256) :
    gEncode (xs ++ [b]) = gStep (gEncode xs) b := by
  simp [gEncode, List.foldl_append]

theorem gFold_positive (xs : Text) (n : Nat) (h : 1 ≤ n) :
    1 ≤ xs.foldl gStep n := by
  induction xs generalizing n with
  | nil => exact h
  | cons b bs ih =>
    change 1 ≤ bs.foldl gStep (gStep n b)
    apply ih
    unfold gStep
    omega

theorem gEncode_positive (xs : Text) : 1 ≤ gEncode xs :=
  gFold_positive xs 1 (by decide)

theorem gDecodeFuel_step (k n : Nat) (b : Fin 256) (h : 1 ≤ n) :
    gDecodeFuel (k+1) (gStep n b) = gDecodeFuel k n ++ [b] := by
  have hn : ¬ gStep n b ≤ 1 := by
    unfold gStep
    omega
  simp only [gDecodeFuel, ite_eq_right hn, gStep_div, gStep_mod]

theorem gDecodeFuel_reverse (ys : Text) (k : Nat)
    (hk : ys.reverse.length ≤ k) :
    gDecodeFuel k (gEncode ys.reverse) = ys.reverse := by
  induction ys generalizing k with
  | nil =>
    cases k <;> simp [gDecodeFuel, gEncode]
  | cons b bs ih =>
    rw [List.reverse_cons] at hk ⊢
    cases k with
    | zero => simp at hk
    | succ k =>
      have ht : bs.reverse.length ≤ k := by simpa using hk
      rw [gEncode_append_byte, gDecodeFuel_step k _ b (gEncode_positive bs.reverse), ih k ht]

theorem gDecodeFuel_roundtrip (xs : Text) (k : Nat)
    (hk : xs.length ≤ k) : gDecodeFuel k (gEncode xs) = xs := by
  have h : xs.reverse.reverse.length ≤ k := by simpa using hk
  simpa using gDecodeFuel_reverse xs.reverse k h

theorem gFold_length_bound (xs : Text) (n : Nat) (h : 1 ≤ n) :
    xs.length + n ≤ xs.foldl gStep n := by
  induction xs generalizing n with
  | nil => simp
  | cons b bs ih =>
    have hs : n + 1 ≤ gStep n b := by
      unfold gStep
      omega
    have hp : 1 ≤ gStep n b := by omega
    have hi := ih (gStep n b) hp
    simp only [List.length_cons, List.foldl_cons]
    omega

def gDecode (n : Nat) : Text := gDecodeFuel n n

theorem gDecode_roundtrip (xs : Text) : gDecode (gEncode xs) = xs := by
  apply gDecodeFuel_roundtrip
  have h := gFold_length_bound xs 1 (by decide)
  change xs.length + 1 ≤ gEncode xs at h
  omega

#print axioms gEncode_append_byte
#print axioms gFold_positive
#print axioms gEncode_positive
#print axioms gDecodeFuel_step
#print axioms gDecodeFuel_roundtrip
#print axioms gFold_length_bound
#print axioms gDecode_roundtrip


-- Binary coefficients: p^2 for zero, p for one.
-- This is a coefficient model, not an analytic uniqueness theorem.
def dirichletCoeffs (p : Nat) (bits : List Bool) : List Nat :=
  bits.map (mark p)
def recoverCoeffs (p : Nat) (cs : List Nat) : List Bool :=
  cs.map (recover p)

theorem coeff_roundtrip (p : Nat) (hp : 2 ≤ p) (bits : List Bool) :
    recoverCoeffs p (dirichletCoeffs p bits) = bits := by
  induction bits with
  | nil => rfl
  | cons b bs ih =>
    change recover p (mark p b) :: recoverCoeffs p (dirichletCoeffs p bs) = b :: bs
    rw [mark_roundtrip p hp b, ih]

theorem coeff_injective (p : Nat) (hp : 2 ≤ p) (a b : List Bool)
    (h : dirichletCoeffs p a = dirichletCoeffs p b) : a = b := by
  have hh := congrArg (recoverCoeffs p) h
  rw [coeff_roundtrip p hp a, coeff_roundtrip p hp b] at hh
  exact hh

#print axioms coeff_roundtrip
#print axioms coeff_injective

-- Index-dependent markers; primes are a special case of markers >= 2.
def indexedCoeffs (p : Nat → Nat) (i : Nat) : List Bool → List Nat
  | [] => []
  | b :: bs => mark (p i) b :: indexedCoeffs p (i+1) bs
def indexedRecover (p : Nat → Nat) (i : Nat) : List Nat → List Bool
  | [] => []
  | c :: cs => recover (p i) c :: indexedRecover p (i+1) cs

theorem indexed_roundtrip (p : Nat → Nat) (hp : ∀ i, 2 ≤ p i)
    (i : Nat) (bits : List Bool) :
    indexedRecover p i (indexedCoeffs p i bits) = bits := by
  induction bits generalizing i with
  | nil => rfl
  | cons b bs ih =>
    change recover (p i) (mark (p i) b) ::
      indexedRecover p (i+1) (indexedCoeffs p (i+1) bs) = b :: bs
    rw [mark_roundtrip (p i) (hp i) b, ih (i+1)]

theorem indexed_injective (p : Nat → Nat) (hp : ∀ i, 2 ≤ p i)
    (i : Nat) (a b : List Bool)
    (h : indexedCoeffs p i a = indexedCoeffs p i b) : a = b := by
  have hh := congrArg (indexedRecover p i) h
  rw [indexed_roundtrip p hp i a, indexed_roundtrip p hp i b] at hh
  exact hh

#print axioms indexed_roundtrip
#print axioms indexed_injective

-- Integer moments of a finite signed coefficient sequence.
def moment (k : Nat) : List (Int × Int) → Int
  | [] => 0
  | (x,c) :: xs => c * x^k + moment k xs

-- Eliminate a chosen node by multiplying each coefficient by x-a.
def eliminate (a : Int) (xs : List (Int × Int)) : List (Int × Int) :=
  xs.map fun (x,c) => (x,c*(x-a))

theorem moment_eliminate (a : Int) (k : Nat) (xs : List (Int × Int)) :
    moment k (eliminate a xs) = moment (k+1) xs - a * moment k xs := by
  induction xs with
  | nil => simp [moment, eliminate]
  | cons h xs ih =>
    rcases h with ⟨x,c⟩
    simp only [eliminate, List.map_cons, moment] at *
    rw [ih, Int.pow_succ]
    simp only [Int.mul_sub, Int.sub_mul, Int.mul_add]
    -- Normalize the two products using commutativity.
    have h1 : c * x * x^k = c * (x^k * x) := by
      rw [Int.mul_assoc, Int.mul_comm x (x^k)]
    have h2 : c * a * x^k = a * (c * x^k) := by
      rw [Int.mul_comm c a, Int.mul_assoc]
    rw [h1, h2]
    omega

#print axioms moment_eliminate

def eliminateMany (nodes : List Int) (xs : List (Int × Int)) : List (Int × Int) :=
  nodes.foldl (fun ys a => eliminate a ys) xs

theorem eliminate_preserves_zero (a : Int) (xs : List (Int × Int))
    (h : ∀ k, moment k xs = 0) :
    ∀ k, moment k (eliminate a xs) = 0 := by
  intro k
  rw [moment_eliminate, h (k+1), h k]
  simp

theorem eliminateMany_preserves_zero (nodes : List Int) (xs : List (Int × Int))
    (h : ∀ k, moment k xs = 0) :
    ∀ k, moment k (eliminateMany nodes xs) = 0 := by
  induction nodes generalizing xs with
  | nil => exact h
  | cons a as ih =>
    exact ih (eliminate a xs) (eliminate_preserves_zero a xs h)

#print axioms eliminate_preserves_zero
#print axioms eliminateMany_preserves_zero

def nodeFactor (x : Int) : List Int → Int
  | [] => 1
  | a :: as => (x-a) * nodeFactor x as

theorem eliminateMany_map (nodes : List Int) (xs : List (Int × Int)) :
    eliminateMany nodes xs = xs.map (fun (x,c) => (x,c * nodeFactor x nodes)) := by
  induction nodes generalizing xs with
  | nil =>
    simp [eliminateMany, nodeFactor]
  | cons a as ih =>
    change eliminateMany as (eliminate a xs) = _
    rw [ih]
    simp only [eliminate, List.map_map, Function.comp_def, nodeFactor]
    apply List.map_congr_left
    intro z _
    rcases z with ⟨x,c⟩
    simp [Int.mul_assoc]

theorem nodeFactor_zero (x : Int) (nodes : List Int) (h : x ∈ nodes) :
    nodeFactor x nodes = 0 := by
  induction nodes with
  | nil => simp at h
  | cons a as ih =>
    rcases List.mem_cons.mp h with h | h
    · subst a
      simp [nodeFactor]
    · simp [nodeFactor, ih h]

#print axioms eliminateMany_map
#print axioms nodeFactor_zero

theorem nodeFactor_nonzero (x : Int) (nodes : List Int) (h : x ∉ nodes) :
    nodeFactor x nodes ≠ 0 := by
  induction nodes with
  | nil => simp [nodeFactor]
  | cons a as ih =>
    have hxa : x ≠ a := fun e => h (List.mem_cons.mpr (Or.inl e))
    have ht : x ∉ as := fun e => h (List.mem_cons.mpr (Or.inr e))
    have hd : x-a ≠ 0 := by omega
    intro hz
    change (x-a) * nodeFactor x as = 0 at hz
    rcases Int.mul_eq_zero.mp hz with hz | hz
    · exact hd hz
    · exact ih ht hz

theorem isolated_coefficient_zero (x c : Int) (nodes : List Int)
    (h : x ∉ nodes) (hz : c * nodeFactor x nodes = 0) : c = 0 := by
  rcases Int.mul_eq_zero.mp hz with hc | hp
  · exact hc
  · exact False.elim (nodeFactor_nonzero x nodes h hp)

#print axioms nodeFactor_nonzero
#print axioms isolated_coefficient_zero
end GAO
