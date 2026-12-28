import Std
namespace InfinityEconomic
theorem internal_transfer_conserves (a b t:Int) : (a-t)+(b+t)=a+b := by omega
theorem net_growth_iff (b income cost:Int) : b+income-cost>b ↔ income>cost := by omega
theorem no_receipt_no_gain (b cost:Int) (h:0≤cost) : b+0-cost≤b := by omega
def balance (b r:Int) (n:Nat):Int := b+(n:Int)*r
theorem constant_rate_given_nonzero (b r:Int) (n:Nat) :
    balance b r (n+1)=balance b r n+r := by
  unfold balance
  simp [Int.add_mul]
  omega
def credit (receipt:Bool) (amount:Nat):Nat := if receipt then amount else 0
theorem no_evidence_no_credit (a:Nat) : credit false a=0 := rfl
theorem same_prediction_different_credit (a:Nat) (h:0<a) : credit true a≠credit false a := by simp [credit];omega
#print axioms internal_transfer_conserves
#print axioms net_growth_iff
#print axioms no_receipt_no_gain
#print axioms constant_rate_given_nonzero
#print axioms no_evidence_no_credit
#print axioms same_prediction_different_credit
end InfinityEconomic
