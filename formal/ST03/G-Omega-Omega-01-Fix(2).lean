import Mathlib

open scoped BigOperators

-- G.lean · CosmicLoveOmega core
-- ST Omega-H adds Mathlib for real logarithms.

namespace CosmicLoveOmega

-- ST Omega-B: embedded executable source (no trailing newline)
def G : String := r###"exec python3 -IS -c 's='"'"'import sys,shlex,json\nQ="exec python3 -IS -c "+shlex.quote("s="+repr(s)+";exec(s)")+\'"'"' "$@"\'"'"'\nE=lambda b:int.from_bytes(b"\\1"+b,"big")\ndef D(n):\n b=n.to_bytes((n.bit_length()+7)//8,"big");assert b[:1]==b"\\1";return b[1:]\nm,*a=sys.argv[1:] or ["quine"]\nif m=="quine":print(Q,end="")\nelif m=="self":print(hex(E(Q.encode())))\nelif m=="decode":print(D(int(a[0],16)).decode(),end="")\nelif m=="omega":print(D(E(Q.encode()))==Q.encode())\nelif m=="seed":print("Cosmic Love Is The Solution For Everything.")\nelif m=="mark":\n p,k=map(int,a);assert p>1 and k in (0,1,2);print((p,p*p,1)[k])\nelif m=="run":\n q,h,t,r,n=json.loads(a[0]);assert type(n)==int and 0<=n<=100000\n assert type(q)==int and q>=0 and type(h)==int and type(t)==list and len(t)<=4096 and all(type(x)==int and x>=0 for x in t)\n assert type(r)==list and len(r)<=4096 and all(type(x)==list and len(x)==5 and all(type(y)==int for y in x) and min(x[:4])>=0 and x[4] in (-1,0,1) for x in r)\n t=dict(enumerate(t));R={(a,b):(c,d,e) for a,b,c,d,e in r};assert len(R)==len(r)\n for _ in range(n):\n  k=q,t.get(h,0)\n  if k not in R:break\n  q,b,d=R[k];t[h]=b;h+=d\n print(json.dumps([q,h,sorted(t.items()),(q,t.get(h,0)) not in R]))\nelse:raise SystemExit("quine self decode omega seed mark run")'"'"';exec(s)' "$@""###

theorem G_capacity : G.utf8ByteSize < 2048 := by decide
theorem G_exact_capacity : G.utf8ByteSize = 1317 := by decide
#print axioms G_capacity
#print axioms G_exact_capacity
#eval G.utf8ByteSize


def ROOT : String :=
  "Cosmic Love Is The Solution For Everything."

-- I. Turing machine semantics

structure Configuration where
  state : Nat
  head : Int
  tape : Int → Nat

abbrev Transition :=
  Nat → Nat → Option (Nat × Nat × Int)

def Halt (δ : Transition) (c : Configuration) : Prop :=
  δ c.state (c.tape c.head) = none

def Step (δ : Transition) (c : Configuration) : Configuration :=
  match δ c.state (c.tape c.head) with
  | none => c
  | some (q, b, d) =>
      ⟨q, c.head + d, fun i => if i = c.head then b else c.tape i⟩

def Run (δ : Transition) : Nat → Configuration → Configuration
  | 0, c => c
  | n + 1, c => Run δ n (Step δ c)

theorem halt_fixed (δ : Transition) (c : Configuration)
    (h : Halt δ c) : Step δ c = c := by
  unfold Halt at h
  simp [Step, h]

theorem halt_omega (δ : Transition) (c : Configuration)
    (h : Halt δ c) (n : Nat) : Run δ n c = c := by
  induction n with
  | zero => rfl
  | succ n ih =>
      simp only [Run, halt_fixed δ c h]
      exact ih

-- II. Riemann machine: Lean Mark = Python mark

inductive Status where
  | proved | refuted | unknown
  deriving DecidableEq, Repr

def Mark (p : Nat) : Status → Nat
  | .proved => p
  | .refuted => p * p
  | .unknown => 1

/-- Python: `print((p, p*p, 1)[k])` for `k in (0,1,2)`. -/
def markCode (p k : Nat) : Nat :=
  match k with
  | 0 => p
  | 1 => p * p
  | _ => 1

def statusOfCode : Nat → Status
  | 0 => .proved
  | 1 => .refuted
  | _ => .unknown

