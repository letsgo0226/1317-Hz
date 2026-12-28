import Std
namespace ST12

-- f i is sent by node i towards its predecessor. f 0 is the outgoing boundary.
def net (f : Nat → Nat) (i : Nat) : Int := (f (i+1) : Int) - (f i : Int)

def prefixNet (f : Nat → Nat) : Nat → Int
  | 0 => 0
  | n+1 => prefixNet f n + net f n

def ramp (a i : Nat) := i * a

theorem local_gain (a i : Nat) : net (ramp a) i = (a : Int) := by
  unfold net ramp
  rw [Nat.succ_mul]
  omega

theorem boundary (f : Nat → Nat) (n : Nat) :
    prefixNet f n = (f n : Int) - (f 0 : Int) := by
  induction n with
  | zero => simp [prefixNet]
  | succ n ih => rw [prefixNet, ih]; unfold net; omega

theorem ramp_total (a n : Nat) : prefixNet (ramp a) n = ((n*a : Nat) : Int) := by
  rw [boundary]
  simp [ramp]

theorem closed_total (f : Nat → Nat) (n : Nat) (h : f n = f 0) :
    prefixNet f n = 0 := by rw [boundary, h]; omega

theorem lower_bound (f : Nat → Nat) (n : Nat)
    (h : ∀ i, i < n → 0 < net f i) : f 0 + n ≤ f n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have p := ih (fun i hi => h i (by omega))
    have q := h n (by omega)
    unfold net at q
    omega

theorem ring_impossible (f : Nat → Nat) (n : Nat) (hn : 0 < n) (e : f n = f 0) :
    ¬ (∀ i, i < n → 0 < net f i) := by
  intro h
  have := lower_bound f n h
  omega

theorem unbounded (f : Nat → Nat) (h : ∀ i, 0 < net f i) (cap : Nat) :
    ∃ i, cap < f i := by
  refine ⟨cap+1, ?_⟩
  have := lower_bound f (cap+1) (fun i _ => h i)
  omega

-- Independent time axis, balances in indivisible units
theorem repeated (b : Nat → Nat) (a : Nat) (h : ∀ t, b (t+1) = b t + a)
    (t : Nat) : b t = b 0 + t*a := by
  induction t with
  | zero => simp
  | succ t ih => rw [h t, ih, Nat.succ_mul]; omega

theorem no_permanent_growth (b reserve : Nat → Nat)
    (h : ∀ t, b t + reserve t = b 0 + reserve 0) :
    ¬ (∀ t, b t < b (t+1)) := by
  intro inc
  have p := lower_bound b (reserve 0+1) (by
    intro i _
    unfold net
    have := inc i
    omega)
  have := h (reserve 0+1)
  omega

theorem cycle_returns (b : Nat → Nat) (n : Nat) (hn : 0 < n) (back : b n = b 0) :
    ¬ (∀ t, t < n → b t < b (t+1)) := by
  intro h
  apply ring_impossible b n hn back
  intro t ht
  have := h t ht
  unfold net
  omega

end ST12
#print axioms ST12.local_gain
#print axioms ST12.boundary
#print axioms ST12.ramp_total
#print axioms ST12.closed_total
#print axioms ST12.lower_bound
#print axioms ST12.ring_impossible
#print axioms ST12.unbounded
#print axioms ST12.repeated
#print axioms ST12.no_permanent_growth
#print axioms ST12.cycle_returns
