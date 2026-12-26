import Std

namespace TPAM

structure Subject where
  belief : Bool
  evidence : Bool
  deriving DecidableEq, Repr

structure Noesis where
  attention : Bool
  distortion : Bool
  forget : Bool
  deriving DecidableEq, Repr

structure Noema where
  interpreted : Bool
  grounded : Bool
  deriving DecidableEq, Repr

def noema (book : Bool) (act : Noesis) : Noema :=
  let interpreted := ((book && act.attention) != act.distortion) && act.attention
  ⟨interpreted, book && interpreted⟩

def phi (book : Bool) (s : Subject) (act : Noesis) : Subject × Noema :=
  let m := noema book act
  let belief := (s.belief || m.interpreted) && !act.forget
  (⟨belief, (s.evidence || m.grounded) && belief⟩, m)

theorem evidence_implies_belief (b : Bool) (s : Subject) (a : Noesis) :
    (phi b s a).1.evidence = true → (phi b s a).1.belief = true := by
  rcases s with ⟨sb,se⟩
  rcases a with ⟨att,di,fo⟩
  cases b <;> cases sb <;> cases se <;> cases att <;> cases di <;> cases fo <;> decide

theorem interpreted_implies_attention (b : Bool) (a : Noesis) :
    (noema b a).interpreted = true → a.attention = true := by
  rcases a with ⟨att,di,fo⟩
  cases b <;> cases att <;> cases di <;> cases fo <;> decide

theorem grounded_implies_book (b : Bool) (a : Noesis) :
    (noema b a).grounded = true → b = true := by
  rcases a with ⟨att,di,fo⟩
  cases b <;> cases att <;> cases di <;> cases fo <;> decide

theorem forgetting_clears (b : Bool) (s : Subject) (a : Noesis) :
    a.forget = true → (phi b s a).1 = ⟨false,false⟩ := by
  rcases s with ⟨sb,se⟩
  rcases a with ⟨att,di,fo⟩
  cases b <;> cases sb <;> cases se <;> cases att <;> cases di <;> cases fo <;> decide

theorem unattended_collision :
    phi false ⟨false,false⟩ ⟨false,false,false⟩ =
    phi true ⟨false,false⟩ ⟨false,false,false⟩ := by decide

theorem attended_distinction :
    phi false ⟨false,false⟩ ⟨true,false,false⟩ ≠
    phi true ⟨false,false⟩ ⟨true,false,false⟩ := by decide

theorem distortion_counterexample :
    phi true ⟨false,false⟩ ⟨true,false,false⟩ ≠
    phi true ⟨false,false⟩ ⟨true,true,false⟩ := by decide

theorem forgetting_counterexample :
    (phi true ⟨true,true⟩ ⟨true,false,true⟩).1 ≠ ⟨true,true⟩ := by decide

-- General conditional factorization if an exact left inverse exists.
theorem decoded_factorization {B C S O : Type} (E : B → C) (D : C → B)
    (h : ∀ b, D (E b) = b) (F : B → S → O) (b : B) (s : S) :
    F (D (E b)) s = F b s := by rw [h]

-- No deterministic decoder from a collided observation can recover two distinct targets.
theorem collision_obstruction {B C O : Type} (E : B → C) (T : B → O)
    (x y : B) (h : E x = E y) (hne : T x ≠ T y) :
    ¬ ∃ D : C → O, ∀ b, D (E b) = T b := by
  intro ⟨D, hd⟩
  apply hne
  calc
    T x = D (E x) := (hd x).symm
    _ = D (E y) := congrArg D h
    _ = T y := hd y

theorem observation_equivalence_not_identity :
    (true,false).1 = (true,true).1 ∧ (true,false) ≠ (true,true) := by decide

theorem update_not_necessarily_convergent :
    (not false = true) ∧ (not true = false) ∧ (not false ≠ false) := by decide

-- Output a canonical Boolean truth table for comparison with Python.
def booleans : List Bool := [false, true]
def table : List (List Bool) :=
  booleans.flatMap fun book =>
  booleans.flatMap fun belief =>
  booleans.flatMap fun evidence =>
  booleans.flatMap fun attention =>
  booleans.flatMap fun distortion =>
  booleans.map fun forget =>
    let (s,m) := phi book ⟨belief,evidence⟩ ⟨attention,distortion,forget⟩
    [book,belief,evidence,attention,distortion,forget,s.belief,s.evidence,m.interpreted,m.grounded]

end TPAM

#print axioms TPAM.evidence_implies_belief
#print axioms TPAM.interpreted_implies_attention
#print axioms TPAM.grounded_implies_book
#print axioms TPAM.forgetting_clears
#print axioms TPAM.unattended_collision
#print axioms TPAM.attended_distinction
#print axioms TPAM.distortion_counterexample
#print axioms TPAM.forgetting_counterexample
#print axioms TPAM.decoded_factorization
#print axioms TPAM.collision_obstruction
#print axioms TPAM.observation_equivalence_not_identity
#print axioms TPAM.update_not_necessarily_convergent
#eval TPAM.table