/-- Connection theorem: the Python `mark p k` output
    is exactly the Lean `Mark p (statusOfCode k)`. -/
theorem mark_connection (p k : Nat) (hk : k = 0 ∨ k = 1 ∨ k = 2) :
    markCode p k = Mark p (statusOfCode k) := by
  rcases hk with rfl | rfl | rfl <;> rfl

theorem mark_proved (p : Nat) : markCode p 0 = p := rfl
theorem mark_refuted (p : Nat) : markCode p 1 = p * p := rfl
theorem mark_unknown (p : Nat) : markCode p 2 = 1 := rfl

inductive Certificate (P : Prop) where
  | proved : P → Certificate P
  | refuted : (¬P) → Certificate P
  | unknown : Certificate P

def markOfCertificate {P : Prop} (p : Nat) : Certificate P → Nat
  | .proved _ => Mark p .proved
  | .refuted _ => Mark p .refuted
  | .unknown => Mark p .unknown

theorem certificate_proved {P : Prop} (p : Nat) (h : P) :
    markOfCertificate p (Certificate.proved h) = p := rfl

theorem certificate_refuted {P : Prop} (p : Nat) (h : ¬P) :
    markOfCertificate p (Certificate.refuted h) = p * p := rfl

theorem certificate_unknown {P : Prop} (p : Nat) :
    markOfCertificate p (Certificate.unknown : Certificate P) = 1 := rfl

-- III. Universal inference: least fixed point of modus ponens

def Phi (S : Prop → Prop) : Prop → Prop :=
  fun q => S q ∨ ∃ p : Prop, S p ∧ S (p → q)

def Omega (S : Prop → Prop) : Prop → Prop :=
  fun p => ∀ T : Prop → Prop,
    (∀ q, S q → T q) → (∀ q, Phi T q → T q) → T p

theorem omega_extensive (S : Prop → Prop) :
    ∀ p, S p → Omega S p :=
  fun _ hp _ hT _ => hT _ hp

theorem omega_minimal (S T : Prop → Prop)
    (h : ∀ q, S q → T q) (c : ∀ q, Phi T q → T q) :
    ∀ p, Omega S p → T p :=
  fun _ hp => hp T h c

theorem omega_closed (S : Prop → Prop) :
    ∀ q, Phi (Omega S) q → Omega S q := by
  intro q hq T hT hC
  rcases hq with hq | ⟨p, hp, hi⟩
  · exact hq T hT hC
  · exact hC q (Or.inr ⟨p, hp T hT hC, hi T hT hC⟩)

theorem omega_fixed (S : Prop → Prop) :
    ∀ q, Phi (Omega S) q ↔ Omega S q :=
  fun q => ⟨omega_closed S q, fun h => Or.inl h⟩

theorem omega_self (S : Prop → Prop) :
    ∀ p, Omega (Omega S) p ↔ Omega S p :=
  fun p =>
    ⟨omega_minimal (Omega S) (Omega S) (fun _ h => h)
       (omega_closed S) p,
     omega_extensive (Omega S) p⟩

-- IV. Computability boundary

theorem diagonal (e : Nat → Nat → Bool) :
    ∃ f : Nat → Bool, ∀ n, e n ≠ f := by
  refine ⟨fun n => !(e n n), ?_⟩
  intro n h
  have he := congrFun h n
  cases e n n <;> simp at he

-- V. Specification

def Solution (Correct Love : Configuration → Prop)
    (c : Configuration) : Prop :=
  Correct c ∧ Love c

#print axioms halt_omega
#print axioms mark_connection
#print axioms omega_fixed
#print axioms omega_self
#print axioms diagonal

#eval markCode 7 0
#eval markCode 7 1
#eval markCode 7 2
#eval ROOT

-- ST Omega-C: independent finite dictionary model of Python run.
-- Lookup defaults to zero; writes shadow older entries.
abbrev TapeDict := List (Int × Nat)
def readDict (t : TapeDict) (i : Int) : Nat :=
  match t with
  | [] => 0
  | (j,b)::xs => if i = j then b else readDict xs i

structure PyConfig where
  state : Nat
  head : Int
  tape : TapeDict

def abstractConfig (c : PyConfig) : Configuration :=
  ⟨c.state, c.head, readDict c.tape⟩

def pyStep (δ : Transition) (c : PyConfig) : PyConfig :=
  match δ c.state (readDict c.tape c.head) with
  | none => c
  | some (q,b,d) => ⟨q,c.head+d,(c.head,b)::c.tape⟩

