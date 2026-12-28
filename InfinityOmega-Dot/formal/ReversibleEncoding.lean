import Std
namespace InfinityCodec
structure Codec (A B : Type) where
  e : A → B
  d : B → A
  leftInv : ∀ x, d (e x) = x
theorem left_inverse_injective {A B : Type} (c : Codec A B) (a b:A) :
    c.e a = c.e b → a=b := by
  intro h
  exact (c.leftInv a).symm.trans ((congrArg c.d h).trans (c.leftInv b))
theorem reversible_tag {A B : Type} (obs:A→B) (x:A) :
    (obs x,x).2=x := rfl
theorem no_decoder_on_collision {A B : Type} (obs:A→B) (a b:A)
    (collision:obs a=obs b) (different:a≠b) :
    ¬ ∃ d:B→A, ∀ x,d (obs x)=x := by
  rintro ⟨d,h⟩
  exact different ((h a).symm.trans ((congrArg d collision).trans (h b)))
#print axioms left_inverse_injective
#print axioms reversible_tag
#print axioms no_decoder_on_collision
end InfinityCodec
