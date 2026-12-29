import Std

/- Annular profiles at radius r, h=1/r. Time factor exp(-i E t)
   and mass one. The variables are first and second radial jets.
   The code checks algebra, not existence of solutions to an ODE. -/
namespace Annulus
open Lean.Grind Std
set_option maxHeartbeats 4500000
section
variable {R : Type} [CommRing R]

def du (n e h u v : R) := n*h*u - (e+1)*v
def dv (n e h u v : R) := (e-1)*u-(n+1)*h*v
def rho (u v : R) := u^2+v^2
def current (u v : R) := 2*u*v
def slope (u v a b : R) := 2*(u*a+v*b)
def stress (u v a b : R) := u*b-v*a
def hoop (n h u v : R) := (2*n+1)*h*u*v
def conv (n h u v : R) := h*(n*u^2-(n+1)*v^2)
def turnNumerator (u v a b : R) := 2*v*b*rho u v-v^2*slope u v a b

theorem radialEquations (n e h u v : R) :
    let a := du n e h u v
    let b := dv n e h u v
    n*h*u-a = (e+1)*v ∧ b+(n+1)*h*v=(e-1)*u := by
  simp only [du,dv]
  grind

theorem split (n e h u v : R) :
    let a := du n e h u v
    let b := dv n e h u v
    conv n h u v-(u*a+v*b)=current u v := by
  simp only [conv,du,dv,current]
  grind

theorem normal (n e h u v : R) :
    stress u v (du n e h u v) (dv n e h u v) + hoop n h u v =
    e*rho u v-(u^2-v^2) := by
  simp only [stress,du,dv,rho,hoop]
  grind

-- Differentiate h with h'=-h², then substitute the radial equations.
theorem balance (n e h u v : R) :
    let a := du n e h u v
    let b := dv n e h u v
    let aa := du n e h a b - n*h^2*u
    let bb := dv n e h a b + (n+1)*h^2*v
    stress u v aa bb = h*(hoop n h u v-stress u v a b) := by
  simp only [stress,du,dv,hoop]
  grind

theorem returnGradient (u v a b : R) :
    turnNumerator u v a b=current u v*stress u v a b := by
  simp only [turnNumerator,rho,current,stress,slope]
  grind

theorem chartRatio (u v a b s sp : R) (hv : v=u*s) (hb : b=a*s+u*sp) :
    stress u v a b = u*u*sp := by
  simp only [stress]
  grind

-- The argument derivative of 1+k s^2 (c+i d), doubled.
theorem chartPhase (k s c d t : R) :
    2*((1+k*s^2*c)*(2*k*s*t*d)-k*s^2*d*(2*k*s*t*c))=4*k*s*t*d := by
  grind

theorem metricLink (k u v c d : R) :
    (u^2+k*v^2*c)^2+(k*v^2*d)^2 =
      u^4+2*k*u^2*v^2*c+k^2*v^4*(c^2+d^2) := by grind

theorem oriented (x y : R) : x*x+y*y=x*x+(-y)*(-y) := by grind

theorem difference (s p q l : R) :
    (p-s*l)-(q-s*l)=p-q := by grind

-- Central data doubled to u=2, v=1.
theorem boundary (n : R) :
    let a := du n 3 1 2 1
    let b := dv n 3 1 2 1
    stress 2 1 a b=10-4*n ∧ current (2:R) 1=4 ∧
    conv n 1 2 1=3*n-1 ∧ slope 2 1 a b=6*n-10 ∧
    turnNumerator 2 1 a b=40-16*n := by
  simp only [stress,du,dv,current,conv,slope,turnNumerator,rho]
  grind

-- Reference chart ratio 9/20. Multiply both amplitudes by 20.
theorem registered (n : R) :
    stress 20 9 (du n 3 1 20 9) (dv n 3 1 20 9)=944-360*n := by
  simp only [du,dv,stress]
  grind

theorem complexGradient (a b ar br c s f g : R) :
    let jt := 2*a*b*c
    let jr := -2*a*b*s
    let pr2 := 2*(a*br-b*ar)*c + jr*(f+g)
    (2*a*b)^2*(pr2-jr*(f+g))=2*jt*turnNumerator a b ar br := by
  simp only [turnNumerator,rho,slope]
  grind

end

theorem coAndOpposite :
    conv (1:Int) 1 2 1=2 ∧ conv (2:Int) 1 2 1=5 ∧ current (2:Int) 1=4 ∧
    10-4*(2:Int)>0 ∧ 10-4*(3:Int)<0 := by decide +kernel

theorem step :
    2*(13000*512+6*128^3) < 6*128^2*512 ∧
    2*(13000*512+6*64^3) > 6*64^2*512 ∧
    2*(13000*512+6*256^3) > 6*256^2*512 := by decide +kernel

theorem derivativeBound :
    8*8+5=69 ∧ 8*69+2*5*8+9=641 ∧
    69*8<80*7 ∧ 641*8<740*7 ∧
    12*10*80*7+4*8*740 < 13000*7 := by decide +kernel

theorem margin :
    (16^2*4+17^2)*2<3*30^2 ∧ 2*14*13*5>4*15*30 ∧
    7*16*17*128<5*15*30*127 ∧ 20*(64-5)>9*129 ∧ 2*400<1000 := by decide +kernel

end Annulus
#print axioms Annulus.radialEquations
#print axioms Annulus.split
#print axioms Annulus.normal
#print axioms Annulus.balance
#print axioms Annulus.returnGradient
#print axioms Annulus.chartRatio
#print axioms Annulus.chartPhase
#print axioms Annulus.metricLink
#print axioms Annulus.oriented
#print axioms Annulus.difference
#print axioms Annulus.boundary
#print axioms Annulus.registered
#print axioms Annulus.complexGradient
#print axioms Annulus.coAndOpposite
#print axioms Annulus.step
#print axioms Annulus.derivativeBound
#print axioms Annulus.margin
