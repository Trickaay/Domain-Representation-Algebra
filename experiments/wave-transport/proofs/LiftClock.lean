import Std

/- Rational clock arithmetic. A signed carrier and projective return
   have different observations. Phase errors here are measured in turns. -/
namespace LiftClock
open Lean.Grind Std
variable {R : Type} [CommRing R]

def gap (i n : Nat) := min (i%n) (n-i%n)

def paired (n i j k : Nat) := max (gap (i*k) n) (gap (j*k) n)

theorem ideal : (List.range 16).all
    (fun i => decide (4 ≤ paired 17 1 4 (i+1))) = true ∧
    paired 17 1 4 1=4 := by decide +kernel

theorem allPoints (i j : Fin 17) (neq : i≠j) :
    4 ≤ paired 17 1 4 (i.val+17-j.val) := by
  have h : ∀ t : Fin 34, t.val ≠ 0 → t.val ≠ 17 → 4 ≤ paired 17 1 4 t.val := by
    decide +kernel
  have ne : i.val ≠ j.val := fun he => neq (Fin.ext he)
  exact h ⟨i.val+17-j.val,by omega⟩ (by simp only; omega) (by simp only; omega)

theorem packed (p q : Nat) (h : 4*q < 17*p) (hq : 0<q) :
    5*p > q ∧ 4*q < 17*p := by omega

theorem short : (List.range 16).all
    (fun i => decide (4 ≤ paired 20 5 4 (i+1))) = true ∧
    paired 20 5 4 4=4 ∧ paired 6 2 1 6=0 := by decide +kernel

theorem budget (err n : Nat) (h : 17*err<2*n) :
    2*(17*err)<4*n := by omega

theorem overlap (c s a b : R) :
    (a*c-b*s)^2+(a*s+b*c)^2=(a^2+b^2)*(c^2+s^2) := by grind

theorem projected (a b : R) :
    (-a)*(-b)=a*b ∧ (-a)*b= -(a*b) := by grind

-- Wronskian identity in the positive and negative sectors.
theorem radial (a b c d u v : R) :
    (a+u*c)*(v*d)-(v*c)*(b+u*d)=v*(a*d-c*b) := by grind

theorem mirrored (a b c d u v : R) :
    (a+u*c)^2+(v*c)^2+(b+u*d)^2+(v*d)^2 =
    (a+u*c)^2+((-v)*c)^2+(b+u*d)^2+((-v)*d)^2 := by grind

theorem inside :
    (6*256-8)^2 > 0 ∧ 2*128*256*64 < 3*(6*256-8)^2 ∧
    6*6*2>9 ∧ 7*256>8 := by decide +kernel

theorem ellipse (n : R) :
    15+2*(5-2*n)=25-4*n := by grind

theorem separated :
    [25,21,17,13].Nodup ∧ (List.range 4).all
      (fun j => decide (13 ≤ 25-4*j)) = true := by decide +kernel

end LiftClock
#print axioms LiftClock.ideal
#print axioms LiftClock.allPoints
#print axioms LiftClock.packed
#print axioms LiftClock.short
#print axioms LiftClock.budget
#print axioms LiftClock.overlap
#print axioms LiftClock.projected
#print axioms LiftClock.radial
#print axioms LiftClock.mirrored
#print axioms LiftClock.inside
#print axioms LiftClock.ellipse
#print axioms LiftClock.separated
