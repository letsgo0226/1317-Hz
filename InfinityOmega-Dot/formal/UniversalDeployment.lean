import Std
namespace InfinityDeployment
inductive Status | certified | unknown | denied
deriving DecidableEq
def gate (authorized supported verified : Bool) : Status :=
  if !authorized then .denied else if supported && verified then .certified else .unknown
theorem denied_unauthorized (s v:Bool) : gate false s v=.denied := by simp [gate]
theorem certified_requires_verification (a s v:Bool) :
    gate a s v=.certified ↔ a=true ∧ s=true ∧ v=true := by
  cases a <;> cases s <;> cases v <;> decide
theorem unsupported_not_certified (a v:Bool) :
    gate a false v≠.certified := by cases a <;> cases v <;> decide
-- Cantor-style diagonal: unrestricted Boolean functions cannot all be enumerated.
-- This does not itself formalize the halting problem or enumerate computable functions.
theorem diagonal_family (e:Nat→Nat→Bool) :
    ¬ ∃ n, ∀ k,e n k=!(e k k) := by
  rintro ⟨n,h⟩
  have hh:=h n
  generalize e n n = b at hh
  cases b <;> contradiction
#print axioms denied_unauthorized
#print axioms certified_requires_verification
#print axioms unsupported_not_certified
#print axioms diagonal_family
end InfinityDeployment
