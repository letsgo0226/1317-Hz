import Mathlib
open Filter Topology
noncomputable section
namespace GOntologyST11

abbrev V := ℂ × ℂ
def obs (x : V) := x.2
def pair (x y : V) := star x.1 * y.1 + star x.2 * y.2
def diag (a b : ℂ) (x : V) : V := (a*x.1,b*x.2)

theorem hidden : ∃ x : V, x ≠ 0 ∧ obs x = 0 := by
  exact ⟨(1,0), by simp, rfl⟩

theorem symmetric (a b : ℝ) (x y : V) :
    pair (diag a b x) y = pair x (diag a b y) := by
  simp [pair, diag, star_mul, mul_assoc]

theorem modes (a b : ℂ) :
    diag a b (1,0) = (a,0) ∧ diag a b (0,1) = (0,b) := by
  simp [diag]

theorem reversible (a b : ℂ) (ha : star a * a = 1) (hb : star b * b = 1)
    (x : V) : diag (star a) (star b) (diag a b x) = x := by
  change (star a * (a * x.1), star b * (b * x.2)) = x
  rw [← mul_assoc, ← mul_assoc, ha, hb, one_mul, one_mul]

theorem unitary_pair (a b : ℂ) (ha : star a * a = 1) (hb : star b * b = 1)
    (x y : V) : pair (diag a b x) (diag a b y) = pair x y := by
  unfold pair diag
  simp only [star_mul]
  calc
    _ = star x.1 * (star a * a) * y.1 + star x.2 * (star b * b) * y.2 := by ring
    _ = _ := by rw [ha,hb]; ring

theorem compression {X Y : Type} (p : X → Y) (d : Y → X)
    (h : ∀ x, d (p x) = x) : Function.Injective p := by
  intro x y e
  exact (h x).symm.trans ((congrArg d e).trans (h y))

theorem lost : ¬ Function.Injective obs := by
  obtain ⟨x,hx,e⟩ := hidden
  exact fun h => hx (h (show obs x = obs 0 from e))

theorem recover (a : ℕ → ℂ) (n : ℕ) :
    PowerSeries.coeff n (PowerSeries.mk a) = a n := by simp

theorem abel_loss (c : ℝ) :
    Tendsto (fun r : ℝ => (1-r)*(1/(1-r)+c)) (𝓝[<] (1:ℝ)) (𝓝 1) := by
  have hc : Continuous (fun r : ℝ => 1+(1-r)*c) := by fun_prop
  have ht := (hc.tendsto 1).mono_left (nhdsWithin_le_nhds (s := Set.Iio (1:ℝ)))
  simp only [sub_self,zero_mul,add_zero] at ht
  apply ht.congr'
  filter_upwards [self_mem_nhdsWithin] with r hr
  have hd : 1-r ≠ 0 := ne_of_gt (sub_pos.mpr (show r < 1 from hr))
  rw [mul_add, mul_one_div, div_self hd]

theorem cycle {X : Type} (w : ℕ → X) (v : X → ℝ) (N : ℕ)
    (pos : 0 < N) (back : w N = w 0) :
    ¬ StrictMono (fun n => v (w n)) := by
  intro h
  have e : v (w 0) < v (w N) := h pos
  rw [back] at e
  exact lt_irrefl _ e

theorem ledger (b b' i c t : ℝ) (h : b' + c + t = b + i + t) :
    b < b' ↔ c < i := by constructor <;> intro h₁ <;> linarith

def kelly (p : ℝ) := max 0 (2*p-1)
theorem fair : kelly (1/2) = 0 := by norm_num [kelly]

theorem empty (f x : ℝ) : (0:ℝ)*(1+f*x) = 0 := zero_mul _

theorem roundtrip (b t f x : ℝ) :
    (b+t)*(1+f*x)-t = b + (b+t)*f*x := by ring

theorem downside (b t f : ℝ) (hb : 0 < b+t) (hf : 0 < f) :
    (b+t)*(1-f)-t < b := by nlinarith [mul_pos hb hf]

theorem self_finance (s m : ℝ) (h : s = m*s) (hn : m ≠ 1) : s = 0 := by
  have e : (m-1)*s = 0 := by linarith
  exact (mul_eq_zero.mp e).resolve_left (sub_ne_zero.mpr hn)

end GOntologyST11
#print axioms GOntologyST11.hidden
#print axioms GOntologyST11.symmetric
#print axioms GOntologyST11.modes
#print axioms GOntologyST11.reversible
#print axioms GOntologyST11.unitary_pair
#print axioms GOntologyST11.compression
#print axioms GOntologyST11.lost
#print axioms GOntologyST11.recover
#print axioms GOntologyST11.abel_loss
#print axioms GOntologyST11.cycle
#print axioms GOntologyST11.ledger
#print axioms GOntologyST11.fair
#print axioms GOntologyST11.empty
#print axioms GOntologyST11.roundtrip
#print axioms GOntologyST11.downside
#print axioms GOntologyST11.self_finance
