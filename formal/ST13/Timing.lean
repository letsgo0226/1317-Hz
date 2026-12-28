import Std
namespace ST13

-- x t i is the opening balance. f t i is the outbound amount.
abbrev Grid := Nat → Nat → Nat
def Book (x f : Grid) : Prop :=
  ∀ t i, x (t+1) i + f t i = x t i + f t (i+1)
def Funded (x f : Grid) : Prop := ∀ t i, f t i ≤ x t i
def ramp (a : Nat) : Grid := fun _ i => i*a
def ideal (a : Nat) : Grid := fun t _ => t*a

theorem simultaneous (a : Nat) : Book (ideal a) (ramp a) := by
  intro t i
  unfold ideal ramp
  rw [Nat.succ_mul, Nat.succ_mul]
  omega

theorem accumulation (x : Grid) (a : Nat) (h : Book x (ramp a)) (t i : Nat) :
    x t i = x 0 i + t*a := by
  induction t with
  | zero => simp
  | succ t ih =>
    have e := h t i
    unfold ramp at e
    rw [Nat.succ_mul] at e
    rw [Nat.succ_mul]
    omega

theorem zero_lock (x f : Grid) (h : Book x f) (p : Funded x f)
    (z : ∀ i, x 0 i = 0) (t : Nat) : ∀ i, x t i = 0 := by
  induction t with
  | zero => exact z
  | succ t ih =>
    intro i
    have e := h t i
    have q := p t (i+1)
    have u := ih (i+1)
    have v := ih i
    omega

theorem blocked (x : Grid) (a : Nat) (ha : 0 < a) (z : x 0 1 = 0) :
    ¬ Funded x (ramp a) := by
  intro h
  have p := h 0 1
  simp [ramp, z] at p
  omega

-- If every transfer needs its successor first, no natural-number execution order exists.
theorem no_first (rank : Nat → Nat) :
    ¬ (∀ i, rank (i+1) < rank i) := by
  intro h
  have bound : ∀ i, rank i + i ≤ rank 0 := by
    intro i
    induction i with
    | zero => simp
    | succ i ih =>
      have := h i
      omega
  have := bound (rank 0 + 1)
  omega

-- Two possible future choices with identical earlier observable input.
theorem no_decoder {A : Type} (readout : A → Bool) (u v : A) (same : u = v) :
    ¬ (readout u = false ∧ readout v = true) := by
  subst v
  simp

theorem funded_example (a : Nat) : Funded (fun t i => i*a + t*a) (ramp a) := by
  intro t i
  exact Nat.le_add_right (i*a) (t*a)

theorem funded_book (a : Nat) : Book (fun t i => i*a + t*a) (ramp a) := by
  intro t i
  unfold ramp
  simp only [Nat.succ_mul]
  omega
-- Two future branches p,q send u,v and receive back r,s.
theorem branches (b p q b' p' q' u v r s : Nat)
    (h : b' + r + s = b + u + v)
    (hp : p' + u = p + r) (hq : q' + v = q + s) :
    b + p + q = b' + p' + q' ∧ (b < b' ↔ p' + q' < p + q) ∧
    (p' = p → q' = q → b' = b) := by omega
end ST13
#print axioms ST13.simultaneous
#print axioms ST13.accumulation
#print axioms ST13.zero_lock
#print axioms ST13.blocked
#print axioms ST13.no_first
#print axioms ST13.no_decoder
#print axioms ST13.funded_example
#print axioms ST13.funded_book
#print axioms ST13.branches
