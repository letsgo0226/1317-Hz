import Std
namespace KnowledgeLifeSafety

/-- Distinct status fields; no implication from a biomarker to clinical survival. -/
structure Evidence where
  authorized : Bool
  safetyReviewed : Bool
  comparableHumanOutcome : Bool
  survivalVerified : Bool
  deriving DecidableEq

def eligible (e : Evidence) : Bool :=
  e.authorized && e.safetyReviewed && e.comparableHumanOutcome && e.survivalVerified

theorem eligible_requires_survival (e : Evidence) (h : eligible e = true) :
    e.survivalVerified = true := by
  cases e with
  | mk a s c v => cases a <;> cases s <;> cases c <;> cases v <;> simp [eligible] at *

theorem unknown_safety_blocks (e : Evidence) (h : e.safetyReviewed = false) :
    eligible e = false := by simp [eligible,h]

theorem unconsented_blocks (e : Evidence) (h : e.authorized = false) :
    eligible e = false := by simp [eligible,h]

theorem biomarker_only_not_eligible :
    eligible ⟨true,true,true,false⟩ = false := by decide

/-- Separate scopes; a free link never entails rights to adapt. -/
structure Rights where
  freeRead : Bool
  adaptGranted : Bool
  attributionReady : Bool
  otherRightsCleared : Bool
  deriving DecidableEq

def adaptAllowed (r : Rights) : Bool :=
  r.adaptGranted && r.attributionReady && r.otherRightsCleared

theorem read_not_adapt : ∃ r : Rights, r.freeRead = true ∧ adaptAllowed r = false := by
  exact ⟨⟨true,false,true,true⟩,rfl,rfl⟩

theorem unclear_rights_blocks (r : Rights) (h : r.otherRightsCleared = false) :
    adaptAllowed r = false := by simp [adaptAllowed,h]

/-- Any exact roundtrip gives injective encoding; it does not assert physical identity. -/
theorem roundtrip_injective {α β : Type} (e : α → β) (d : β → α)
    (h : ∀ x, d (e x) = x) : ∀ x y, e x = e y → x = y := by
  intro x y hxy
  calc
    x = d (e x) := (h x).symm
    _ = d (e y) := congrArg d hxy
    _ = y := h y

structure CopyState where
  bytes : List Nat
  token : Nat
  deriving DecidableEq

theorem equal_bytes_distinct_tokens :
    ∃ x y : CopyState, x.bytes = y.bytes ∧ x ≠ y := by
  refine ⟨⟨[1,3,1,7],0⟩,⟨[1,3,1,7],1⟩,rfl,?_⟩
  decide

/-- Finite objective arithmetic on normalized synthetic integers. -/
def score (a b g d H Q R C : Int) := a*H+b*Q-g*R-d*C
theorem interval_score_bound (a b g d H Q R C lH lQ uR uC : Int)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hg : 0 ≤ g) (hd : 0 ≤ d)
    (hH : lH ≤ H) (hQ : lQ ≤ Q) (hR : R ≤ uR) (hC : C ≤ uC) :
    score a b g d lH lQ uR uC ≤ score a b g d H Q R C := by
  have ah := Int.mul_le_mul_of_nonneg_left hH ha
  have bq := Int.mul_le_mul_of_nonneg_left hQ hb
  have gr := Int.mul_le_mul_of_nonneg_left hR hg
  have dc := Int.mul_le_mul_of_nonneg_left hC hd
  unfold score
  omega

#print axioms eligible_requires_survival
#print axioms unknown_safety_blocks
#print axioms unconsented_blocks
#print axioms biomarker_only_not_eligible
#print axioms read_not_adapt
#print axioms unclear_rights_blocks
#print axioms roundtrip_injective
#print axioms equal_bytes_distinct_tokens
#print axioms interval_score_bound
end KnowledgeLifeSafety
