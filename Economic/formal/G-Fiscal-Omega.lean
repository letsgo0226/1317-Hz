import «G-Production-Omega»

namespace GFiscal

/- Synthetic scenario only. All units are integer USD cents or integer TWD;
   no platform price, fee schedule, FX rate, or legal tax rate is asserted. -/
structure Parameters where
  priceCents : Nat
  fixedFeeCents : Nat
  feeBps : Nat
  refundBps : Nat
  taxBps : Nat
  fxNum : Nat
  fxDen : Nat
  operatingTWD : Nat
  livingTWD : Nat
  reserveTWD : Nat
  deriving DecidableEq, Repr

def ceilDiv (n d : Nat) : Nat := (n+d-1)/d

def gross (p : Parameters) (units : Nat) : Nat := units * p.priceCents

def feePer (p : Parameters) : Nat :=
  min p.priceCents (p.fixedFeeCents + ceilDiv (p.priceCents*p.feeBps) 10000)

def fees (p : Parameters) (units : Nat) : Nat := units * feePer p

def refunds (p : Parameters) (units : Nat) : Nat :=
  ceilDiv (gross p units * p.refundBps) 10000

def netCents (p : Parameters) (units : Nat) : Int :=
  (gross p units : Int) - (fees p units : Int) - (refunds p units : Int)

def converted (p : Parameters) (units : Nat) : Int :=
  netCents p units * (p.fxNum : Int) / (100 * (p.fxDen : Int))

def taxBase (p : Parameters) (units : Nat) : Nat :=
  (converted p units - (p.operatingTWD : Int)).toNat

def estimatedTax (p : Parameters) (units : Nat) : Nat :=
  ceilDiv (taxBase p units * p.taxBps) 10000

def surplus (p : Parameters) (units : Nat) : Int :=
  converted p units - (p.operatingTWD : Int) - (p.livingTWD : Int) -
  (estimatedTax p units : Int) - (p.reserveTWD : Int)

def feasible (p : Parameters) (units : Nat) : Bool := decide (0 ≤ surplus p units)

def breakEven (p : Parameters) (cap : Nat) : Option Nat :=
  GProduction.scan (feasible p) 0 (cap+1)

theorem fee_per_sale_capped (p : Parameters) : feePer p ≤ p.priceCents := by
  exact Nat.min_le_left _ _

theorem fees_never_exceed_gross (p : Parameters) (n : Nat) :
    fees p n ≤ gross p n := by
  exact Nat.mul_le_mul_left n (fee_per_sale_capped p)

theorem no_sales_no_capture (p : Parameters) :
    gross p 0 = 0 ∧ fees p 0 = 0 := by simp [gross,fees]

theorem sufficient_income_iff (p : Parameters) (n : Nat) :
    0 ≤ surplus p n ↔
    (p.operatingTWD : Int) + (p.livingTWD : Int) +
    (estimatedTax p n : Int) + (p.reserveTWD : Int) ≤ converted p n := by
  unfold surplus
  omega

theorem tax_base_when_nonpositive (p : Parameters) (n : Nat)
    (h : converted p n ≤ (p.operatingTWD : Int)) :
    taxBase p n = 0 := by
  unfold taxBase
  omega

theorem negative_net_is_possible (p : Parameters) (n : Nat)
    (h : gross p n < fees p n + refunds p n) : netCents p n < 0 := by
  unfold netCents
  omega

theorem exact_gross_recovery (p : Parameters) (n : Nat) :
    netCents p n + (fees p n : Int) + (refunds p n : Int) = (gross p n : Int) := by
  unfold netCents
  omega

theorem break_even_sound (p : Parameters) (cap k : Nat)
    (h : breakEven p cap = some k) : k ≤ cap ∧ 0 ≤ surplus p k := by
  have hh := GProduction.scan_some_feasible (feasible p) 0 (cap+1) k h
  exact ⟨by omega, by simpa [feasible] using hh.1⟩

theorem break_even_minimal (p : Parameters) (cap k i : Nat)
    (h : breakEven p cap = some k) (hi : i < k) :
    surplus p i < 0 := by
  have hh := GProduction.scan_excludes_earlier (feasible p) 0 (cap+1) k i h
      (by omega) hi
  simpa [feasible] using hh

theorem break_even_none_iff (p : Parameters) (cap : Nat) :
    breakEven p cap = none ↔ ∀ i, i ≤ cap → surplus p i < 0 := by
  unfold breakEven
  rw [GProduction.scan_none_iff_all_infeasible]
  constructor
  · intro h i hi
    have hh := h i (Nat.zero_le _) (by omega)
    simpa [feasible] using hh
  · intro h i _ hi
    have hh := h i (by omega)
    simpa [feasible] using hh

def low : Parameters := ⟨300,30,400,1000,500,29,1,2000,20000,2000⟩
def base : Parameters := ⟨300,30,400,200,500,32,1,1000,20000,2000⟩
def high : Parameters := ⟨300,30,400,0,500,34,1,500,20000,2000⟩

example : feePer base = 42 := by decide
example : gross base 100 = 30000 := by decide
example : fees base 100 = 4200 := by decide
example : refunds base 100 = 600 := by decide
example : netCents base 100 = 25200 := by decide
example : converted base 100 = 8064 := by decide
example : estimatedTax base 100 = 354 := by decide
example : surplus base 100 = -15290 := by decide
example : breakEven base 100 = none := by decide

#print axioms fee_per_sale_capped
#print axioms fees_never_exceed_gross
#print axioms no_sales_no_capture
#print axioms sufficient_income_iff
#print axioms tax_base_when_nonpositive
#print axioms negative_net_is_possible
#print axioms exact_gross_recovery
#print axioms break_even_sound
#print axioms break_even_minimal
#print axioms break_even_none_iff

end GFiscal
