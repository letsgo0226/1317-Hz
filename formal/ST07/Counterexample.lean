import Mathlib

namespace GOntologyST07

-- Deterministic configuration semantics. Halting states are absorbing.
structure Machine (I S : Type) where
  init : I → S
  step : S → S
  out : S → Option Bool
  haltStable : ∀ s b, out s = some b → step s = s

def iterate {S : Type} (f : S → S) : Nat → S → S
  | 0, s => s
  | n+1, s => f (iterate f n s)

def behavior {I S : Type} (m : Machine I S) (i : I) (y : Bool) : Prop :=
  ∃ n : Nat, m.out (iterate m.step n (m.init i)) = some y

-- The reserved probe is inl (); the simulation input is inr x.
def tagged {I S : Type} (m : Machine I S) (b : Bool) :
    Machine (Sum Unit I) (Sum Bool S) where
  init := fun i => match i with
    | .inl _ => .inl b
    | .inr x => .inr (m.init x)
  step := fun s => match s with
    | .inl q => .inl q
    | .inr q => .inr (m.step q)
  out := fun s => match s with
    | .inl q => some q
    | .inr q => m.out q
  haltStable := by
    intro s y h
    cases s with
    | inl q => rfl
    | inr q =>
      change m.out q = some y at h
      change Sum.inr (α := Bool) (m.step q) = Sum.inr q
      exact congrArg Sum.inr (m.haltStable q y h)

theorem iterate_delegate {I S : Type} (m : Machine I S) (b : Bool)
    (n : Nat) (s : S) :
    iterate (tagged m b).step n (.inr s) = .inr (iterate m.step n s) := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg (tagged m b).step ih

theorem iterate_probe {I S : Type} (m : Machine I S) (b : Bool) (n : Nat) :
    iterate (tagged m b).step n (.inl b) = .inl b := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg (tagged m b).step ih

theorem delegated_observation {I S : Type} (m : Machine I S) (b : Bool)
    (n : Nat) (x : I) :
    (tagged m b).out (iterate (tagged m b).step n ((tagged m b).init (.inr x))) =
      m.out (iterate m.step n (m.init x)) := by
  change (tagged m b).out (iterate (tagged m b).step n (.inr (m.init x))) = _
  rw [iterate_delegate]
  rfl

theorem probe_observation {I S : Type} (m : Machine I S) (b : Bool) (n : Nat) :
    (tagged m b).out (iterate (tagged m b).step n ((tagged m b).init (.inl ()))) =
      some b := by
  change (tagged m b).out (iterate (tagged m b).step n (.inl b)) = _
  rw [iterate_probe]
  rfl

theorem delegated_behavior {I S : Type} (m : Machine I S) (b : Bool)
    (x : I) (y : Bool) :
    behavior (tagged m b) (.inr x) y ↔ behavior m x y := by
  simp only [behavior, delegated_observation]

theorem probe_behavior {I S : Type} (m : Machine I S) (b y : Bool) :
    behavior (tagged m b) (.inl ()) y ↔ b = y := by
  constructor
  · rintro ⟨n, h⟩
    change (tagged m b).out
      (iterate (tagged m b).step n ((tagged m b).init (.inl ()))) = some y at h
    rw [probe_observation] at h
    exact Option.some.inj h
  · intro h
    refine ⟨0, ?_⟩
    exact (probe_observation m b 0).trans (congrArg some h)

-- Exact behavioral simulation relative to a specified program semantics and encoding.
-- This is a conditional definition; no simulator's existence or realizability is postulated.
def UniversalFor {P X I : Type} (encode : P → X → I)
    (target : P → X → Bool → Prop) (B : I → Bool → Prop) : Prop :=
  ∀ p x y, B (encode p x) y ↔ target p x y

theorem tagged_universal {P X I S : Type} (m : Machine I S)
    (enc : P → X → I) (target : P → X → Bool → Prop)
    (h : UniversalFor enc target (behavior m)) (b : Bool) :
    UniversalFor (fun p x => Sum.inr (α := Unit) (enc p x))
      target (behavior (tagged m b)) := by
  intro p x y
  exact (delegated_behavior m b (enc p x) y).trans (h p x y)