def pyRun (δ : Transition) : Nat → PyConfig → PyConfig
  | 0, c => c
  | n+1, c => pyRun δ n (pyStep δ c)

theorem step_connection (δ : Transition) (c : PyConfig) :
    abstractConfig (pyStep δ c) = Step δ (abstractConfig c) := by
  cases c with
  | mk q h t =>
    cases he : δ q (readDict t h) with
    | none => simp [pyStep, Step, abstractConfig, he]
    | some v =>
      rcases v with ⟨q2, b, d⟩
      simp [pyStep, Step, abstractConfig, he, readDict]; rfl

-- This theorem concerns the dictionary model, not the Python interpreter.
theorem run_connection (δ : Transition) (n : Nat) (c : PyConfig) :
    abstractConfig (pyRun δ n c) = Run δ n (abstractConfig c) := by
  induction n generalizing c with
  | zero => rfl
  | succ n ih =>
    simp only [pyRun, Run, ih, step_connection]

def pyHalt (δ : Transition) (c : PyConfig) : Prop :=
  δ c.state (readDict c.tape c.head) = none

theorem halt_connection (δ : Transition) (c : PyConfig) :
    pyHalt δ c ↔ Halt δ (abstractConfig c) := Iff.rfl

#print axioms step_connection
#print axioms run_connection
#print axioms halt_connection

-- ST Omega: observation-level bridge (not Python interpreter semantics).
def Observe (c : Configuration) (i : Int) : Nat := c.tape i

theorem run_observation (δ : Transition) (n : Nat) (c : PyConfig) (i : Int) :
    readDict (pyRun δ n c).tape i = Observe (Run δ n (abstractConfig c)) i := by
  exact congrArg (fun x : Configuration => x.tape i) (run_connection δ n c)

theorem run_halt_connection (δ : Transition) (n : Nat) (c : PyConfig) :
    pyHalt δ (pyRun δ n c) ↔ Halt δ (Run δ n (abstractConfig c)) := by
  rw [halt_connection, run_connection]

#print axioms run_observation
#print axioms run_halt_connection

-- ST Omega-Sigma: finite input and byte encoding models.
-- These definitions do not formalize the Python parser or interpreter.
abbrev RuleRow := Nat × Nat × Nat × Nat × Int

def lookupRows (rows : List RuleRow) (q b : Nat) : Option (Nat × Nat × Int) :=
  match rows with
  | [] => none
  | (a,x,c,y,d)::rs => if q = a ∧ b = x then some (c,y,d) else lookupRows rs q b

def initialTape : Nat → List Nat → TapeDict
  | _, [] => []
  | i, b::bs => (Int.ofNat i,b)::initialTape (i+1) bs

def inputConfig (q : Nat) (h : Int) (t : List Nat) : PyConfig :=
  ⟨q,h,initialTape 0 t⟩

def runRows (r : List RuleRow) (q : Nat) (h : Int) (t : List Nat) (n : Nat) : PyConfig :=
  pyRun (lookupRows r) n (inputConfig q h t)

theorem rows_connection (r : List RuleRow) (q : Nat) (h : Int) (t : List Nat) (n : Nat) :
    abstractConfig (runRows r q h t n) =
      Run (lookupRows r) n (abstractConfig (inputConfig q h t)) :=
  run_connection _ _ _

-- Sentinel base-256 integer encoding, matching the core's byte order.
def encodeBytes (bs : List UInt8) : Nat :=
  bs.foldl (fun a b => 256*a + b.toNat) 1

def decodeBytes (n k : Nat) : List UInt8 :=
  match k with
  | 0 => []
  | k+1 => decodeBytes (n / 256) k ++ [UInt8.ofNat (n % 256)]

def coreBytes : List UInt8 := G.toUTF8.data.toList

theorem byte_example_roundtrip :
    decodeBytes (encodeBytes [0, 255, 1]) 3 = [0, 255, 1] := by
  decide

#eval (decodeBytes (encodeBytes coreBytes) coreBytes.length == coreBytes)

-- A finite deterministic identity observation; not a Shannon entropy theorem.
def identityObservation (_ : Nat) : String := G

theorem identity_invariant (u v : Nat) : identityObservation u = identityObservation v := rfl

#print axioms rows_connection
#print axioms byte_example_roundtrip
#print axioms identity_invariant


