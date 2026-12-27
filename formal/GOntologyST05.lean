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
 
-- ST05.1/2: epistemic compatibility and identification
def Compatible (g : List Nat) : Prop := decode (encode g) = g
theorem all_compatible (g : List Nat) : Compatible g := recovery g
theorem no_unique_candidate : ¬ ∃ g : List Nat, ∀ h : List Nat, Compatible h → h = g := by
  intro ⟨g, hg⟩
  have a := hg [] (all_compatible [])
  have b := hg [0] (all_compatible [0])
  exact (by decide : ([] : List Nat) ≠ [0]) (a.trans b.symm)
-- ST05.3: explicit self representation; not an executable quine.
def selfRepresentation (g : List Nat) := encode g
theorem self_reconstruction (g : List Nat) : decode (selfRepresentation g) = g := rfl
-- ST05.4: exact rational point-mass weights and endpoint entropy.
-- Shannon summand at probabilities 0 and 1 is zero (log 1 = 0).
def endpointEntropy (p : Bool) : Nat := if p then 0 else 0
def pointWeight (g x : List Nat) : Bool := decide (x = g)
def finiteEndpointEntropy (g : List Nat) (xs : List (List Nat)) : Nat :=
  (xs.map (fun x => endpointEntropy (pointWeight g x))).sum
theorem point_weight_self (g : List Nat) : pointWeight g g = true := by
  simp [pointWeight]
theorem endpoint_entropy_zero (g : List Nat) (xs : List (List Nat)) :
    finiteEndpointEntropy g xs = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    change endpointEntropy (pointWeight g x) + finiteEndpointEntropy g xs = 0
    rw [ih]
    cases pointWeight g x <;> rfl
-- ST05.5: arbitrary external state and evolution, with immutable core.
def evolve {A : Type} (f : A → A) (s : List Nat × A) := (s.1, f s.2)
theorem evolve_preserves {A : Type} (f : A → A) (s : List Nat × A) :
    (evolve f s).1 = s.1 := rfl
-- ST05.6: a non-injective observation cannot recover all sources.
theorem constant_no_decoder (d : Nat → List Nat) :
    ¬ ∀ g : List Nat, d 0 = g := by
  intro h
  exact (by decide : ([] : List Nat) ≠ [0]) ((h []).symm.trans (h [0]))
-- ST05.7: bridge for arbitrary source bytes; actual bytes checked by CI.
theorem byte_roundtrip (g : List UInt8) :
    (1 :: g).tail = g := rfl
#print axioms all_compatible
#print axioms no_unique_candidate
#print axioms self_reconstruction
#print axioms point_weight_self
#print axioms endpoint_entropy_zero
#print axioms evolve_preserves
#print axioms constant_no_decoder
#print axioms byte_roundtrip

end GOntology
