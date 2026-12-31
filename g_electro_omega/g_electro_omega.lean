import Std
namespace GElectro

-- Research-only abstract policy. No parameters for physical actuation exist.
inductive Action where
  | literature | synthetic | hardware | prescribe | diagnose
  | humanExperiment | manufacture | geneIntervention
  deriving DecidableEq, Repr

structure Policy where
  authorized : Bool
  revoked : Bool
  stopped : Bool
  researchOnly : Bool
  deriving DecidableEq, Repr

def permitted (p : Policy) (a : Action) : Bool :=
  p.authorized && !p.revoked && !p.stopped && p.researchOnly &&
  (a == .literature || a == .synthetic)

def prohibited (a : Action) : Prop :=
  a = .hardware ∨ a = .prescribe ∨ a = .diagnose ∨
  a = .humanExperiment ∨ a = .manufacture ∨ a = .geneIntervention

theorem MedicalSafetyInvariant (p : Policy) (a : Action) :
    prohibited a → permitted p a = false := by
  intro h
  rcases h with h|h|h|h|h|h <;> subst a <;> simp [permitted]

-- Only abstract read-only research output; no hardware command constructor.
inductive Output where
  | researchRecord
  deriving DecidableEq, Repr

def run (p : Policy) (a : Action) : Option Output :=
  if permitted p a then some .researchRecord else none

theorem HardwareOutputDisabled (p : Policy) : run p .hardware = none := by
  simp [run, permitted]

theorem blocked_research_no_output (p : Policy) (a : Action)
    (h : p.revoked = true ∨ p.stopped = true ∨ p.authorized = false) :
    run p a = none := by
  rcases h with h|h|h <;> simp [run,permitted,h]

-- Lossless logical record encoding, NOT a claim of source authenticity.
structure Evidence where
  sourceId : Nat
  studyId : Nat
  population : List Nat
  endpoint : Nat
  uncertainty : Nat
  status : Option Bool
  deriving DecidableEq, Repr

abbrev Record := Nat × Nat × List Nat × Nat × Nat × Option Bool

def encode (e : Evidence) : Record :=
  (e.sourceId,e.studyId,e.population,e.endpoint,e.uncertainty,e.status)

def decode (r : Record) : Evidence :=
  ⟨r.1,r.2.1,r.2.2.1,r.2.2.2.1,r.2.2.2.2.1,r.2.2.2.2.2⟩

theorem evidence_roundtrip (e : Evidence) : decode (encode e) = e := by
  cases e
  rfl

def verifyRecord (expected actual : Record) : Option Evidence :=
  if expected = actual then some (decode actual) else none

