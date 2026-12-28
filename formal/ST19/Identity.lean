import Std

namespace ST19Identity

def iterate {α : Type} (q : α → α) : Nat → α → α
  | 0, x => x
  | n+1, x => q (iterate q n x)

theorem quine_fixed_point {α : Type} (q : α → α) (g : α)
    (fixed : q g = g) : iterate q 1 g = g := fixed

theorem quine_iteration_invariance {α : Type} (q : α → α) (g : α)
    (fixed : q g = g) (n : Nat) : iterate q n g = g := by
  induction n with
  | zero => rfl
  | succ n ih => simp [iterate, ih, fixed]

theorem mirror_transitivity {α : Type} (q : α → α) (g : α)
    (fixed : q g = g) (i j : Nat) : iterate q i g = iterate q j g := by
  rw [quine_iteration_invariance q g fixed i,
      quine_iteration_invariance q g fixed j]

structure Codec (α β : Type) where
  encode : α → β
  decode : β → α
  roundtrip : ∀ x, decode (encode x) = x

theorem reversible_self_encoding {α β : Type} (c : Codec α β) (x y : α) :
    c.decode (c.encode x) = x ∧ (c.encode x = c.encode y → x = y) := by
  refine ⟨c.roundtrip x, ?_⟩
  intro e
  exact (c.roundtrip x).symm.trans ((congrArg c.decode e).trans (c.roundtrip y))

-- Sharing one true property is compatible with difference of subjects.
theorem shared_properties_not_identity :
    ∃ a b : Nat × Nat, a.1 = b.1 ∧ a ≠ b :=
  ⟨(1,0), (1,1), rfl, by decide⟩

theorem equal_length_not_identity :
    ∃ a b : List Nat, a.length = b.length ∧ a ≠ b :=
  ⟨[1], [2], rfl, by decide⟩

def ObsEq {M I O : Type} (obs : M → I → O) (a b : M) : Prop :=
  ∀ i, obs a i = obs b i

-- Pointwise observational equivalence is reflexive, symmetric, transitive;
-- it is not definitionally identical to machine identity.
theorem observational_equivalence {M I O : Type} (obs : M → I → O) :
    (∀ a, ObsEq obs a a) ∧
    (∀ a b, ObsEq obs a b → ObsEq obs b a) ∧
    (∀ a b c, ObsEq obs a b → ObsEq obs b c → ObsEq obs a c) := by
  exact ⟨fun _ _ => rfl, fun _ _ h i => (h i).symm,
    fun _ _ _ h1 h2 i => (h1 i).trans (h2 i)⟩

-- A separating input exists exactly when full observational equivalence fails.
theorem distinguishing_input_exists {M I O : Type} (obs : M → I → O) (a b : M) :
    ¬ ObsEq obs a b ↔ ∃ i, obs a i ≠ obs b i := by
  classical
  constructor
  · intro h
    exact Classical.byContradiction (fun hnone =>
      h (fun i => Classical.byContradiction (fun hi => hnone ⟨i,hi⟩)))
  · intro he h
    obtain ⟨i, hi⟩ := he
    exact hi (h i)

-- World false is designated actual; world true is a represented dream world.
def Actual : Bool := false
def Dream : Bool := true

theorem dream_actual_nonimplication :
    ∃ p : Bool → Prop, p Dream ∧ ¬ p Actual := by
  exact ⟨fun w => w = true, rfl, by decide⟩

def Diamond {W : Type} (R : W → W → Prop) (p : W → Prop) (w : W) : Prop :=
  ∃ v, R w v ∧ p v

def Box {W : Type} (R : W → W → Prop) (p : W → Prop) (w : W) : Prop :=
  ∀ v, R w v → p v

theorem modal_possibility_not_actuality :
    (∃ (R : Bool → Bool → Prop) (p : Bool → Prop),
      Diamond R p Actual ∧ ¬ p Actual) ∧
    (∀ {W : Type} (R : W → W → Prop) (p : W → Prop) (w : W),
      R w w → Box R p w → p w) := by
  refine ⟨⟨fun _ _ => True, fun w => w = true, ?_⟩, ?_⟩
  · exact ⟨⟨true, True.intro, rfl⟩, by decide⟩
  · intro W R p w reflexive h
    exact h w reflexive

-- Equality follows only with a separating observation (injectivity).
theorem conditional_identity {M I O : Type} (obs : M → I → O) (a b : M)
    (separates : ∀ x y : M, ObsEq obs x y → x = y) (h : ObsEq obs a b) :
    a = b := separates a b h

