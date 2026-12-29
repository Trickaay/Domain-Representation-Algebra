import Std

/- The square roots used by the real construction enter as explicit data.
   Test a pair tensor on two arbitrary linear forms u and v. -/
namespace Corners
open Lean.Grind Std
set_option maxHeartbeats 3500000
attribute [local instance] Semiring.natCast Ring.intCast

structure Linear (R : Type) where
  n : R
  x : R
  y : R
  z : R

variable {R : Type} [Field R]

def atRay (u : Linear R) (x y z : R) : R := u.n+u.x*x+u.y*y+u.z*z

def law (u v : Linear R) (a b c : R) : R :=
  u.n*v.n-a*(u.x*v.x+u.y*v.y)+b*(u.n*v.z+u.z*v.n)+c*u.z*v.z

def joint (u v : Linear R) (x y z : R) :=
  atRay u x y z * atRay v (-x) (-y) z

def four (u v : Linear R) (r t : R) :=
  joint u v r r t + joint u v (-r) r t + joint u v r (-r) t + joint u v (-r) (-r) t

theorem fair (u v : Linear R) (r t : R) :
    four u v r t = 4*law u v (r^2) t (t^2) := by
  unfold four joint atRay law
  grind

theorem corners (u v : Linear R) (r t bias a b c : R)
    (x : r^2=a) (z : t^2=c) (mean : t*bias=b) :
    (1+bias)*four u v r t + (1-bias)*four u v r (-t) = 8*law u v a b c := by
  rw [fair, fair]
  unfold law
  grind

section
variable [LE R]
theorem validCorners (r t a c : R) (x : r^2=a) (z : t^2=c) (bound : 2*a+c ≤ 1) :
    ∀ i j k : R, i^2=1 → j^2=1 → k^2=1 → (i*r)^2+(j*r)^2+(k*t)^2 ≤ 1 := by
  intro i j k hi hj hk
  grind

variable [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]
theorem tiltedWeights {b t d : R} (ht : 0 < t) (hb : b^2 ≤ t^2) (ratio : t*d=b) :
    0 ≤ 1+d ∧ 0 ≤ 1-d ∧ (1+d)+(1-d)=2 := by
  have h : 0 ≤ t+b := by
    apply Classical.byContradiction
    intro bad
    have := OrderedRing.mul_pos (show 0 < -(t+b) by grind) (show 0 < t-b by grind)
    grind
  have k : 0 ≤ t-b := by
    apply Classical.byContradiction
    intro bad
    have := OrderedRing.mul_pos (show 0 < -(t-b) by grind) (show 0 < t+b by grind)
    grind
  have p : 0 ≤ 1+d := by
    apply Classical.byContradiction
    intro bad
    have := OrderedRing.mul_pos ht (show 0 < -(1+d) by grind)
    grind
  have m : 0 ≤ 1-d := by
    apply Classical.byContradiction
    intro bad
    have := OrderedRing.mul_pos ht (show 0 < -(1-d) by grind)
    grind
  grind

/-- Shorter vectors are means of physically pure antipodes. -/
theorem antipodes (u : Linear R) (x y z t : R)
    (ray : x^2+y^2+z^2=1) (lo : 0 ≤ t) (hi : t ≤ 1) :
    0 ≤ 1+t ∧ 0 ≤ 1-t ∧ (t*x)^2+(t*y)^2+(t*z)^2=t^2 ∧
      (1+t)*atRay u x y z + (1-t)*atRay u (-x) (-y) (-z) =
      2*atRay u (t*x) (t*y) (t*z) := by
  have h := congrArg (fun a => t^2*a) ray
  simp only [atRay] at *
  grind

end

/-- Inverse local change on N,Z has rows (p,q),(r,t).
    In the transverse plane it has complex multiplier u+i v. -/
theorem pulled (p q r t u v : R) (x y : Linear R) :
    let s := p^2+q^2
    let b := p*r+q*t
    let c := r^2+t^2
    let a := u^2+v^2
    (p*x.n+r*x.z)*(p*y.n+r*y.z)+(q*x.n+t*x.z)*(q*y.n+t*y.z)
    - (u*x.x+v*x.y)*(u*y.x+v*y.y)-(-v*x.x+u*x.y)*(-v*y.x+u*y.y)
      = s*x.n*y.n-a*(x.x*y.x+x.y*y.y)+b*(x.n*y.z+x.z*y.n)+c*x.z*y.z := by
  grind

theorem minor (p q r t : R) :
    (p^2+q^2)*(r^2+t^2)-(p*r+q*t)^2=(p*t-q*r)^2 := by grind

end Corners

#print axioms Corners.fair
#print axioms Corners.corners
#print axioms Corners.validCorners
#print axioms Corners.tiltedWeights
#print axioms Corners.antipodes
#print axioms Corners.pulled
#print axioms Corners.minor
