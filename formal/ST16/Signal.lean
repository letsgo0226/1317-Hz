import Std
namespace ST16

-- State may include arbitrary memory and the program. No hidden access to e.
def run {S Y : Type} (step : S → Y → S) (init : S) (obs : Nat → Y) : Nat → S
  | 0 => init
  | n+1 => step (run step init obs n) (obs n)

theorem same_prefix {S Y : Type} (step : S → Y → S) (init : S)
    (u v : Nat → Y) (n : Nat) (h : ∀ i, i < n → u i = v i) :
    run step init u n = run step init v n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have e := ih (fun i hi => h i (by omega))
    rw [run, run, e, h n (by omega)]

theorem no_separation {S Y A : Type} (step : S → Y → S) (init : S)
    (u v : Nat → Y) (n : Nat) (h : ∀ i, i < n → u i = v i)
    (d : S → A) (a b : A) (ne : a ≠ b) :
    ¬ (d (run step init u n) = a ∧ d (run step init v n) = b) := by
  rintro ⟨ha,hb⟩
  exact ne (ha.symm.trans ((congrArg d (same_prefix step init u v n h)).trans hb))

theorem repeated_signal {S Y : Type} (step : S → Y → S) (init : S)
    (a b : Y) (h : a = b) (n : Nat) :
    run step init (fun _ => a) n = run step init (fun _ => b) n := by
  exact same_prefix step init _ _ n (fun _ _ => h)

theorem quine {S : Type} (q : S → S) (g : S) (h : q g = g) (n : Nat) :
    run (fun x (_ : Unit) => q x) g (fun _ => ()) n = g := by
  induction n with
  | zero => rfl
  | succ n ih => rw [run, ih]; exact h

abbrev T := Fin 3
def f (e x : T) : T := ⟨(2*x.val+e.val)%3, by omega⟩
def root (e : T) : T := ⟨(2*e.val)%3, by omega⟩
def bitA (e : T) := e == 2
def bitB (e : T) := e == 1
def decode (a b : Bool) : T := if a then 2 else if b then 1 else 0

theorem collision : bitA 0 = bitA 1 ∧ root 0 ≠ root 1 := by decide
theorem two_bits : ∀ e : T, decode (bitA e) (bitB e) = e := by decide
theorem one_query : ∀ e : T, f e 0 = e := by decide
theorem solve : ∀ e x : T, f e x = x ↔ x = root (f e 0) := by decide
theorem blind (guess : T) : ¬ ∀ e : T, guess = root e := by
  intro h
  exact collision.2 ((h 0).symm.trans (h 1))
end ST16
#print axioms ST16.same_prefix
#print axioms ST16.no_separation
#print axioms ST16.repeated_signal
#print axioms ST16.quine
#print axioms ST16.collision
#print axioms ST16.two_bits
#print axioms ST16.one_query
#print axioms ST16.solve
#print axioms ST16.blind