-- Pure synchronous recursion, not a physical backward-time causal mechanism.
theorem causal_fixed_point {S : Type} (step : S → S) (s : S)
    (h : step s = s) : ∀ n, iterate step n s = s :=
  quine_iteration_invariance step s h

def halve (n : Nat) : Nat := n / 2

theorem nonconstant_unique_fixed_point :
    (∃ a b : Nat, halve a ≠ halve b) ∧
    halve 0 = 0 ∧ (∀ n : Nat, halve n = n → n = 0) := by
  refine ⟨⟨0, 2, by decide⟩, rfl, ?_⟩
  intro n hn
  unfold halve at hn
  omega

-- Hartley bit count for uniformly distinguishable independent binary degrees
-- of freedom: n old bits plus m NEW independent bits. Not Shannon estimates.
def independentBitCount (oldBits newBits : Nat) : Nat := oldBits + newBits

theorem entropy_growth_conditions (oldBits newBits : Nat) :
    (oldBits < independentBitCount oldBits newBits ↔ 0 < newBits) ∧
    (2^oldBits < 2^(independentBitCount oldBits newBits) ↔ 0 < newBits) := by
  have h : oldBits < independentBitCount oldBits newBits ↔ 0 < newBits := by
    unfold independentBitCount
    omega
  exact ⟨h, (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).trans h⟩

-- Finite cardinality: any distinct list of codes in the n-bit range has
-- at most 2^n entries; no ordering hypothesis. A complete source decoder
-- can distinguish only mutually distinguishable codes (Nodup). This is a
-- finite zero-error result, narrower than a general Shannon/channel theorem.
theorem information_acquisition_bound (n : Nat) (codes : List Nat)
    (distinct : codes.Nodup) (bounded : ∀ x ∈ codes, x < 2^n) :
    codes.length ≤ 2^n := by
  have sub : codes ⊆ List.range (2^n) := fun x hx => List.mem_range.mpr (bounded x hx)
  simpa using distinct.length_le_of_subset sub

-- A deterministic repeated signal has identical observations after every
-- repetition when initial observations coincide, even if hidden states differ.
def repeatSignal {O : Type} (o : O) (n : Nat) : List O :=
  List.replicate n o

theorem repeated_signal_no_separation {S O : Type} (observe : S → O)
    (a b : S) (same : observe a = observe b) (n : Nat) :
    repeatSignal (observe a) n = repeatSignal (observe b) n := by
  rw [same]

-- A bridge is an additional relation on logical and physical states:
-- provenance and commutation, not inferred from a computational fixed point.
structure Bridge (L P : Type) (lstep : L → L) (pstep : P → P) where
  relate : L → P → Prop
  preserves : ∀ l p, relate l p → relate (lstep l) (pstep p)

theorem embodiment_requires_bridge {L P : Type} (lstep : L → L) (pstep : P → P)
    (b : Bridge L P lstep pstep) (l : L) (p : P) (h : b.relate l p) :
    ∀ n, b.relate (iterate lstep n l) (iterate pstep n p) := by
  intro n
  induction n with
  | zero => exact h
  | succ n ih => exact b.preserves _ _ ih

-- Concrete disconnected physical dynamics: logical 0 is fixed, physical
-- successor never fixes any natural state, so a logical fixed point alone
-- cannot imply the existence of a physical fixed point.
example : (iterate id 1 (0 : Nat) = 0) ∧ ¬ ∃ p : Nat, p+1=p := by
  refine ⟨rfl, ?_⟩
  rintro ⟨p,h⟩
  omega

example : ObsEq (fun (_ : Nat) (_ : Unit) => 1317) 0 1 ∧ (0 : Nat) ≠ 1 := by
  exact ⟨fun _ => rfl, by decide⟩

#print axioms quine_fixed_point
#print axioms quine_iteration_invariance
#print axioms mirror_transitivity
#print axioms reversible_self_encoding
#print axioms shared_properties_not_identity
#print axioms equal_length_not_identity
#print axioms observational_equivalence
#print axioms distinguishing_input_exists
#print axioms dream_actual_nonimplication
#print axioms modal_possibility_not_actuality
#print axioms conditional_identity
#print axioms causal_fixed_point
#print axioms nonconstant_unique_fixed_point
#print axioms entropy_growth_conditions
#print axioms information_acquisition_bound
#print axioms repeated_signal_no_separation
#print axioms embodiment_requires_bridge

end ST19Identity
