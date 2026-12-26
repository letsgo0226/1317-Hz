import Std
namespace NAB

/-- An abstract digital symbol channel; not a proof about sound waves. -/
def encode (bits : List Bool) : List Bool := true :: bits
def decode (bits : List Bool) : Option (List Bool) :=
  match bits with
  | true :: rest => some rest
  | _ => none
theorem decode_encode (bits : List Bool) : decode (encode bits) = some bits := rfl

theorem encode_injective (a b : List Bool) (h : encode a = encode b) : a = b := by
  simpa [encode] using h

theorem left_inverse_injective {A B : Type} (e : A → B) (d : B → A)
    (h : ∀ x, d (e x) = x) (x y : A) (eq : e x = e y) : x = y := by
  calc
    x = d (e x) := (h x).symm
    _ = d (e y) := congrArg d eq
    _ = y := h y

inductive Instruction where | stay | flip | left | right
  deriving DecidableEq, Repr
abbrev State := Int × (Int → Bool)
def effect : Instruction → Bool → Bool × Int
  | .stay, b => (b,0)
  | .flip, b => (!b,0)
  | .left, b => (b,-1)
  | .right, b => (b,1)
def step (i : Instruction) (s : State) : State :=
  let (h,t) := s
  let (b,d) := effect i (t h)
  (h+d, fun k => if k=h then b else t k)

def run (xs : List Instruction) (s : State) : State :=
  match xs with
  | [] => s
  | i::rest => run rest (step i s)

theorem run_append (a b : List Instruction) (s : State) :
    run (a++b) s = run b (run a s) := by
  induction a generalizing s with
  | nil => rfl
  | cons x xs ih => simp [run, ih]

theorem step_preserves_other (i : Instruction) (s : State) (k : Int)
    (hne : k ≠ s.1) : (step i s).2 k = s.2 k := by
  cases s with
  | mk h t => cases i <;> simp [step, effect, hne]

theorem flip_twice (s : State) : run [.flip,.flip] s = s := by
  cases s with
  | mk h t =>
    apply Prod.ext
    · simp [run, step, effect]
    · funext k
      by_cases e : k = h
      · simp [run, step, effect, e]
      · simp [run, step, effect, e]

/-- Local transition simulation lifts to every finite program (conditional). -/
theorem commuting_run {X Y I : Type} (f : X → Y)
    (sx : I → X → X) (sy : I → Y → Y)
    (h : ∀ i x, f (sx i x) = sy i (f x))
    (xs : List I) (x : X) :
    f (xs.foldl (fun s i => sx i s) x) =
    xs.foldl (fun s i => sy i s) (f x) := by
  induction xs generalizing x with
  | nil => rfl
  | cons i rest ih => simp [List.foldl, ih, h]

/-- Same observation with two incompatible decoding tasks: no common decoder. -/
theorem ambiguity_no_decoder : ¬ ∃ d : Bool → Bool,
    (∀ b, d b = b) ∧ (∀ b, d b = !b) := by
  rintro ⟨d, h1, h2⟩
  have a := h1 false
  have b := h2 false
  rw [a] at b
  contradiction

/-- A lossless code alone cannot imply a separate semantic predicate. -/
theorem lossless_not_semantic :
    ∃ e : Bool → Bool, ∃ d : Bool → Bool, ∃ K : Bool → Prop,
      (∀ b, d (e b) = b) ∧ ¬ ∀ b, K b := by
  refine ⟨id,id,fun _ => False, ?_, ?_⟩
  · intro b; rfl
  · intro h; exact h false

#print axioms decode_encode
#print axioms encode_injective
#print axioms left_inverse_injective
#print axioms run_append
#print axioms step_preserves_other
#print axioms flip_twice
#print axioms commuting_run
#print axioms ambiguity_no_decoder
#print axioms lossless_not_semantic
end NAB
