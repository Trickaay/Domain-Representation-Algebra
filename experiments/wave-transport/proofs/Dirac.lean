import Std

/- Pointwise algebra after inserting the specified free spinor
   exp(i(px-3t))(u,0,0,v). Differentiation of trigonometric functions
   and the Dirac equation in general are outside these claims. -/
namespace Dirac
open Lean.Grind Std
set_option maxHeartbeats 3000000

section
variable {R : Type} [CommRing R]

def du (p u v : R) := 4*v-p*u
def dv (p u v : R) := p*v-2*u
def rho (u v : R) := u^2+v^2
def scalar (u v : R) := u^2-v^2
def current (u v : R) := 2*u*v
def conv (p u v : R) := p * scalar u v
def mag (p u v : R) := u*du p u v+v*dv p u v

theorem spinEquations (p u v : R) :
    p*v - dv p u v = 2*u ∧ p*u+du p u v = 4*v := by
  simp only [du,dv]
  grind

theorem secondDerivatives (p u v : R) :
    du p (du p u v) (dv p u v) = -(8-p^2)*u ∧
    dv p (du p u v) (dv p u v) = -(8-p^2)*v := by
  simp only [du,dv]
  grind

theorem path (p u v c s : R) :
    let a := du p u v
    let b := dv p u v
    du p (u*c+a*s) (v*c+b*s) = a*c-(8-p^2)*u*s ∧
    dv p (u*c+a*s) (v*c+b*s) = b*c-(8-p^2)*v*s := by
  simp only [du,dv]
  grind

theorem gordonX (p u v : R) :
    conv p u v+mag p u v = current u v := by
  simp only [conv,scalar,mag,du,dv,current]
  grind

theorem gordonTime (p u v : R) :
    3*scalar u v + v*du p u v+u*dv p u v = rho u v := by
  simp only [scalar,du,dv,rho]
  grind

theorem massIdentity (u v : R) :
    rho u v ^ 2 - current u v ^ 2 = scalar u v ^ 2 := by
  simp only [rho,current,scalar]
  grind

theorem transverse (p u v c s : R) :
    let a := du p u v
    let b := dv p u v
    rho (u*c+a*s) (v*c+b*s) - rho (u*c-a*s) (v*c-b*s) =
      4*c*s*mag p u v := by
  simp only [rho,mag]
  grind

theorem blind (p u v c s : R) (h : c*s=0) :
    let a := du p u v
    let b := dv p u v
    rho (u*c+a*s) (v*c+b*s) = rho (u*c-a*s) (v*c-b*s) := by
  have he := transverse p u v c s
  have hx := congrArg (fun r => 4*r*mag p u v) h
  grind

theorem reflect (p u v : R) :
    rho u (-v) = rho u v ∧ scalar u (-v) = scalar u v ∧
    current u (-v) = -current u v ∧ conv (-p) u (-v) = -conv p u v ∧
    mag (-p) u (-v) = -mag p u v := by
  simp only [rho,scalar,conv,current,mag,du,dv]
  grind

theorem centre (p : R) :
    rho (2:R) 1=5 ∧ scalar (2:R) 1=3 ∧ current (2:R) 1=4 ∧
    conv p 2 1=3*p ∧ mag p 2 1=4-3*p := by
  simp only [rho,scalar,conv,current,mag,du,dv]
  grind

theorem meanZero (p u v : R) :
    (8-p^2)*mag p u v + mag p (du p u v) (dv p u v) = 0 := by
  simp only [mag,du,dv]
  grind

-- Oriented circulation contributes zero divergence on commuting second jets.
theorem antisymmetric (xy yx : R) (commute : xy=yx) : xy+(-yx)=0 := by
  grind

theorem pauli (a b c d : R) :
    (a^2+b^2+c^2+d^2)^2 = (2*(a*c+b*d))^2 + (2*(a*d-b*c))^2 +
                           (a^2+b^2-c^2-d^2)^2 := by grind

end

-- All centre spinors scaled by 2, so the bilinears are scaled by 4.
theorem opposite :
    conv (1:Int) 2 1=3 ∧ mag (1:Int) 2 1=1 ∧
    conv (2:Int) 2 1=6 ∧ mag (2:Int) 2 1= -2 ∧
    conv (1:Int) 2 1*mag (1:Int) 2 1>0 ∧
    conv (2:Int) 2 1*mag (2:Int) 2 1<0 := by decide +kernel

theorem twoProfiles :
    conv (1:Int) 2 1 + mag (1:Int) 2 1=conv 2 2 1 + mag 2 2 1 ∧
    mag (1:Int) 2 1 ≠ mag 2 2 1 := by decide +kernel

-- Tensor square of the rotation weights 4,8,4, versus 1,8,28,56,70,56,28,8,1.
def fit (a b c d e : Nat) : Nat :=
  min a 70 + 2*(min b 56 + min c 28 + min d 8 + min e 1)
theorem count : (4+8+4)^2=256 ∧ 8*8+2*4*4=96 ∧ 2*8*4=64 ∧ 4*4=16 ∧
    fit 96 64 16 0 0 = 214 := by decide +kernel

theorem changeOrders : fit 64 48 32 16 0 = 232 ∧ 232<256 := by decide +kernel

end Dirac
#print axioms Dirac.spinEquations
#print axioms Dirac.secondDerivatives
#print axioms Dirac.path
#print axioms Dirac.gordonX
#print axioms Dirac.gordonTime
#print axioms Dirac.massIdentity
#print axioms Dirac.transverse
#print axioms Dirac.blind
#print axioms Dirac.reflect
#print axioms Dirac.centre
#print axioms Dirac.meanZero
#print axioms Dirac.antisymmetric
#print axioms Dirac.pauli
#print axioms Dirac.opposite
#print axioms Dirac.twoProfiles
#print axioms Dirac.count
#print axioms Dirac.changeOrders
