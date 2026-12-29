import Annulus

/- Scaled local data from the angular modes with energies 3 and -3.
   Twice the spinor gives four times each quadratic observable.
   Oscillatory c,s have unit length except in the dephasing calculation. -/
namespace Beat
open Lean.Grind Std
set_option maxHeartbeats 4600000

section
variable {R : Type} [CommRing R]

def x (c : R) := 1+2*c
def y (s : R) := 2*s
def a (n c : R) := 2*n-4+4*c
def b (n c : R) := 3-n-2*(n+1)*c
def d (n s : R) := -2*(n+1)*s

theorem twoEnergies (n c s : R) :
    a n c=Annulus.du n 3 1 2 1 + c*Annulus.du n (-3) 1 0 2 ∧
    4*s=s*Annulus.du n (-3) 1 0 2 ∧
    b n c=Annulus.dv n 3 1 2 1 + c*Annulus.dv n (-3) 1 0 2 ∧
    d n s=s*Annulus.dv n (-3) 1 0 2 := by
  simp only [Annulus.du,Annulus.dv,a,b,d]
  grind

theorem weights (c s : R) (unit : c^2+s^2=1) :
    4+x c^2+y s^2=9+4*c ∧ 4-(x c^2+y s^2) = -1-4*c ∧
    -4*y s = -8*s ∧ 4*x c=4+8*c := by
  simp only [x,y]
  grind

theorem fluxSplit (n c s : R) :
    let i := 2*(4*s)
    let j := x c*d n s-y s*b n c
    i-j=16*s ∧ i+j=0 ∧ i-j+(-24*s) = -4*y s := by
  simp only [x,y,d,b]
  grind

-- The other half of twice the symmetric energy flux.
theorem energyCross (s : R) :
    -(2*(-6*s)+y s*6)=0 := by
  simp only [y]
  grind

theorem energyDensity (c s : R) (unit : c^2+s^2=1) :
    2*6+x c*(3-6*c)+y s*(-6*s)=3 := by
  simp only [x,y]
  grind

theorem stress (n c s : R) (unit : c^2+s^2=1) :
    2*b n c-(x c*a n c+y s*(4*s))=2-4*n-8*n*c := by
  simp only [x,y,b,a]
  grind

theorem stressTrace (n c : R) :
    (2-4*n-8*n*c)+(2*n+1)*(2+4*c)=3-(-1-4*c) := by grind

theorem azimuthal (n c s : R) (unit : c^2+s^2=1) :
    let z := 4*n-(n+1)*(x c^2+y s^2)
    z = -n-5-4*(n+1)*c ∧ z+(9+n+4*(n+3)*c)=4*x c := by
  simp only [x,y]
  grind

theorem quarter (n c s : R) :
    (-8*s)+(-8*(-s))=0 ∧
    (2-4*n-8*n*c)+(2-4*n-8*n*(-c))=4-8*n := by grind

theorem fixedStress (c : R) :
    2-4*(0:R)-8*0*c=2 := by grind

theorem degree (c s : R) :
    (9+4*c)^2-(-8*s)^2-(4+8*c)^2-(-1-4*c)^2=64*(1-(c^2+s^2)) := by grind

theorem mixture (c s v : R) (unit : c^2+s^2=1) :
    (v*c)^2+(v*s)^2=v^2 := by grind

theorem spinorSphere (u v w : R) :
    let t := v^2+w^2
    (u^2+t)^2=(-2*u*w)^2+(2*u*v)^2+(u^2-t)^2 := by grind

theorem invariance (x y c s : R) (unit : c^2+s^2=1) :
    (x*c-y*s)^2+(x*s+y*c)^2=x^2+y^2 := by grind

-- Conditional energy gradient in the separate guide model.
theorem constraint (p pp r rp h wp e ep : R)
    (level : pp*r+p*rp = -h*wp) (dispersion : e*ep=p*pp) :
    -(e*ep)*r=p^2*rp+h*p*wp := by grind

theorem mirror (k s p : R) : (-k)*(-s)*p^2=k*s*(-p)^2 := by grind

theorem reversedPair (h p wp : R) : (-h)*(-p)*wp=h*p*wp := by grind

theorem pathTerm (h p wp : R) : h*(-p)*wp=-(h*p*wp) := by grind

end
end Beat
#print axioms Beat.twoEnergies
#print axioms Beat.weights
#print axioms Beat.fluxSplit
#print axioms Beat.energyCross
#print axioms Beat.energyDensity
#print axioms Beat.stress
#print axioms Beat.stressTrace
#print axioms Beat.azimuthal
#print axioms Beat.quarter
#print axioms Beat.fixedStress
#print axioms Beat.degree
#print axioms Beat.mixture
#print axioms Beat.spinorSphere
#print axioms Beat.invariance
#print axioms Beat.constraint
#print axioms Beat.mirror
#print axioms Beat.reversedPair
#print axioms Beat.pathTerm
