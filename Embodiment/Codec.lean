import Std
namespace Embodiment
def encode (xs : List Bool) := true :: xs
def decode (xs : List Bool) : Option (List Bool) :=
  match xs with
  | true :: tail => some tail
  | _ => none
theorem roundtrip (xs : List Bool) : decode (encode xs) = some xs := rfl
theorem injective (xs ys : List Bool) (h : encode xs = encode ys) : xs = ys := by
  exact (List.cons.inj h).2
#print axioms roundtrip
#print axioms injective
end Embodiment
