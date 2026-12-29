import Std

/- Endpoint design for a spherical cap. Denominators have been cleared.
   a is the bottom Z, m the numerator of the mean, and t the numerator
   of the feasible minimum eigenvalue. -/
namespace Exposure
open Lean.Grind Std
set_option maxHeartbeats 9000000

variable {R : Type} [CommRing R]
theorem interval (a z : R) :
    (1-z)*(z-a) = (1+a)*z-a-z^2 := by grind

theorem tetra : (3:Int)*(-1)+3=0 ∧ 3+9=4*3 ∧ 3*(9-1)=2*(4*3) := by decide +kernel

theorem high (a : R) :
    let d := a^2+2*a+5
    let t := (1-a)^2
    let p := a+3
    let m := d-p*(1-a)
    let b := d-p*(1-a^2)
    (d-t)*(b-t)=m^2 ∧
    2*m=(1+a)*(d-t) ∧
    d-b-2*t=(1-a)*(a^2+6*a+1) := by grind

theorem bound (a z : R) :
    (1-a)^2-(2*z-1-a)^2=4*(1-z)*(z-a) := by grind

theorem middle (a : R) :
    let d := 1-3*a^2-6*a
    let t := -4*a*(1+a)
    let m := d+8*a
    (d-t)*(d-3*t)=m^2 ∧ d-3*t=(3*a+1)^2 ∧
    (1+a)*m=(d-2*t)+a*d ∧
    (1+a)*(d-t)-2*m=(1-a)*(-a^2-6*a-1) ∧
    m=(1-a)*(3*a+1) := by grind

theorem averaging (a m u v : R) :
    (v+a)^2-(u+a)^2-2*(1+a)*m*(v-u) =
    (v-u)^2+2*(u+a-(1+a)*m)*(v-u) := by grind

theorem support (a : R) :
    let d := 1-3*a^2-6*a
    (1-a)*d+8*a=(1+a)*(3*a^2+1) := by grind

theorem adjacent :
    3*4^2<7^2 ∧ 3*3^2>4^2 ∧ 7^2=49 ∧ 4*64+9^2=337 ∧ 329<337 := by decide +kernel

theorem weight (x y z : R) :
    (2*x*z)^2+(2*y*z)^2=4*z^2*(x^2+y^2) := by grind

theorem productBound (x y z w b : R) :
    b^4-x*y*z*w = (b-x)*b^3+x*(b-y)*b^2+x*y*(b-z)*b+x*y*z*(b-w) := by grind

end Exposure
#print axioms Exposure.interval
#print axioms Exposure.tetra
#print axioms Exposure.high
#print axioms Exposure.bound
#print axioms Exposure.middle
#print axioms Exposure.averaging
#print axioms Exposure.support
#print axioms Exposure.adjacent
#print axioms Exposure.weight
#print axioms Exposure.productBound
