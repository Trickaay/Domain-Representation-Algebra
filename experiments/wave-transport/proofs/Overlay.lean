import Caps
namespace Overlay
open Lean.Grind Std
set_option maxHeartbeats 10000000

def powers (x y : Nat) :=
  ((List.range 17).map (fun j => x^j*y^8%4339)) ++
  (((List.range 17).erase 8).map (fun j => y^j*x^8%4339))

def valid (i j x y : Nat) :=
  Caps.mul 1 i j == x*Caps.rev 1 i j%4339 &&
  Caps.mul 4338 i j == y*Caps.rev 4338 i j%4339 &&
  (powers x y).length == 33 && decide (powers x y).Nodup

theorem pure :
    valid 1 2 3041 1480 && valid 1 3 1563 1881 &&
    valid 1 4 731 3296 && valid 1 5 978 3865 &&
    valid 2 4 1550 1656 && valid 2 5 1836 164 &&
    valid 3 6 3049 2894 := by decide +kernel

theorem returns : 2*2*3+1<33 ∧ 2*3*4+1=25 ∧ 2*4*5+1=41 ∧ 1+2*7<33 := by
  decide +kernel

variable {R : Type} [CommRing R]
theorem project (k x : R) : 1-k*x+(1+k*x)=2 := by grind

-- For squared radii a,b and c the cosine of a projected step,
-- the following bracket controls the phase of a product of two links.
theorem inversion (a b c s : R) :
    a*s*(1-b*c)-b*s*(1+a*c) = s*(a-b-2*a*b*c) := by grind

theorem twoSteps (a b c d : R)
    (u : a-b-2*a*b*c=0) (v : a-b-2*a*b*d=0) : 2*a*b*(d-c)=0 := by grind

theorem adjusted : 81*319+81^2=81*400 ∧ 2*81<400 := by decide +kernel

theorem chord (x y : R) : 4*(x^2+y^2)-(2*x)^2=4*y^2 := by grind

theorem root (x : R) (t : x^3-3*x+1=0) :
    x^4-4*x^2+2=2-x-x^2 := by grind

theorem closed (a b c x y z : R) :
    (a*x)*(b*y)*(c*z)=(a*b*c)*(x*y*z) := by grind

theorem alias (i j : Int) (a : -8 ≤ i) (b : i ≤ 8)
    (c : -8 ≤ j) (d : j ≤ 8) (h : i%18=j%18) : i=j := by omega

theorem old : (-7:Int)%9=2%9 ∧ (-7:Int)%18≠2%18 := by decide +kernel

end Overlay
#print axioms Overlay.pure
#print axioms Overlay.returns
#print axioms Overlay.project
#print axioms Overlay.inversion
#print axioms Overlay.twoSteps
#print axioms Overlay.adjusted
#print axioms Overlay.chord
#print axioms Overlay.root
#print axioms Overlay.closed
#print axioms Overlay.alias
#print axioms Overlay.old
