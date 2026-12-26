import Std
namespace AnamnesisBridge
def enabled (state pre conclusion : BitVec 4) (allowed : Bool) : Bool :=
  allowed && pre != 0 && (conclusion == 1 || conclusion == 2 || conclusion == 4 || conclusion == 8) &&
      (state &&& pre) == pre
def hardwareStep (state pre conclusion : BitVec 4) (allowed : Bool) : BitVec 4 :=
  if enabled state pre conclusion allowed then state ||| conclusion else state
theorem refinement_bit (s p c : BitVec 4) (allow : Bool) (i : Nat) :
    (hardwareStep s p c allow).getLsbD i =
    (s.getLsbD i || (enabled s p c allow && c.getLsbD i)) := by
  cases h : enabled s p c allow <;> simp [hardwareStep,h]
theorem hardware_denied (s p c : BitVec 4) :
    hardwareStep s p c false = s := by simp [hardwareStep,enabled]
theorem hardware_empty_pre (s c : BitVec 4) (a : Bool) :
    hardwareStep s 0 c a = s := by simp [hardwareStep,enabled]
theorem hardware_preserves_bit (s p c : BitVec 4) (a : Bool) (i : Nat)
    (h : s.getLsbD i = true) :
    (hardwareStep s p c a).getLsbD i = true := by rw [refinement_bit,h]; rfl
theorem hardware_rule_sound (s p c : BitVec 4) (a : Bool) (i : Nat)
    (h : (hardwareStep s p c a).getLsbD i = true) :
    s.getLsbD i = true ∨ (enabled s p c a = true ∧ c.getLsbD i = true) := by
  rw [refinement_bit] at h
  simpa only [Bool.or_eq_true, Bool.and_eq_true] using h
theorem guard_refines_subset (s p : BitVec 4) :
    (s &&& p) = p ↔ ∀ i : Nat, i < 4 → p.getLsbD i = true → s.getLsbD i = true := by
  constructor
  · intro h i hi hp
    have he := congrArg (fun x : BitVec 4 => x.getLsbD i) h
    simpa [hp] using he
  · intro h
    apply BitVec.eq_of_getLsbD_eq
    intro i hi
    rw [BitVec.getLsbD_and]
    cases hp : p.getLsbD i
    · simp [hp]
    · simp [h i hi hp]
#print axioms guard_refines_subset
#print axioms refinement_bit
#print axioms hardware_denied
#print axioms hardware_empty_pre
#print axioms hardware_preserves_bit
#print axioms hardware_rule_sound
end AnamnesisBridge
