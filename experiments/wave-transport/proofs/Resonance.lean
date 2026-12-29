import Std
namespace Resonance
open Lean.Grind Std
set_option maxHeartbeats 24000000

abbrev Vec := Nat → Int
abbrev Triple := Nat × Nat × Nat
def fano : List Triple :=
  [(1,2,3),(1,4,5),(1,7,6),(2,4,6),(2,5,7),(3,4,7),(3,6,5)]

def cross (a b : Vec) (i : Nat) : Int :=
  (fano.map fun (u,v,w) =>
    if i=u then a v*b w-a w*b v else
    if i=v then a w*b u-a u*b w else
    if i=w then a u*b v-a v*b u else 0).sum

def d (s : Int) (a : Vec) : Vec
  | 1 => a 2-a 3
  | 2 => a 3-a 1
  | 3 => a 1-a 2
  | 4 => s*a 6-a 5
  | 5 => a 4-s*a 6
  | 6 => s*(a 5-a 4)
  | _ => 0

def unit (i j : Nat) : Int := if i=j then 1 else 0
def basis := List.range 8
def holds (s : Int) (x y : Nat) :=
  let a := unit x
  let b := unit y
  basis.all fun i => d s (cross a b) i == cross (d s a) b i + cross a (d s b) i

theorem orientation : (basis.all fun i => basis.all (holds (-1) i)) = true := by
  decide +kernel

theorem alternate : (basis.all fun i => basis.all (holds 1 i)) = false := by
  decide +kernel

theorem eig : (basis.all fun i => basis.all fun j =>
    d (-1) (d (-1) (d (-1) (unit i))) j == -3*d (-1) (unit i) j) = true := by
  decide +kernel

variable {R : Type} [CommRing R]
theorem neutral (x : R) : 2*(2-x)-(2*x-1)=5-4*x := by grind

theorem tangent (x y : R) :
    (2-x)^2+y^2-(5-4*x)=x^2+y^2-1 := by grind

theorem eigvalue (x y : R) :
    (x-1)^2+y^2+(x-1)^2+y^2=4*(1-x)+2*(x^2+y^2-1) := by grind

theorem solve (d e h r t x y b : R) :
    let u := e*x-h*r*t*y
    let v := h*t*x+d*y
    d*u+h*r*t*v=(d*e+h^2*r*t^2)*x ∧
    e*v-h*t*u=(d*e+h^2*r*t^2)*y ∧
    (u=b → v=0 → (d*e+h^2*r*t^2)*x=d*b) := by grind

theorem split (w u v : R) : w^2*u+(1-w^2)*v-v=w^2*(u-v) := by grind
theorem other (w u v : R) :
    w*((2*w^2-1)*u+2*(1-w^2)*v)=w*(2*w^2-1)*(u-v)+w*v := by grind
theorem pilots (a b u v : R) :
    (a-b*u)-(a-b*v)=b*(v-u) ∧ v*(a-b*u)-u*(a-b*v)=a*(v-u) := by grind
theorem feedback (s c : R) : 1+s^2-2*s*c=(1-s)^2+2*s*(1-c) := by grind
theorem sleepResponse (x y a b : R) :
    (x*a-y*b)^2+(x*b+y*a)^2=(x^2+y^2)*(a^2+b^2) := by grind
theorem freeScale (f r g : R) : (g*f)*(r+f)=f*(g*r+g*f) := by grind
theorem reference (t a b c : R) :
    (a*t+b*t)*c=(a+b)*(t*c) := by grind

end Resonance
#print axioms Resonance.orientation
#print axioms Resonance.alternate
#print axioms Resonance.eig
#print axioms Resonance.neutral
#print axioms Resonance.tangent
#print axioms Resonance.eigvalue
#print axioms Resonance.solve
#print axioms Resonance.split
#print axioms Resonance.other
#print axioms Resonance.pilots
#print axioms Resonance.feedback
#print axioms Resonance.sleepResponse
#print axioms Resonance.freeScale
#print axioms Resonance.reference
