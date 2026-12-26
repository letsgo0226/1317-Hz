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

end GAO
