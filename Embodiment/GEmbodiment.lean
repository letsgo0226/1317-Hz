
namespace GEmbodiment

universe u v

-- 可逆資訊映射
structure Codec (α : Type u) (β : Type v) where
  encode : α → β
  decode : β → α
  roundtrip : ∀ x, decode (encode x) = x

theorem encoding_injective
    {α : Type u} {β : Type v}
    (c : Codec α β) :
    Function.Injective c.encode := by
  intro x y h
  calc
    x = c.decode (c.encode x) := (c.roundtrip x).symm
    _ = c.decode (c.encode y) := congrArg c.decode h
    _ = y := c.roundtrip y

-- 計算迭代
def iterate {α : Type u}
    (f : α → α) : Nat → α → α
  | 0, x => x
  | n + 1, x => f (iterate f n x)

-- G 與物理實現之間的相容關係
structure Embodiment
    {α : Type u} {β : Type v}
    (G : α → α) (M : β → β) where
  codec : Codec α β
  commute : ∀ x,
    M (codec.encode x) = codec.encode (G x)

-- 任意有限步計算保持
theorem computation_preserved
    {α : Type u} {β : Type v}
    {G : α → α} {M : β → β}
    (e : Embodiment G M)
    (n : Nat) (x : α) :
    iterate M n (e.codec.encode x) =
      e.codec.encode (iterate G n x) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change M (iterate M n (e.codec.encode x)) =
      e.codec.encode (G (iterate G n x))
    rw [ih]
    exact e.commute _

-- 不動點保持
theorem fixed_point_preserved
    {α : Type u} {β : Type v}
    {G : α → α} {M : β → β}
    (e : Embodiment G M)
    (x : α) (h : G x = x) :
    M (e.codec.encode x) = e.codec.encode x := by
  rw [e.commute x, h]

-- 不動點反向保持
theorem fixed_point_reflected
    {α : Type u} {β : Type v}
    {G : α → α} {M : β → β}
    (e : Embodiment G M)
    (x : α)
    (h : M (e.codec.encode x) = e.codec.encode x) :
    G x = x := by
  apply encoding_injective e.codec
  calc
    e.codec.encode (G x) =
        M (e.codec.encode x) := (e.commute x).symm
    _ = e.codec.encode x := h

#print axioms encoding_injective
#print axioms computation_preserved
#print axioms fixed_point_preserved
#print axioms fixed_point_reflected

end GEmbodiment