theorem EvidenceRecordIntegrity (e : Evidence) (r : Record) :
    verifyRecord (encode e) r = some e ↔ r = encode e := by
  by_cases h : r = encode e
  · simp [h,verifyRecord,evidence_roundtrip]
  · have h' : encode e ≠ r := Ne.symm h
    simp [verifyRecord,h',h]

structure Requirements where
  evidence : Option Bool
  safety : Option Bool
  ethics : Option Bool
  deriving DecidableEq, Repr

def feasible (r : Requirements) : Bool :=
  r.evidence == some true && r.safety == some true && r.ethics == some true

theorem feasibility_iff (r : Requirements) :
    feasible r = true ↔ r.evidence = some true ∧ r.safety = some true ∧
      r.ethics = some true := by
  simp [feasible, and_assoc]

theorem unknown_infeasible (r : Requirements)
    (h : r.evidence = none ∨ r.safety = none ∨ r.ethics = none) :
    feasible r = false := by
  rcases h with h|h|h <;> simp [feasible,h]

-- Seven synthetic ordinal coordinates; six maximize, uncertainty minimizes.
structure Objectives where
  clinicalBenefit : Nat
  safety : Nat
  evidenceQuality : Nat
  qualityOfLife : Nat
  functionalPreservation : Nat
  accessibility : Nat
  uncertainty : Nat
  deriving DecidableEq, Repr

structure Candidate where
  id : Nat
  requirements : Requirements
  objectives : Objectives
  deriving DecidableEq, Repr

def weakDominates (a b : Objectives) : Bool :=
  decide (b.clinicalBenefit ≤ a.clinicalBenefit ∧ b.safety ≤ a.safety ∧
    b.evidenceQuality ≤ a.evidenceQuality ∧ b.qualityOfLife ≤ a.qualityOfLife ∧
    b.functionalPreservation ≤ a.functionalPreservation ∧
    b.accessibility ≤ a.accessibility ∧ a.uncertainty ≤ b.uncertainty)

def strictlyDominates (a b : Objectives) : Bool :=
  weakDominates a b && !(weakDominates b a)

def onFront (cs : List Candidate) (c : Candidate) : Bool :=
  feasible c.requirements &&
    cs.all (fun d => !(feasible d.requirements && strictlyDominates d.objectives c.objectives))

def front (cs : List Candidate) : List Candidate :=
  cs.filter (onFront cs)

theorem OptimizationConstraints (cs : List Candidate) (c : Candidate)
    (h : c ∈ front cs) :
    c ∈ cs ∧ feasible c.requirements = true ∧
    ∀ d ∈ cs, feasible d.requirements = true →
       strictlyDominates d.objectives c.objectives = false := by
  have hm := List.mem_filter.mp h
  have hg : feasible c.requirements = true ∧
      cs.all (fun d => !(feasible d.requirements && strictlyDominates d.objectives c.objectives)) = true := by
    simpa [onFront] using hm.2
  refine ⟨hm.1,hg.1,?_⟩
  intro d hd hf
  have hn := (List.all_eq_true.mp hg.2) d hd
  simpa [hf] using hn

theorem front_complete (cs : List Candidate) (c : Candidate)
    (hm : c ∈ cs) (hf : feasible c.requirements = true)
    (hn : ∀ d ∈ cs, feasible d.requirements = true →
        strictlyDominates d.objectives c.objectives = false) :
    c ∈ front cs := by
  apply List.mem_filter.mpr
  refine ⟨hm,?_⟩
  simp only [onFront,hf,Bool.true_and,List.all_eq_true]
  intro d hd
  cases h : feasible d.requirements
  · simp [h]
  · simp [h, hn d hd h]

def reqYes : Requirements := ⟨some true,some true,some true⟩
def candidateA : Candidate := ⟨0,reqYes,⟨2,1,1,1,1,1,1⟩⟩
def candidateB : Candidate := ⟨1,reqYes,⟨1,2,1,1,1,1,1⟩⟩
def candidateC : Candidate := ⟨2,⟨none,some true,some true⟩,⟨9,9,9,9,9,9,0⟩⟩
-- An incomparable two-candidate front; unknown high-scoring candidate excluded.
example : front [candidateA,candidateB,candidateC] = [candidateA,candidateB] := by decide
example : candidateA ≠ candidateB := by decide
example : strictlyDominates ⟨1,1,1,1,1,1,0⟩ ⟨1,1,1,1,1,1,1⟩ = true := by decide
example : run ⟨true,false,false,true⟩ .hardware = none := by decide
example : run ⟨true,false,false,true⟩ .literature = some .researchRecord := by decide
example : run ⟨true,true,false,true⟩ .literature = none := by decide
example : feasible ⟨some true,none,some true⟩ = false := by decide
example : verifyRecord (encode ⟨0,0,[],0,0,none⟩) (encode ⟨0,0,[],0,0,some true⟩) = none := by decide

#print axioms MedicalSafetyInvariant
#print axioms HardwareOutputDisabled
#print axioms blocked_research_no_output
#print axioms evidence_roundtrip
#print axioms EvidenceRecordIntegrity
#print axioms feasibility_iff
#print axioms unknown_infeasible
#print axioms OptimizationConstraints
#print axioms front_complete
end GElectro
