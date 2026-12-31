import Std
namespace GMinimalBootstrap
inductive Bit where
  | z | o
  deriving DecidableEq, Repr

def inputSymbol : Bit → Nat
  | .z => 1
  | .o => 2

def encodeSymbol : Bit → Nat
  | .z => 3
  | .o => 4

def decodeSymbol : Nat → Option Bit
  | 3 => some .z
  | 4 => some .o
  | _ => none

theorem symbol_roundtrip (b : Bit) : decodeSymbol (encodeSymbol b) = some b := by
  cases b <;> rfl

theorem no_blank_alias (b : Bit) : inputSymbol b ≠ 0 ∧ encodeSymbol b ≠ 0 := by
  cases b <;> decide

theorem encoded_injective {a b : Bit} (h : encodeSymbol a = encodeSymbol b) : a = b := by
  have x := congrArg decodeSymbol h
  rw [symbol_roundtrip, symbol_roundtrip] at x
  exact Option.some.inj x

def encodeTape (bits : List Bit) : List Nat := bits.map encodeSymbol

def decodeTape : List Nat → Option (List Bit)
  | [] => some []
  | v :: vs => do
      let b ← decodeSymbol v
      let bs ← decodeTape vs
      pure (b :: bs)

theorem tape_roundtrip (x : List Bit) : decodeTape (encodeTape x) = some x := by
  induction x with
  | nil => rfl
  | cons x xs ih =>
      simp [encodeTape] at *
      simp [decodeTape, symbol_roundtrip, ih]

theorem tape_injective {a b : List Bit} (h : encodeTape a = encodeTape b) : a = b := by
  have e := congrArg decodeTape h
  rw [tape_roundtrip, tape_roundtrip] at e
  exact Option.some.inj e

theorem capsule_budget : 1317 + 381 = 1698 ∧ 1698 ≤ 2048 := by decide

#print axioms symbol_roundtrip
#print axioms no_blank_alias
#print axioms encoded_injective
#print axioms tape_roundtrip
#print axioms tape_injective
#print axioms capsule_budget
end GMinimalBootstrap
