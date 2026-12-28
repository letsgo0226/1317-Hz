import Std
namespace ST15

abbrev T := Fin 3
-- External condition e selects the affine permutation x ↦ 2x+e mod 3.
def f (e x : T) : T := ⟨(2*x.val + e.val) % 3, by omega⟩
def root (e : T) : T := ⟨(2*e.val) % 3, by omega⟩

theorem fixed_iff : ∀ e x : T, f e x = x ↔ x = root e := by decide
theorem fixed_unique (e : T) :
    f e (root e) = root e ∧ ∀ x, f e x = x → x = root e :=
  ⟨(fixed_iff e _).mpr rfl, fun x => (fixed_iff e x).mp⟩

theorem reversible : ∀ e x : T, f e (f e x) = x := by decide
theorem nonconstant : ∀ e : T, f e 0 ≠ f e 1 := by decide
theorem root_decodes : ∀ e : T, root (root e) = e := by decide

def step (e x : T) : Nat → T
  | 0 => x
  | n+1 => f e (step e x n)

theorem never_reaches (e x : T) (hne : x ≠ root e) (n : Nat) :
    step e x n ≠ root e := by
  induction n with
  | zero => exact hne
  | succ n ih =>
    intro h
    rw [step] at h
    have k := congrArg (f e) h
    rw [reversible, (fixed_unique e).1] at k
    exact ih k

theorem necessary {Y : Type} (s : T → Y) (d : Y → T)
    (ok : ∀ e, d (s e) = root e) (a b : T) (same : s a = s b) : a = b := by
  have h := congrArg d same
  rw [ok, ok] at h
  have k := congrArg root h
  rw [root_decodes, root_decodes] at k
  exact k

theorem blind_fails {Y : Type} (y : Y) (d : Y → T) :
    ¬ ∀ e : T, d y = root e := by
  intro ok
  have h := necessary (fun _ => y) d ok 0 1 rfl
  exact (by decide : (0 : T) ≠ 1) h

theorem informed : ∀ e : T, f e (root e) = root e :=
  fun e => (fixed_unique e).1

end ST15
#print axioms ST15.fixed_iff
#print axioms ST15.fixed_unique
#print axioms ST15.reversible
#print axioms ST15.nonconstant
#print axioms ST15.root_decodes
#print axioms ST15.never_reaches
#print axioms ST15.necessary
#print axioms ST15.blind_fails
#print axioms ST15.informed
