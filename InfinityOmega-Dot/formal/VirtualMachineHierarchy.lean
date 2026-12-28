import Std
namespace InfinityVM
structure VM where
  core : List Nat
  label : Int
  memory : Nat
  budget : Nat
  deriving DecidableEq
def step (v:VM) (data:Nat) : VM :=
  if v.budget=0 then v else {v with memory:=data,budget:=v.budget-1}
theorem step_keeps_core (v:VM) (data:Nat) : (step v data).core=v.core := by simp [step];split <;> rfl
theorem step_keeps_label (v:VM) (data:Nat) : (step v data).label=v.label := by simp [step];split <;> rfl
theorem halted_no_work (v:VM) (data:Nat) (h:v.budget=0) : step v data=v := by simp [step,h]
theorem fork_preserves_core (v:VM) (l:Int) : ({v with label:=l}:VM).core=v.core := rfl
theorem shared_core_distinct_mem : ∃ a b:VM,a.core=b.core ∧ a.memory≠b.memory := by
  exact ⟨⟨[1],-1,0,1⟩,⟨[1],1,1,1⟩,rfl,by decide⟩
#print axioms step_keeps_core
#print axioms step_keeps_label
#print axioms halted_no_work
#print axioms fork_preserves_core
#print axioms shared_core_distinct_mem
end InfinityVM
