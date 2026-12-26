import Std

namespace UnifiedTPAM

-- These definitions describe candidate formal models, not philosophical Forms.
def EESC {S P E : Type} (form : P → E) (truth : P → Prop)
    (encounter : S → E → Prop) (knows : S → P → Prop) : Prop :=
  ∀ s p, truth p → encounter s (form p) → knows s p

structure Subject where
  observed : Option Bool
  assertion : Bool
  independentWarrant : Bool
  transferTest : Bool
  deriving DecidableEq, Repr

abbrev encounter (s : Subject) (e : Bool) : Prop := s.observed = some e
abbrev knows (s : Subject) (p : Bool) : Prop :=
  p = true ∧ s.assertion = p ∧ s.independentWarrant = true ∧ s.transferTest = true

def passive : Subject := ⟨some true, false, false, false⟩
def justified : Subject := ⟨some true, true, true, true⟩
def lucky : Subject := ⟨some true, true, false, false⟩

theorem identity_reversible : ∀ p : Bool, id (id p) = p := by intro p; rfl
theorem encounter_not_knowledge : encounter passive true ∧ ¬ knows passive true := by decide
theorem lucky_not_knowledge : encounter lucky true ∧ lucky.assertion = true ∧ ¬ knows lucky true := by decide
theorem positive_model : encounter justified true ∧ knows justified true := by decide

theorem weak_EESC_counterexample :
    ¬ EESC (id : Bool → Bool) (fun p => p = true) encounter knows := by
  intro h
  exact encounter_not_knowledge.2 (h passive true rfl encounter_not_knowledge.1)

-- Explicit, independently specified bridges—not assumptions named 'knows'.
theorem conditional_EESC
    (faithful : ∀ s p, p = true → encounter s p → s.assertion = p)
    (warrant : ∀ s p, p = true → encounter s p → s.independentWarrant = true)
    (transfer : ∀ s p, p = true → encounter s p → s.transferTest = true) :
    EESC (id : Bool → Bool) (fun p => p = true) encounter knows := by
  intro s p hp he
  exact ⟨hp, faithful s p hp he, warrant s p hp he, transfer s p hp he⟩

-- An observation cannot determine two distinct target values.
theorem collision_obstruction {P O T : Type}
    (observe : P → O) (target : P → T) (p q : P)
    (same : observe p = observe q) (different : target p ≠ target q) :
    ¬ ∃ recover : O → T, ∀ x, recover (observe x) = target x := by
  intro ⟨r, hr⟩
  apply different
  calc
    target p = r (observe p) := (hr p).symm
    _ = r (observe q) := congrArg r same
    _ = target q := hr q

-- Same content can be presented in different external worlds.
theorem text_not_truth :
    ¬ ∃ adjudicate : Unit → Bool, ∀ w : Bool, adjudicate () = w := by
  intro ⟨f,h⟩
  have bad : false = true := (h false).symm.trans (h true)
  cases bad

-- PAEC on an explicitly chosen observation level.
def PAEC {S P C O : Type} (original : P → C) (later : S → P → O) : Prop :=
  ∃ factor : C → O, ∀ s p, factor (original p) = later s p

theorem PAEC_necessary {S P C O : Type} (original : P → C) (later : S → P → O)
    (h : PAEC original later) (s t : S) (p q : P) (he : original p = original q) :
    later s p = later t q := by
  obtain ⟨f,hf⟩ := h
  calc
    later s p = f (original p) := (hf s p).symm
    _ = f (original q) := congrArg f he
    _ = later t q := hf t q

-- When original representation is lossless, projection is equivalent to state independence.
theorem PAEC_characterization {S P C O : Type}
    (original : P → C) (decode : C → P) (hD : ∀ p, decode (original p) = p)
    (later : S → P → O) (s0 : S) :
    PAEC original later ↔ ∀ s t p, later s p = later t p := by
  constructor
  · intro h s t p
    exact PAEC_necessary original later h s t p p rfl
  · intro h
    refine ⟨fun c => later s0 (decode c), ?_⟩
    intro s p
    change later s0 (decode (original p)) = later s p
    rw [hD p]
    exact h s0 s p

-- Case A is consistent on information level.
theorem A_digital_equivalence :
    PAEC (id : Bool → Bool) (fun (_ : Bool) p => p) := by
  exact ⟨id, fun _ _ => rfl⟩

-- Case B: original representation is intact; under model, observer-state matters.
def attentive (s p : Bool) : Bool := s && p
theorem B_state_dependence :
    ¬ PAEC (id : Bool → Bool) attentive := by
  intro h
  have e := PAEC_necessary (id : Bool → Bool) attentive h false true true true rfl
  cases e

-- Case C: an information collision loses target-level distinguishability.
theorem C_lossy_projection :
    ¬ PAEC (fun (_ : Bool) => ()) (fun (_ : Unit) p => p) := by
  intro h
  have e := PAEC_necessary (fun (_ : Bool) => ()) (fun (_ : Unit) p => p) h () () false true rfl
  cases e

-- Equal externally visible output need not determine underlying state.
def project (x : Bool × Bool) : Bool := x.1
theorem identical_output_distinct_state :
    project (true,false) = project (true,true) ∧ (true,false) ≠ (true,true) := by decide

-- A particular binary encoding is not uniquely necessary for information sufficiency.
theorem alternate_encoding_reversible : ∀ p : Bool, not (not p) = p := by
  intro p; cases p <;> rfl

-- Export all synthetic cases. Output order explicitly fixed.
def bools : List Bool := [false,true]
def observations : List (Option Bool) := [none,some false,some true]
def table : List (List Bool) :=
  observations.flatMap fun o =>
  bools.flatMap fun a =>
  bools.flatMap fun w =>
  bools.flatMap fun t =>
  bools.map fun p =>
    let s := Subject.mk o a w t
    [o.isSome, o.getD false, a, w, t, p, decide (encounter s p), decide (knows s p)]

end UnifiedTPAM

#print axioms UnifiedTPAM.identity_reversible
#print axioms UnifiedTPAM.encounter_not_knowledge
#print axioms UnifiedTPAM.lucky_not_knowledge
#print axioms UnifiedTPAM.positive_model
#print axioms UnifiedTPAM.weak_EESC_counterexample
#print axioms UnifiedTPAM.conditional_EESC
#print axioms UnifiedTPAM.collision_obstruction
#print axioms UnifiedTPAM.text_not_truth
#print axioms UnifiedTPAM.PAEC_necessary
#print axioms UnifiedTPAM.PAEC_characterization
#print axioms UnifiedTPAM.A_digital_equivalence
#print axioms UnifiedTPAM.B_state_dependence
#print axioms UnifiedTPAM.C_lossy_projection
#print axioms UnifiedTPAM.identical_output_distinct_state
#print axioms UnifiedTPAM.alternate_encoding_reversible
#eval UnifiedTPAM.table