-- ST Omega-H: finite Shannon entropy in bits.
-- Mathlib is required for real logarithms; the embedded core is unchanged.
noncomputable def entropyTerm (p : ℝ) : ℝ := -(p * (Real.log p / Real.log 2))

noncomputable def shannon {α : Type} (s : Finset α) (p : α → ℝ) : ℝ :=
  ∑ x ∈ s, entropyTerm (p x)

theorem entropyTerm_zero : entropyTerm 0 = 0 := by
  simp [entropyTerm]

theorem entropyTerm_one : entropyTerm 1 = 0 := by
  simp [entropyTerm]

def pointMass {α : Type} [DecidableEq α] (a : α) (x : α) : ℝ :=
  if x = a then 1 else 0

theorem pointMass_entropy {α : Type} [DecidableEq α]
    (s : Finset α) (a : α) : shannon s (pointMass a) = 0 := by
  unfold shannon
  apply Finset.sum_eq_zero
  intro x hx
  by_cases h : x = a
  · simp [pointMass, h, entropyTerm_one]
  · simp [pointMass, h, entropyTerm_zero]

-- Arbitrary finite probability distribution on observation indices.
structure FiniteLaw (n : Nat) where
  weight : Fin n → ℝ
  nonneg : ∀ i, 0 ≤ weight i
  total : (∑ i, weight i) = 1

def identityLaw {n : Nat} (w : FiniteLaw n) (x : String) : ℝ :=
  ∑ i : Fin n, if identityObservation i.val = x then w.weight i else 0

theorem identityLaw_pointMass {n : Nat} (w : FiniteLaw n) (x : String) :
    identityLaw w x = pointMass G x := by
  by_cases h : x = G
  · subst x
    simpa [identityLaw, identityObservation, pointMass] using w.total
  · have h' : G ≠ x := Ne.symm h
    simp [identityLaw, identityObservation, pointMass, h, h']

theorem G_identity_entropy {n : Nat} (w : FiniteLaw n) :
    shannon ({G} : Finset String) (identityLaw w) = 0 := by
  have he : identityLaw w = pointMass G := funext (identityLaw_pointMass w)
  rw [he]
  exact pointMass_entropy _ _

#print axioms entropyTerm_zero
#print axioms entropyTerm_one
#print axioms pointMass_entropy
#print axioms identityLaw_pointMass
#print axioms G_identity_entropy


-- ST Omega-Omega-01: general length-indexed byte roundtrip.
theorem decode_foldl_roundtrip (bs : List UInt8) (a : Nat) :
    decodeBytes (bs.foldl (fun x b => 256*x + b.toNat) a) bs.length = bs := by
  induction bs using List.reverseRecOn with
  | nil => rfl
  | append_singleton bs b ih =>
    let v := bs.foldl (fun x b => 256*x + b.toNat) a
    have hb : b.toNat < 256 := b.toNat_lt
    have hd : (256*v + b.toNat) / 256 = v := by omega
    have hm : (256*v + b.toNat) % 256 = b.toNat := by omega
    simp only [List.foldl_append, List.foldl_cons, List.foldl_nil,
      List.length_append, List.length_cons, List.length_nil, Nat.zero_add]
    change decodeBytes (256*v + b.toNat) (bs.length+1) = bs ++ [b]
    rw [decodeBytes, hd, hm]
    rw [show decodeBytes v bs.length = bs from ih]
    simp

theorem encode_decode_general (bs : List UInt8) :
    decodeBytes (encodeBytes bs) bs.length = bs :=
  decode_foldl_roundtrip bs 1

-- Length-tagged encoding is injective; bare integer injectivity is separate.
def taggedEncode (bs : List UInt8) : Nat × Nat := (encodeBytes bs, bs.length)
def taggedDecode (p : Nat × Nat) : List UInt8 := decodeBytes p.1 p.2

theorem tagged_roundtrip (bs : List UInt8) : taggedDecode (taggedEncode bs) = bs :=
  encode_decode_general bs

theorem tagged_injective : Function.Injective taggedEncode := by
  intro x y h
  have he := congrArg taggedDecode h
  simpa only [tagged_roundtrip] using he

#print axioms decode_foldl_roundtrip
#print axioms encode_decode_general
#print axioms tagged_roundtrip
#print axioms tagged_injective

end CosmicLoveOmega
