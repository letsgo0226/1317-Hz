import Std
namespace GOntology
-- A uniform representation, not a claim of assumption-free computation.
def encode (g : List Nat) : List Nat := 1 :: g
def decode (g : List Nat) : List Nat := g.tail
theorem recovery (g : List Nat) : decode (encode g) = g := rfl
theorem unique_given_code (a b : List Nat) (h : encode a = encode b) : a = b := by
  exact congrArg decode h
-- Knowing only the universal recovery property cannot identify the unknown object.
theorem underdetermination :
    ∃ a b : List Nat, a ≠ b ∧ decode (encode a) = a ∧ decode (encode b) = b := by
  exact ⟨[], [0], by decide, rfl, rfl⟩
def extend (g : List Nat) (x : Nat) := (g, x)
theorem core_invariant (g : List Nat) (x : Nat) : (extend g x).1 = g := rfl
theorem distinct_extensions (g : List Nat) : extend g 0 ≠ extend g 1 := by
  intro h
  have h' := congrArg Prod.snd h
  exact (by decide : (0 : Nat) ≠ 1) h'
-- Constant identity observation: point mass, not raw byte entropy.
def identityObservation (g : List Nat) (_ : Nat) := g
theorem constant_observation (g : List Nat) (a b : Nat) :
    identityObservation g a = identityObservation g b := rfl
#print axioms recovery
#print axioms unique_given_code
#print axioms underdetermination
#print axioms core_invariant
#print axioms distinct_extensions
#print axioms constant_observation
end GOntology
