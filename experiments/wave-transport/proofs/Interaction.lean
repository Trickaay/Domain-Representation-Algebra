import Std
namespace Interaction
open Lean.Grind Std
set_option maxHeartbeats 6000000
variable {R : Type} [CommRing R]

def signed (c a b d s t : R) := c+s*a+t*b+s*t*d

theorem demix (c a b d : R) :
    let y := signed c a b d
    y 1 1-y 1 (-1)-y (-1) 1+y (-1) (-1)=4*d ∧
    y 1 1+y 1 (-1)-y (-1) 1-y (-1) (-1)=4*a ∧
    y 1 1-y 1 (-1)+y (-1) 1-y (-1) (-1)=4*b := by
  simp only [signed]
  grind

theorem product (x y : R) :
    (x+y)^2-(x-y)^2-(-x+y)^2+(-x-y)^2=8*x*y := by grind

theorem mixed (a b c d : R) :
    (a+b+c+d)^2-(a+b-c-d)^2-(a-b+c-d)^2+(a-b-c+d)^2=8*(a*d+b*c) := by grind

theorem cap (a b c d s : R)
    (p : (a+b+c+d)^2=s) (q : (a+b-c-d)^2=s)
    (r : (a-b+c-d)^2=s) (t : (a-b-c+d)^2=s) : 8*(a*d+b*c)=0 := by grind

theorem halfPeriod (a b c d : R) :
    (a-b-c+d)+(c-d-a+b)=0 := by grind

theorem signedCollision (x y : R) :
    (x-y)+(x+y)=2*x ∧ (x+y)-(x-y)=2*y := by grind

theorem quadratic (x y : R) :
    (x+y)-(x+y)^2-((x-y)-(x-y)^2) = 2*y-4*x*y := by grind

theorem cubic (a b c d x : R) :
    let f := fun t => a+b*t+c*t^2+d*t^3
    f (2*x)-f (-2*x)-2*(f x-f (-x))=12*d*x^3 := by grind

theorem alias (s : R) (h : s^2=1) : s^3=s := by grind

theorem degree (a b c d : R) :
    let f := fun t => a+b*t+c*t^2+d*t^3
    f 3-3*f 2+3*f 1-f 0=6*d := by grind

theorem checksum :
    1*1*1*2*1*2*6*2*2*6=576 ∧ 13-6=7 ∧ 6+13=19 ∧ 12-6=6 ∧ 12+6=18 ∧
    (11-1)%9=1 ∧ (11-1)%18≠1 := by decide +kernel

theorem unseen :
    ((List.range 4).all (fun u => let x : Int := u
                                  x*(x-1)*(x-2)*(x-3)==0)) = true ∧
    4*3*2*1=24 := by decide +kernel

end Interaction
#print axioms Interaction.demix
#print axioms Interaction.product
#print axioms Interaction.mixed
#print axioms Interaction.cap
#print axioms Interaction.halfPeriod
#print axioms Interaction.signedCollision
#print axioms Interaction.quadratic
#print axioms Interaction.cubic
#print axioms Interaction.alias
#print axioms Interaction.degree
#print axioms Interaction.checksum
#print axioms Interaction.unseen
