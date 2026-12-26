import Std

namespace GEmbodiment
def representable (h : Int) : Prop := -128 ≤ h ∧ h ≤ 127
def physical (h : Int) : Int := h + 128
def logical (a : Int) : Int := a - 128

theorem offset_inverse (h : Int) : logical (physical h) = h := by
  unfold logical physical
  omega

theorem offset_inverse' (a : Int) : physical (logical a) = a := by
  unfold logical physical
  omega

theorem offset_bounds (h : Int) :
    representable h ↔ 0 ≤ physical h ∧ physical h ≤ 255 := by
  unfold representable physical
  omega

theorem offset_move (h d : Int) :
    physical (h + d) = physical h + d := by
  unfold physical
  omega

abbrev Tape := Int → Option Nat
def read (t : Tape) (h : Int) : Nat := (t h).getD 0
def write (t : Tape) (h : Int) (v : Nat) : Tape :=
  fun i => if i = h then some v else t i

def project (t : Tape) : Tape := fun a => t (logical a)

theorem read_projection (t : Tape) (h : Int) :
    read (project t) (physical h) = read t h := by
  simp [read, project, offset_inverse]

theorem write_projection (t : Tape) (h : Int) (v : Nat) :
    project (write t h v) = write (project t) (physical h) v := by
  funext a
  have eq : logical a = h ↔ a = physical h := by
    unfold logical physical
    omega
  simp [project, write, eq]

theorem explicit_zero_present (t : Tape) (h : Int) :
    write t h 0 h = some 0 := by simp [write]

theorem distinct_cell_unchanged (t : Tape) (h j : Int) (v : Nat) (hne : j ≠ h) :
    write t h v j = t j := by simp [write, hne]

theorem budget_decreases (n : Nat) (hp : 0 < n) : n - 1 < n := by omega

theorem left_boundary_excluded :
    ¬ representable ((-128 : Int) - 1) := by
  unfold representable
  omega

theorem right_boundary_excluded :
    ¬ representable ((127 : Int) + 1) := by
  unfold representable
  omega

#print axioms offset_inverse
#print axioms offset_inverse'
#print axioms offset_bounds
#print axioms offset_move
#print axioms read_projection
#print axioms write_projection
#print axioms explicit_zero_present
#print axioms distinct_cell_unchanged
#print axioms budget_decreases
#print axioms left_boundary_excluded
#print axioms right_boundary_excluded
end GEmbodiment