theorem tagged_different {I S : Type} (m : Machine I S) :
    behavior (tagged m false) ≠ behavior (tagged m true) := by
  intro h
  have h0 : behavior (tagged m false) (.inl ()) false :=
    (probe_behavior m false false).2 rfl
  rw [h] at h0
  have hb : true = false := (probe_behavior m true false).1 h0
  cases hb

theorem universal_not_unique {P X I S : Type} (m : Machine I S)
    (enc : P → X → I) (target : P → X → Bool → Prop)
    (h : UniversalFor enc target (behavior m)) :
    ∃ a b : Sum Unit I → Bool → Prop,
      UniversalFor (fun p x => Sum.inr (α := Unit) (enc p x)) target a ∧
      UniversalFor (fun p x => Sum.inr (α := Unit) (enc p x)) target b ∧ a ≠ b :=
  ⟨behavior (tagged m false), behavior (tagged m true),
    tagged_universal m enc target h false, tagged_universal m enc target h true,
    tagged_different m⟩

theorem no_recovery_from_universality {P X I S : Type} (m : Machine I S)
    (enc : P → X → I) (target : P → X → Bool → Prop)
    (h : UniversalFor enc target (behavior m)) :
    ¬ ∃ d : Unit → (Sum Unit I → Bool → Prop),
      ∀ B, UniversalFor (fun p x => Sum.inr (α := Unit) (enc p x)) target B →
        d () = B := by
  intro ⟨d, hd⟩
  have h0 := hd _ (tagged_universal m enc target h false)
  have h1 := hd _ (tagged_universal m enc target h true)
  exact tagged_different m (h0.symm.trans h1)

-- Uniform prior on the two distinct tagged behaviors, not on all machines.
-- Both identities yield the observed evidence true.
noncomputable def prior (_ : Bool) : ℝ := 1 / 2
def observation (_ : Bool) : Bool := true
noncomputable def evidenceMass (o : Bool) : ℝ :=
  (if observation false = o then prior false else 0) +
  (if observation true = o then prior true else 0)
noncomputable def posterior (o b : Bool) : ℝ :=
  (if observation b = o then prior b else 0) / evidenceMass o

theorem evidence_true : evidenceMass true = 1 := by
  norm_num [evidenceMass, observation, prior]

theorem evidence_false : evidenceMass false = 0 := by
  norm_num [evidenceMass, observation, prior]

theorem posterior_true (b : Bool) : posterior true b = prior b := by
  simp [posterior, observation, evidence_true]

noncomputable def entropyTerm (p : ℝ) : ℝ :=
  -(p * (Real.log p / Real.log 2))

theorem binary_entropy_half :
    entropyTerm (1/2) + entropyTerm (1/2) = 1 := by
  have hlog : Real.log (1/2 : ℝ) = -Real.log 2 := by
    rw [Real.log_div (by norm_num : (1:ℝ) ≠ 0) (by norm_num : (2:ℝ) ≠ 0),
      Real.log_one, zero_sub]
  have hn : Real.log (2 : ℝ) ≠ 0 := ne_of_gt (Real.log_pos (by norm_num))
  have hd : Real.log (1/2 : ℝ) / Real.log 2 = -1 := by
    rw [hlog, neg_div, div_self hn]
  norm_num [entropyTerm, hd]

theorem observation_entropy_zero :
    entropyTerm (evidenceMass true) + entropyTerm (evidenceMass false) = 0 := by
  simp [evidence_true, evidence_false, entropyTerm]

theorem identity_entropy_one :
    entropyTerm (prior false) + entropyTerm (prior true) = 1 := by
  exact binary_entropy_half

theorem posterior_entropy_one :
    entropyTerm (posterior true false) + entropyTerm (posterior true true) = 1 := by
  rw [posterior_true, posterior_true]
  exact identity_entropy_one

#print axioms iterate_delegate
#print axioms iterate_probe
#print axioms delegated_observation
#print axioms probe_observation
#print axioms delegated_behavior
#print axioms probe_behavior
#print axioms tagged_universal
#print axioms tagged_different
#print axioms universal_not_unique
#print axioms no_recovery_from_universality
#print axioms evidence_true
#print axioms evidence_false
#print axioms posterior_true
#print axioms binary_entropy_half
#print axioms observation_entropy_zero
#print axioms identity_entropy_one
#print axioms posterior_entropy_one

end GOntologyST07
