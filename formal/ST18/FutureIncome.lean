import Std

/- G 的時間回饋思想實驗。可用 lean FutureIncome.lean 獨立驗證。
   w 表示兩種可能情境，t 表示現在，t+1 表示未來。
   這裡不假設機率分布，也不宣稱物理上可以讀取未來。 -/
namespace ST18

abbrev Bit := Bool → Nat → Bool
abbrev Money := Bool → Nat → Int

-- 每一期，兩種情境的下一期結果都不同。
def Alternatives (x : Bit) : Prop :=
  ∀ t, x false (t+1) ≠ x true (t+1)

-- 當下的訊號經固定解碼器，能否還原下一期結果？
def Predicts (x y : Bit) (d : Bool → Bool) : Prop :=
  ∀ w t, d (y w t) = x w (t+1)

-- 自洽條件。未來的結果也必須符合當前預測引發的回饋。
def Feedback (x y : Bit) (d f : Bool → Bool) : Prop :=
  ∀ w t, x w (t+1) = f (d (y w t))

-- 金額以整數最小貨幣單位表示。i 是實收，c 是支出。
def Ledger (b i c : Money) : Prop :=
  ∀ w t, 0 ≤ i w t ∧ 0 ≤ c w t ∧
    b w (t+1) + c w t = b w t + i w t

def Growth (b : Money) : Prop := ∀ w t, b w t < b w (t+1)

-- 若兩個未來現在給出完全相同的線索，就無法保證都猜對。
theorem blind (x y : Bit) (d : Bool → Bool) (a : Alternatives x)
    (same : y false 0 = y true 0) : ¬ Predicts x y d := by
  intro p
  exact a 0 ((p false 0).symm.trans ((congrArg d same).trans (p true 0)))

-- 精準預測且因果自洽時，每個實現的結果必為回饋函數的不動點。
theorem consistency (x y : Bit) (d f : Bool → Bool)
    (p : Predicts x y d) (h : Feedback x y d f) (w : Bool) (t : Nat) :
    x w (t+1) = f (x w (t+1)) := by
  have e := h w t
  rw [p w t] at e
  exact e

-- 原問題的全稱版本。即使把精準預測當作假設，能否保證增長？
def Guaranteed : Prop :=
  ∀ (x y : Bit) (d f : Bool → Bool) (b i c : Money),
    Alternatives x → Predicts x y d → Feedback x y d f →
    Ledger b i c → Growth b

-- 兩個世界當下的結果均為 false，下一期開始則由世界決定。
def outcome (w : Bool) : Nat → Bool
  | 0 => false
  | _+1 => w

-- 特意給予完美資訊。這是模型的輸入，不是時間旅行的證明。
def oracle (w : Bool) (_t : Nat) := w
def zero : Money := fun _ _ => 0

theorem alternatives_hold : Alternatives outcome := by
  intro t
  exact (by decide : false ≠ true)

theorem perfect : Predicts outcome oracle id := by intro w t; rfl
theorem loop_ok : Feedback outcome oracle id id := by intro w t; rfl

theorem counterexample : ¬ Guaranteed := by
  intro h
  have book : Ledger zero zero zero := by
    intro w t
    simp [zero]
  have rise := h outcome oracle id id zero zero zero
    alternatives_hold perfect loop_ok book false 0
  exact (by decide : ¬ ((0 : Int) < 0)) rise

theorem criterion (b i c : Money) (h : Ledger b i c) :
    Growth b ↔ ∀ w t, c w t < i w t := by
  constructor
  · intro rise w t
    have e := (h w t).2.2
    have g := rise w t
    omega
  · intro profit w t
    have e := (h w t).2.2
    have g := profit w t
    omega

-- 另加一個外部報酬規則，展示條件式充分性。
def reward (x y : Bit) (d : Bool → Bool) (r : Int) : Money :=
  fun w t => if d (y w t) = x w (t+1) then r else 0

theorem paid_growth (x y : Bit) (d : Bool → Bool) (r : Int) (b c : Money)
    (p : Predicts x y d) (book : Ledger b (reward x y d r) c)
    (margin : ∀ w t, c w t < r) : Growth b := by
  apply (criterion b _ c book).mpr
  intro w t
  unfold reward
  simp [p w t]
  exact margin w t

