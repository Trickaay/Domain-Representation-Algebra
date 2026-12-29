import Std
namespace Depth
open Lean.Grind Std
set_option maxHeartbeats 10000000

-- Homogenized j! times C_j^(l+1)(p/q). Arguments are integers.
def c (l p q : Int) : Nat → Int
  | 0 => 1
  | 1 => 2*(l+1)*p
  | n+2 => 2*(l+n+2)*p*c l p q (n+1) -
           (n+1:Int)*(n+2*l+2)*q^2*c l p q n

def live (p q : Int) (l : Nat) :=
  (l == 0 || p^2 != q^2) && c l p q (8-l) != 0

def rank (p q : Int) :=
  (((List.range 9).filter (live p q)).map fun l => 2*l+1).sum

theorem slots : ((List.range 9).map (fun j => 2*j+1)).sum = 81 := by decide +kernel
theorem equator : rank 0 1=45 ∧ rank 1 1=1 ∧ rank (-1) 1=1 := by decide +kernel
theorem lost : rank 1 4=68 ∧ c 6 1 4 2=0 ∧ rank 1 2=80 ∧ c 0 1 2 8=0 := by
  decide +kernel
theorem full : rank 3 4=81 ∧ rank 4 7=81 ∧ rank (-4) 7=81 := by decide +kernel
theorem mirror : (List.range 9).all (fun i => (List.range 9).all (fun l =>
    c l (-(i:Int)) 9 (8-l) == (-1:Int)^l * c l i 9 (8-l))) = true := by decide +kernel

def clocks (u v : Nat) := (u,(9+u-v)%9)
theorem distinct : ((List.range 81).map (fun j => clocks (j/9) (j%9))).Nodup := by
  decide +kernel
theorem cost : 2*35-1=69 ∧ 2*27-1+13=66 ∧ 66+15=81 ∧ 3*13=39 := by decide +kernel

variable {R : Type} [CommRing R]
theorem pole (r a : R) :
    let d := 3+r^2
    (3*a)*d^2 - (6*a*r)*d*r = 3*a*d*(3-r^2) := by grind

theorem curvature (r a : R) :
    let d := 3+r^2
    (18*a*(r^2-1))*(-6*a)*d^3 = 108*a^2*(1-r^2)*d^3 ∧
    (-a)^2*(1-r^2)=a^2*(1-r^2) := by grind

theorem coherent (w x y z : R) :
    (w*w+z*z+x*x+y*y)^2=(w*w+z*z-x*x-y*y)^2+
    (2*(w*x+z*y))^2+(2*(w*y-z*x))^2 := by grind

theorem exposed (w x y z : R) (unit : w^2+x^2+y^2+z^2=1) :
    w^2+z^2-x^2-y^2 = 2*w^2-1+2*z^2 := by grind

theorem charge (u v j k : R) :
    (u-v)*j+(u-4)*k = u*(j+k)-v*j-4*k := by grind

theorem radial (x y w : R) :
    2*x*2*x+2*y*2*y+(1-w)^2-(1+w)^2=4*(x^2+y^2-w) := by grind

theorem normScale (w : R) :
    16*w*(14*w)-14=14*(4*w-1)*(4*w+1) := by grind

theorem ladder (j l : R) :
    (j+2)*(j+1)+2*(l+1)*(j+2)=(j+2)*(j+2*l+3) := by grind

end Depth
#print axioms Depth.slots
#print axioms Depth.equator
#print axioms Depth.lost
#print axioms Depth.full
#print axioms Depth.mirror
#print axioms Depth.distinct
#print axioms Depth.cost
#print axioms Depth.pole
#print axioms Depth.curvature
#print axioms Depth.coherent
#print axioms Depth.exposed
#print axioms Depth.charge
#print axioms Depth.radial
#print axioms Depth.normScale
#print axioms Depth.ladder
