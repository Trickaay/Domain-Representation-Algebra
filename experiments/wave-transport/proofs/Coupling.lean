import Std
/- Nonzero projected columns, grouped by harmonic degree. Each is a
   pure real or pure imaginary multiple of an integer column. Their
   coordinate Gram has a common denominator of 13063680. -/
namespace Coupling
open Lean.Grind Std
set_option maxHeartbeats 9000000
abbrev Column := Nat × Int × List Int
def columns : List Column := [
  (0, 40320, [3, 3, 3, 0]),
  (2, 1680, [40, -8, -8, 0]),
  (0, 3360, [10, -2, -2, 0]),
  (2, 1680, [-8, 40, -8, 0]),
  (0, 3360, [-2, 10, -2, 0]),
  (2, 1680, [-8, -8, 40, 0]),
  (0, 1680, [0, 0, 0, -36]),
  (0, 3360, [-2, -2, 10, 0]),
  (2, 1680, [-8, -8, 40, 0]),
  (0, 3360, [-2, -2, 10, 0]),
  (2, 1680, [-8, 40, -8, 0]),
  (0, 1680, [0, 0, 0, 36]),
  (0, 3360, [-2, 10, -2, 0]),
  (2, 1680, [40, -8, -8, 0]),
  (4, 36, [192, 192, 192, 0]),
  (2, 12, [48, 48, 48, 0]),
  (2, 105, [-192, 96, 96, 0]),
  (2, 7, [-256, 224, 224, 0]),
  (0, 14, [272, 32, 32, 0]),
  (0, 1680, [0, 0, 0, -36]),
  (2, 315, [0, -96, 96, 0]),
  (2, 105, [0, 96, -96, 0]),
  (0, 210, [0, -48, 48, 0]),
  (0, 1680, [0, 0, 0, 36]),
  (0, 3360, [10, -2, -2, 0]),
  (2, 140, [80, -16, -16, 0]),
  (0, 280, [-4, 44, 44, 0])]

def gram (d i j : Nat) : Int :=
  ((columns.filter (fun c => c.1 == d)).map
    (fun c => c.2.1 * (c.2.2[i]!) * (c.2.2[j]!))).sum

def test (d : Nat) (x y z den : Int) : Bool :=
  (List.range 4).all fun i => (List.range 4).all fun j =>
    let a := if i=3 ∧ j=3 then z else if i=3 ∨ j=3 then 0 else if i=j then x else y
    gram d i j * den == a*13063680

theorem support : columns.length=27 ∧
    (List.range 5).map (fun i => (columns.filter fun c => c.1==i).length)=[14,0,12,0,1] ∧
    (columns.all fun c => c.2.2.length==4 && c.2.2.any (fun u => u != 0)) = true := by decide +kernel

theorem scalar : test 0 22 2 90 135 = true := by decide +kernel
theorem quadratic : test 2 160 (-64) 0 189 = true := by decide +kernel
theorem quartic : test 4 32 32 0 315 = true := by decide +kernel

theorem fractions : (22+2*2)*3*45=13*135*2 ∧ (22-2)*3*9=135*4 ∧
    (160-2*64)*3*63=16*189*2 ∧ (160+64)*3*9=8*189*4 ∧
    (32+2*32)*3*35=16*315*2 ∧ 13*7+16*5+16*9=315 := by decide +kernel

theorem lower : 1*45<13*9 ∧ 3*3=9 ∧ 8*9>1 := by decide +kernel

variable {R : Type} [CommRing R]
theorem eig (a b c x y : R) :
    let u := x*a+y*(b+c)
    let v := x*b+y*(a+c)
    let w := x*c+y*(a+b)
    u+v+w=(x+2*y)*(a+b+c) ∧ u-v=(x-y)*(a-b) ∧ v-w=(x-y)*(b-c) := by
  grind

theorem gramSum (a b c : R) :
    22*(7:R)+160*5+32*3=1050 ∧ 2*(7:R)-64*5+32*3= -210 ∧
    3*(a^2+b^2+c^2)=(a+b+c)^2+(a-b)^2+(b-c)^2+(a-c)^2 := by grind

end Coupling
#print axioms Coupling.support
#print axioms Coupling.scalar
#print axioms Coupling.quadratic
#print axioms Coupling.quartic
#print axioms Coupling.fractions
#print axioms Coupling.lower
#print axioms Coupling.eig
#print axioms Coupling.gramSum