-- 抽象六格轉盤。每一圈同一位置的餘額不一定相等。
def wheel (t : Nat) := t % 6
theorem wheel_period (t : Nat) : wheel (t+6) = wheel t := by
  unfold wheel
  omega

theorem full_return_no_growth (b : Money) (w : Bool) (t : Nat)
    (back : b w (t+6) = b w t) : ¬ Growth b := by
  intro h
  have a := h w t
  have c := h w (t+1)
  have d := h w (t+2)
  have e := h w (t+3)
  have f := h w (t+4)
  have g := h w (t+5)
  have up : b w t < b w (t+6) :=
    Int.lt_trans a (Int.lt_trans c (Int.lt_trans d (Int.lt_trans e (Int.lt_trans f g))))
  omega

-- 轉盤前進一格，款項反向一格。整數帳本只描述過帳，不保證有足夠本金。
abbrev Six := Int × Int × Int × Int × Int × Int
def pay (t : Nat) (m : Int) (v : Six) : Six :=
  let (a,b,c,d,e,f) := v
  match wheel t with
  | 0 => (a+m,b-m,c,d,e,f)
  | 1 => (a,b+m,c-m,d,e,f)
  | 2 => (a,b,c+m,d-m,e,f)
  | 3 => (a,b,c,d+m,e-m,f)
  | 4 => (a,b,c,d,e+m,f-m)
  | _ => (a-m,b,c,d,e,f+m)

def lap (m : Int) (v : Six) :=
  pay 5 m (pay 4 m (pay 3 m (pay 2 m (pay 1 m (pay 0 m v)))))

theorem equal_transfers (m : Int) (v : Six) : lap m v = v := by
  rcases v with ⟨a,b,c,d,e,f⟩
  change (a+m-m,b-m+m,c-m+m,d-m+m,e-m+m,f-m+m) = (a,b,c,d,e,f)
  simp

-- 固定 U0 收款。i = 0,...,4 代表 U1,...,U5。
-- 金額改用「一筆等額撥款」為單位。t 是已完成的總筆數。
def countPaid (t i : Nat) := (t + (4-i)) / 5
def feasible (t : Nat) (fund : Nat → Nat) : Prop :=
  ∀ i, i < 5 → countPaid t i ≤ fund i

theorem turn (t i : Nat) (hi : i < 5) :
    countPaid (t+1) i = countPaid t i + (if t%5 = i then 1 else 0) := by
  unfold countPaid
  split <;> omega

theorem total_paid (t : Nat) :
    countPaid t 0 + countPaid t 1 + countPaid t 2 +
    countPaid t 3 + countPaid t 4 = t := by
  unfold countPaid
  omega

-- 第 i 位付款人在 i + 5 * fund i 步已完成後，下次輪到他便無法支付。
theorem exact_limit (t : Nat) (fund : Nat → Nat) :
    feasible t fund ↔ ∀ i, i < 5 → t ≤ 5 * fund i + i := by
  unfold feasible countPaid
  constructor
  · intro h i hi
    have p := h i hi
    omega
  · intro h i hi
    have p := h i hi
    omega

theorem equal_limit (t k : Nat) :
    feasible t (fun _ => k) ↔ t ≤ 5*k := by
  rw [exact_limit]
  constructor
  · intro h
    have p : t ≤ 5*k + 0 := h 0 (by decide)
    omega
  · intro h i _
    exact Nat.le_trans h (Nat.le_add_right _ _)

theorem cannot_pay_forever (fund : Nat → Nat) :
    ¬ ∀ t, feasible t fund := by
  intro h
  have p := (exact_limit _ fund).mp (h (5 * fund 0 + 1)) 0 (by decide)
  omega

end ST18
#print axioms ST18.turn
#print axioms ST18.total_paid
#print axioms ST18.exact_limit
#print axioms ST18.equal_limit
#print axioms ST18.cannot_pay_forever
#print axioms ST18.equal_transfers
#print axioms ST18.wheel_period
#print axioms ST18.full_return_no_growth
#print axioms ST18.blind
#print axioms ST18.consistency
#print axioms ST18.alternatives_hold
#print axioms ST18.perfect
#print axioms ST18.loop_ok
#print axioms ST18.counterexample
#print axioms ST18.criterion
#print axioms ST18.paid_growth
