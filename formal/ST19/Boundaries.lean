import Std
namespace ST19Boundaries

inductive Machine where
  | square | double
  deriving DecidableEq, Repr

def q : Machine → Machine := id
def size (_ : Machine) : Nat := 1317
def seed (_ : Machine) : String := "Cosmic Love Is The Solution For Everything."
def enc (m : Machine) : Bool := match m with | .square => false | .double => true
def dec (b : Bool) : Machine := if b then .double else .square
def mark (m : Machine) (p : Nat) : Nat := match m with | .square => p*p | .double => p+p

theorem shared_bundle_countermodel :
    q .square = .square ∧ q .double = .double ∧
    size .square = size .double ∧ seed .square = seed .double ∧
    dec (enc .square) = .square ∧ dec (enc .double) = .double ∧
    Machine.square ≠ Machine.double ∧ mark .square 3 = 9 ∧ mark .double 3 = 6 := by decide

-- Exact target recovery iff observations separate the target's fibers.
-- The inhabitant is used only for observations outside the image.
theorem target_factorization {W O T : Type} (obs : W → O) (target : W → T)
    (default : T) :
    (∀ w v, obs w = obs v → target w = target v) ↔
      (∃ recover : O → T, ∀ w, recover (obs w) = target w) := by
  classical
  constructor
  · intro h
    let recover : O → T := fun o =>
      if p : ∃ w, obs w = o then target (Classical.choose p) else default
    refine ⟨recover, ?_⟩
    intro w
    have p : ∃ v, obs v = obs w := ⟨w,rfl⟩
    dsimp [recover]
    rw [dite_eq_left p]
    exact h _ _ (Classical.choose_spec p)
  · rintro ⟨recover, h⟩ w v e
    rw [← h w, ← h v, e]

-- Finite cut of infinite ramp: internal transfers cancel exactly.
def cut (f : Nat → Int) : Nat → Int
  | 0 => 0
  | n+1 => cut f n + (f (n+1) - f n)

theorem infinite_flow_cut (f : Nat → Int) (n : Nat) :
    cut f n = f n - f 0 := by
  induction n with
  | zero => simp [cut]
  | succ n ih =>
    rw [cut, ih]
    omega

theorem ramp_cut (a : Int) (n : Nat) :
    cut (fun k => (k : Int)*a) n = (n : Int)*a := by
  rw [infinite_flow_cut]
  simp

theorem no_positive_ramp_with_zero_boundary (a : Int) (n : Nat)
    (ha : 0 < a) (hn : 0 < n) : cut (fun k => (k : Int)*a) n ≠ 0 := by
  rw [ramp_cut]
  have hp : 0 < (n : Int) * a := Int.mul_pos (by omega) ha
  omega

theorem finite_reserve_exact (reserve amount n : Nat)
    (ha : 0 < amount) : n*amount ≤ reserve ↔ n ≤ reserve/amount :=
  (Nat.le_div_iff_mul_le ha).symm

-- Distinct fixed points and no solution are both possible. Unique fixed
-- point alone does not imply global convergence of forward iteration.
theorem bit_flip_no_fixed : ¬ ∃ b : Bool, (!b) = b := by decide
def next (x : Fin 3) : Fin 3 := if x = 0 then 0 else if x = 1 then 2 else 1
theorem unique_not_convergent :
    (∀ x : Fin 3, next x = x ↔ x = 0) ∧
    next 1 = 2 ∧ next 2 = 1 := by decide

#print axioms shared_bundle_countermodel
#print axioms target_factorization
#print axioms infinite_flow_cut
#print axioms ramp_cut
#print axioms no_positive_ramp_with_zero_boundary
#print axioms finite_reserve_exact
#print axioms bit_flip_no_fixed
#print axioms unique_not_convergent
end ST19Boundaries
