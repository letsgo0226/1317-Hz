import Std
namespace ST14

-- A signal must be available before the choice. A future bit is a model input.
def Perfect (signal : Bool → Bool) (guess : Bool → Bool) : Prop :=
  ∀ x, guess (signal x) = x

theorem distinction (s g : Bool → Bool) (h : Perfect s g) :
    s false ≠ s true := by
  intro e
  have bad : false = true := (h false).symm.trans ((congrArg g e).trans (h true))
  cases bad

theorem decoder_exists (s : Bool → Bool) (h : s false ≠ s true) :
    ∃ g, Perfect s g := by
  refine ⟨fun y => if y = s true then true else false, ?_⟩
  intro x
  cases x <;> simp [h]

-- x = future (guess (signal x)) is an additional consistency condition.
theorem consistency (s g future : Bool → Bool) (h : Perfect s g) (x : Bool) :
    x = future (g (s x)) ↔ x = future x := by rw [h x]

theorem contrarian (s g : Bool → Bool) (h : Perfect s g) :
    ¬ ∃ x, x = !(g (s x)) := by
  rintro ⟨x,hx⟩
  rw [h x] at hx
  cases x <;> simp at hx

-- Amounts in cents, settled is a separate external observation.
def paid (correct settled : Bool) (fee : Nat) : Nat :=
  if correct && settled then fee else 0

theorem perfect_unpaid (s g : Bool → Bool) (h : Perfect s g) (x : Bool) (fee : Nat) :
    g (s x) = x ∧ paid (g (s x) == x) false fee = 0 := by
  exact ⟨h x, by simp [paid]⟩

theorem gain_iff (ok settled : Bool) (fee cost : Nat) :
    cost < paid ok settled fee ↔ ok = true ∧ settled = true ∧ cost < fee := by
  cases ok <;> cases settled <;> simp [paid]

theorem every_period (b income cost : Nat → Nat)
    (book : ∀ t, b (t+1) + cost t = b t + income t) :
    (∀ t, b t < b (t+1)) ↔ (∀ t, cost t < income t) := by
  constructor <;> intro h t <;> (have h1 := h t; have h2 := book t; omega)

theorem payer_bound (b p : Nat → Nat)
    (closed : ∀ t, b t + p t = b 0 + p 0)
    (gain : ∀ t, b t < b (t+1)) : False := by
  have lower : ∀ t, b 0 + t ≤ b t := by
    intro t
    induction t with
    | zero => simp
    | succ t ih =>
      have := gain t
      omega
  have a := lower (p 0 + 1)
  have c := closed (p 0 + 1)
  omega
end ST14
#print axioms ST14.distinction
#print axioms ST14.decoder_exists
#print axioms ST14.consistency
#print axioms ST14.contrarian
#print axioms ST14.perfect_unpaid
#print axioms ST14.gain_iff
#print axioms ST14.every_period
#print axioms ST14.payer_bound
