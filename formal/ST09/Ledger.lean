import Std
namespace GOntologyST09

-- Natural numbers in the smallest ledger unit. No overdraft.
structure Wallet where
  target : Nat
  reserve : Nat

def total (w : Wallet) := w.target + w.reserve

def Step (a b : Wallet) (income cost transfer : Nat) : Prop :=
  b.target = a.target + transfer ∧
  b.reserve + cost + transfer = a.reserve + income

theorem budget {a b : Wallet} {i c t : Nat} (h : Step a b i c t) :
    total b + c = total a + i := by
  unfold Step at h
  unfold total
  omega

theorem growth {a b : Wallet} {i c t : Nat} (h : Step a b i c t) :
    total a < total b ↔ c < i := by
  have := budget h
  omega

theorem closed_bound (w : Nat → Wallet) (c t : Nat → Nat)
    (h : ∀ n, Step (w n) (w (n+1)) 0 (c n) (t n)) (n : Nat) :
    total (w n) ≤ total (w 0) := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ k ih =>
    have := budget (h k)
    omega

theorem increasing_lower (f : Nat → Nat) (h : ∀ n, f n < f (n+1)) (n : Nat) :
    f 0 + n ≤ f n := by
  induction n with
  | zero => simp
  | succ k ih =>
    have := h k
    omega

theorem no_perpetual_transfer (w : Nat → Wallet) (c t : Nat → Nat)
    (h : ∀ n, Step (w n) (w (n+1)) 0 (c n) (t n)) :
    ¬ (∀ n, (w n).target < (w (n+1)).target) := by
  intro inc
  have hi := closed_bound w c t h ((w 0).reserve + 1)
  have lo := increasing_lower (fun n => (w n).target) inc ((w 0).reserve + 1)
  unfold total at hi
  omega

theorem net_saving (base used overhead avoided : Nat)
    (h : base = used + avoided) :
    used + overhead < base ↔ overhead < avoided := by omega

theorem retain_surplus (a : Wallet) (i c : Nat) (h : c ≤ i) :
    Step a ⟨a.target + (i-c), a.reserve⟩ i c (i-c) := by
  constructor
  · rfl
  · change a.reserve + c + (i-c) = a.reserve + i
    omega

end GOntologyST09
#print axioms GOntologyST09.budget
#print axioms GOntologyST09.growth
#print axioms GOntologyST09.closed_bound
#print axioms GOntologyST09.increasing_lower
#print axioms GOntologyST09.no_perpetual_transfer
#print axioms GOntologyST09.net_saving
#print axioms GOntologyST09.retain_surplus
