import Std
namespace ST17
abbrev T := Fin 3
def first (e : T) := e == 2
def second (e : T) := e == 1
def read (a b : Option Bool) : Option T :=
  match a with
  | none => none
  | some true => some 2
  | some false => match b with
    | none => none
    | some true => some 1
    | some false => some 0

theorem missing : ∀ b : Option Bool, read none b = none := by intro b; rfl
theorem incomplete_signal : read (some false) none = none := by rfl
theorem early : ∀ b : Option Bool, read (some true) b = some 2 := by intro b; rfl
theorem complete : ∀ e : T, read (some (first e)) (some (second e)) = some e := by decide

theorem one_bit_insufficient (s : T → Bool) (d : Bool → T) :
    ¬ ∀ e, d (s e) = e := by
  intro h
  have two : ∀ x : Bool, d x = d false ∨ d x = d true := by
    intro x
    cases x <;> simp
  have cover : ∀ e : T, e = d false ∨ e = d true := by
    intro e
    have k := two (s e)
    rw [h e] at k
    exact k
  exact (by decide : ∀ a b : T, ¬ ∀ e : T, e = a ∨ e = b) _ _ cover

theorem same_history {H : Type} (guess : H → T) (u v : H)
    (same : u = v) (a b : T) (diff : a ≠ b) :
    ¬ (guess u = a ∧ guess v = b) := by
  rintro ⟨x,y⟩
  exact diff (x.symm.trans ((congrArg guess same).trans y))

-- Signed cents. Forecast is not part of the settled ledger.
def close (opening credit cost : Int) (_forecast : Option T) := opening + credit - cost

theorem prediction_neutral (b i c : Int) (x y : Option T) :
    close b i c x = close b i c y := rfl

theorem no_credit (b c : Int) (hc : 0 ≤ c) (x : Option T) :
    close b 0 c x ≤ b := by unfold close; omega

theorem break_even (b i c : Int) (x : Option T) :
    b < close b i c x ↔ c < i := by unfold close; omega

theorem unpaid_run (b c : Nat → Int) (x : Nat → Option T)
    (cost : ∀ t, 0 ≤ c t)
    (step : ∀ t, b (t+1) = close (b t) 0 (c t) (x t)) (t : Nat) :
    b t ≤ b 0 := by
  induction t with
  | zero => exact Int.le_refl _
  | succ t ih =>
    rw [step t]
    exact Int.le_trans (no_credit _ _ (cost t) _) ih
end ST17
#print axioms ST17.missing
#print axioms ST17.incomplete_signal
#print axioms ST17.early
#print axioms ST17.complete
#print axioms ST17.one_bit_insufficient
#print axioms ST17.same_history
#print axioms ST17.prediction_neutral
#print axioms ST17.no_credit
#print axioms ST17.break_even
#print axioms ST17.unpaid_run
