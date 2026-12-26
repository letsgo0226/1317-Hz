import Std

namespace ERM

inductive Actor where
  | reader
  | assistant
  deriving DecidableEq, Repr

structure ReadingState where
  position : Nat
  readerReported : Bool
  deriving DecidableEq, Repr

def updatePosition (s : ReadingState) (a : Actor) (n : Nat) : ReadingState :=
  match a with
  | .reader => ⟨n, true⟩
  | .assistant => s

theorem assistant_no_position_change (s : ReadingState) (n : Nat) :
    updatePosition s .assistant n = s := rfl

theorem reader_report_is_recorded (s : ReadingState) (n : Nat) :
    (updatePosition s .reader n).position = n ∧
    (updatePosition s .reader n).readerReported = true := by
  exact ⟨rfl, rfl⟩

-- Only a workflow permission model, not a theory or assessment of human knowledge.
def gate (source report explanation criticism : Bool) : Nat :=
  if source then
    if report then
      if explanation then if criticism then 4 else 3
      else 2
    else 1
  else 0

theorem no_source_halts (r e c : Bool) : gate false r e c = 0 := rfl
theorem no_reader_report_blocks (e c : Bool) : gate true false e c = 1 := rfl
theorem no_explanation_blocks (c : Bool) : gate true true false c = 2 := rfl
theorem no_criticism_blocks : gate true true true false = 3 := rfl
theorem readiness_iff_flags (s r e c : Bool) :
    gate s r e c = 4 ↔ s = true ∧ r = true ∧ e = true ∧ c = true := by
  cases s <;> cases r <;> cases e <;> cases c <;> decide

-- Illustrative distinction: same workflow flags can coexist with opposite modeled
-- knowledge flags. This model refutes inference of knowledge from flags alone,
-- and says nothing about any actual learner.
structure LearnerObservation where
  source : Bool
  reported : Bool
  explanation : Bool
  criticism : Bool
  independentlyKnown : Bool
  deriving DecidableEq, Repr

def workflow (o : LearnerObservation) := gate o.source o.reported o.explanation o.criticism

theorem ready_does_not_entail_knowledge :
    ∃ o : LearnerObservation, workflow o = 4 ∧ o.independentlyKnown = false := by
  exact ⟨⟨true,true,true,true,false⟩, rfl, rfl⟩

theorem same_gate_different_knowledge :
    ∃ a b : LearnerObservation, workflow a = workflow b ∧
      a.independentlyKnown ≠ b.independentlyKnown := by
  exact ⟨⟨true,true,true,true,true⟩, ⟨true,true,true,true,false⟩, rfl, by decide⟩

def bools := [false, true]
#eval bools.flatMap (fun s =>
  bools.flatMap (fun r =>
  bools.flatMap (fun e =>
  bools.map (fun c => ([s,r,e,c], gate s r e c)))))

#print axioms assistant_no_position_change
#print axioms reader_report_is_recorded
#print axioms no_source_halts
#print axioms no_reader_report_blocks
#print axioms no_explanation_blocks
#print axioms no_criticism_blocks
#print axioms readiness_iff_flags
#print axioms ready_does_not_entail_knowledge
#print axioms same_gate_different_knowledge

end ERM
