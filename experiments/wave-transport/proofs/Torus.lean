import Std
namespace Torus
open Lean.Grind Std
set_option maxHeartbeats 12000000

abbrev Point := Int × Int
def tri : List Point := [(0,0),(0,2),(2,2),(2,4),(4,4)]
def kag : List Point := [(0,0),(-1,1),(-1,2),(0,2),(1,2),(1,3),(1,4),(2,4),(3,4),(3,5),(3,6)]
def pos (l : List Point) (i : Nat) :=
  let a := l[i % l.length]!
  let j : Int := i/l.length
  (a.1+4*j,a.2+6*j)
def s (a : Point) := 2*a.1+3*a.2
def h (a : Point) := 2*a.2-3*a.1
def strip (l : List Point) (k : Int) :=
  ((List.range (9*l.length)).all fun i =>
    let p := pos l i
    let q := pos l (i+1)
    decide (s p<s q ∧ k ≤ h p ∧ h p ≤ k+8))

theorem curves : strip tri (-4) ∧ strip kag (-1) ∧
    pos tri 45=(36,54) ∧ pos kag 99=(36,54) := by decide +kernel

theorem translated (x y : Int) (a : -8 ≤ 18*(2*y-3*x))
    (b : 18*(2*y-3*x) ≤ 8) (c : 0 ≤ 2*x+3*y) (e : 2*x+3*y < 13) :
    x=0 ∧ y=0 := by omega

def edited (i : Nat) := s (pos kag i) + if i=4 then 1 else 0
theorem edit : ((List.range 99).all (fun j => decide (edited j < edited (j+1)))) = true ∧
    edited 0=0 ∧ edited 99=234 ∧ (kag.map h).eraseDups.length=8 := by decide +kernel

def freq (j : Nat) := 5*(j/9:Int) + (j%9:Int)-24
def members (m : Nat) :=
  ((List.range 81).filter fun j => freq j % 9 = m).length

theorem rates : ((List.range 81).map freq).eraseDups.length = 49 ∧
    ((List.range 9).map members) = List.replicate 9 9 := by decide +kernel

theorem points : (0:Int)+1-0=3-2 ∧ 13*8=104 ∧ (4*2)%18=8 ∧ (4*7)%18=10 := by
  decide +kernel

theorem residue : 3^234%937=1 ∧ 3^117%937≠1 ∧ 3^78%937≠1 ∧ 3^18%937≠1 := by
  decide +kernel

variable {R : Type} [CommRing R]
theorem inverse (x y : R) :
    let u := 2*x+3*y
    let v := 2*y-3*x
    2*u-3*v=13*x ∧ 3*u+2*v=13*y := by grind

theorem chart (u v x y : R) :
    (u-v)*x+(u+v-8)*y=(u-v)*(x-y)+(2*u-8)*y := by grind

theorem lap (u v : R) : 2*(u-v)+3*(u+v-8)=5*u+v-24 := by grind

theorem shift (x y t : R) : (x+t)-(y+t)=x-y := by grind
theorem same (x y t : R) : (t+13*(x-y))-t=13*(x-y) := by grind
theorem excess (x y : R) : 2*x+3*y+13*(x-y) = -5*(2*y-3*x) := by grind

theorem connection (p : R) :
    3*p+2*(1-p) = p+2 ∧ 1*p+0*(1-p)=p := by grind

theorem masked (a b x y p q : R) (k : p^2+q^2=1) :
    (p*a-q*b)*(p*x-q*y)+(p*b+q*a)*(p*y+q*x)=a*x+b*y ∧
    (p*a-q*b)*(p*y+q*x)-(p*b+q*a)*(p*x-q*y)=a*y-b*x := by grind

end Torus
#print axioms Torus.curves
#print axioms Torus.translated
#print axioms Torus.edit
#print axioms Torus.rates
#print axioms Torus.points
#print axioms Torus.residue
#print axioms Torus.inverse
#print axioms Torus.chart
#print axioms Torus.lap
#print axioms Torus.shift
#print axioms Torus.same
#print axioms Torus.excess
#print axioms Torus.connection
#print axioms Torus.masked
