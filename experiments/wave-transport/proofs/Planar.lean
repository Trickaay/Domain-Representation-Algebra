import Std
import Bridge

/- Algebra over ordered pairs of resolved modes. Neither a field's
   physical interpretation nor a measured energy is assumed here. -/
namespace Planar
open Lean.Grind Std
set_option maxHeartbeats 4500000
abbrev Sym (R : Type) := R × R × R

section
variable {R : Type} [CommRing R]
def tr (d : Sym R) := d.1+d.2.2
def x (d : Sym R) := d.1-d.2.2
def y (d : Sym R) := 2*d.2.1
def det (d : Sym R) := d.1*d.2.2-d.2.1*d.2.1
def flip (d : Sym R) : Sym R := (-d.1,-d.2.1,-d.2.2)

def turn (a b : R) (d : Sym R) : Sym R :=
  (a*a*d.1 - 2*a*b*d.2.1 + b*b*d.2.2,
   a*b*(d.1-d.2.2)+(a*a-b*b)*d.2.1,
   b*b*d.1 + 2*a*b*d.2.1 + a*a*d.2.2)

theorem scalarAxisSkew (v : Bridge.V R) :
    let m := Bridge.lift v
    m.1+m.2.2.2 = 2*v.1 ∧ m.1-m.2.2.2 = 2*v.2.1 ∧
    m.2.1+m.2.2.1=2*v.2.2.1 ∧ m.2.2.1-m.2.1=2*v.2.2.2 := by
  simp only [Bridge.lift]
  grind

theorem contrast (d : Sym R) : 4*det d = tr d*tr d-x d*x d-y d*y d := by
  simp only [det,tr,x,y]
  grind

theorem doubleAngle (d : Sym R) (a b : R) :
    tr (turn a b d) = (a*a+b*b)*tr d ∧
    x (turn a b d) = (a*a-b*b)*x d - 2*a*b*y d ∧
    y (turn a b d) = 2*a*b*x d + (a*a-b*b)*y d := by
  simp only [tr,turn,x,y]
  grind

theorem quarter (d : Sym R) :
    tr (turn 0 1 d)=tr d ∧ x (turn 0 1 d)= -x d ∧ y (turn 0 1 d)= -y d := by
  simp only [tr,turn,x,y]
  grind

theorem half (d : Sym R) : turn (-1) 0 d=d := by
  simp only [turn,Prod.ext_iff]
  grind

theorem area (d : Sym R) (a b : R) :
    det (turn a b d) = (a*a+b*b)^2*det d := by
  simp only [det,turn]
  grind

theorem invariant (d : Sym R) (a b : R) (unit : a*a+b*b=1) :
    det (turn a b d) = det d := by
  rw [area,unit]
  grind

theorem exchange (d : Sym R) :
    tr (flip d)= -tr d ∧ x (flip d)= -x d ∧ y (flip d)= -y d ∧ det (flip d)=det d := by
  simp only [tr,x,y,det,flip]
  grind

-- The 45 degree channel is doubled to avoid division.
def read (d : Sym R) := (d.1,d.2.2,tr d + y d)
theorem decision (d : Sym R) :
    let r := read d
    4*det d = 4*r.1*r.2.1-(r.2.2-r.1-r.2.1)^2 := by
  simp only [read,det,tr,y]
  grind

theorem recover (d : Sym R) (h : R) (two : 2*h=1) :
    let r := read d
    (r.1,h*(r.2.2-r.1-r.2.1),r.2.1) = d := by
  have := congrArg (fun v => v*d.2.1) two
  simp only [read,tr,y,Prod.ext_iff]
  grind

-- Real and imaginary parts of two phasors at an observation point.
theorem flux (a b c d : R) :
    (a+c)*(a-c)+(b+d)*(b-d)=a*a+b*b-(c*c+d*d) := by grind

theorem signedPickup (a b c d u v : R) :
    (a+c)*((a-c)*v+(b+d)*u)-(b+d)*((a+c)*u-(b-d)*v)
       = v*(a*a+b*b-(c*c+d*d)) := by grind

theorem conjugateSwap (a b c d u v : R) :
    ((a+c)*u-(b-d)*v)^2+((a-c)*v+(b+d)*u)^2 =
    ((c+a)*u-(-d-(-b))*v)^2+((c-a)*v+(-d+(-b))*u)^2 := by grind

theorem circular (a b : R) : a*a+b*b=a*a+(-b)*(-b) := by grind

end

def physical (d : Sym Int) : Prop :=
  0 ≤ 32+d.1 ∧ 0 ≤ 32-d.1 ∧ 0 ≤ 8+d.2.2 ∧ 0 ≤ 8-d.2.2 ∧
  0 ≤ (32+d.1)*(8+d.2.2)-d.2.1^2 ∧ 0 ≤ (32-d.1)*(8-d.2.2)-d.2.1^2
def first : Sym Int := (1,0,3)
def second : Sym Int := (-4,0,8)
def hidden : Sym Int := (2,4,2)
def quiet : Sym Int := (2,0,2)

theorem possible : physical first ∧ physical second ∧ physical hidden ∧ physical quiet := by
  unfold physical
  decide +kernel

theorem sameSignTest :
    tr first = tr second ∧ tr first*x first < 0 ∧ tr second*x second < 0 ∧
    0 < det first ∧ det second < 0 := by decide +kernel

theorem missingDiagonal :
    (read hidden).1=(read quiet).1 ∧ (read hidden).2.1=(read quiet).2.1 ∧
    (read hidden).2.2≠(read quiet).2.2 ∧ det hidden<0 ∧ 0<det quiet := by decide +kernel

theorem balanced : tr ((-1,0,1) : Sym Int)=0 ∧ det ((-1,0,1) : Sym Int)<0 ∧
    det ((0,0,0) : Sym Int)=0 := by decide +kernel

end Planar

#print axioms Planar.scalarAxisSkew
#print axioms Planar.contrast
#print axioms Planar.doubleAngle
#print axioms Planar.quarter
#print axioms Planar.half
#print axioms Planar.area
#print axioms Planar.invariant
#print axioms Planar.exchange
#print axioms Planar.decision
#print axioms Planar.recover
#print axioms Planar.flux
#print axioms Planar.signedPickup
#print axioms Planar.conjugateSwap
#print axioms Planar.circular
#print axioms Planar.possible
#print axioms Planar.sameSignTest
#print axioms Planar.missingDiagonal
#print axioms Planar.balanced
