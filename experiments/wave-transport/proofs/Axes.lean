import Std
import Bridge

namespace Axes
open Lean.Grind Std
set_option maxHeartbeats 3000000
abbrev V := Bridge.V

section
variable {R : Type} [CommRing R]
def wave (v : V R) := v.1^2-v.2.1^2-v.2.2.1^2-v.2.2.2^2
def split (v : V R) := v.1^2-v.2.1^2-v.2.2.1^2+v.2.2.2^2
def delay (v : V R) : V R := (v.1,v.2.1,v.2.2.2,-v.2.2.1)
def gain4 (v : V R) : V R := (5*v.1+3*v.2.1,3*v.1+5*v.2.1,4*v.2.2.1,4*v.2.2.2)

theorem splitPairing (v : V R) :
    let m := Bridge.lift v
    m.1*m.2.2.2-m.2.1*m.2.2.1 = split v := by
  simp only [Bridge.lift,split]
  grind

theorem signatures (v : V R) :
    split v - wave v=2*v.2.2.2^2 := by
  simp only [split,wave]
  grind

theorem common (v w : V R) (a : R) (h : split w = a*split v) (k : wave w = a*wave v) :
    2*w.2.2.2^2=2*a*v.2.2.2^2 := by
  have hv := signatures v
  have hw := signatures w
  grind

theorem delayTest (v : V R) :
    wave (delay v) = wave v ∧
    split (delay v)-split v=2*(v.2.2.1^2-v.2.2.2^2) ∧
    (delay v).2.2.1=v.2.2.2 := by
  simp only [wave,split,delay]
  grind

theorem gainTest (v : V R) :
    wave (gain4 v)=16*wave v ∧ split (gain4 v)=16*split v ∧
    (gain4 v).2.2.2=4*v.2.2.2 := by
  simp only [wave,split,gain4]
  grind

def polarized (a b c d : R) : V R :=
  (a^2+b^2+c^2+d^2,2*(a*c+b*d),2*(a*d-b*c),a^2+b^2-c^2-d^2)
def scale (h : R) (v : V R) : V R := (h*v.1,h*v.2.1,h*v.2.2.1,h*v.2.2.2)

theorem phaseDevice (a b c d : R) :
    polarized (a-c-b-d) (b-d+a+c) (c-a-b-d) (d-b+a+c) =
      scale 4 (delay (polarized a b c d)) := by
  simp only [polarized,delay,scale,Prod.ext_iff]
  grind

theorem gainDevice (a b c d : R) :
    polarized (3*a+c) (3*b+d) (a+3*c) (b+3*d) =
      scale 2 (gain4 (polarized a b c d)) := by
  simp only [polarized,gain4,scale,Prod.ext_iff]
  grind

-- Four intensity readings through a rotating gain axis with a fixed offset.
def four (s x y offset : R) : V R :=
  (s+x+offset,s+y+offset,s-x+offset,s-y+offset)
theorem axisContrast (s x y offset : R) :
    let m := four s x y offset
    m.1-m.2.2.1=2*x ∧ m.2.1-m.2.2.2=2*y := by
  simp only [four]
  grind

theorem axisBlind (s offset : R) :
    four s 0 0 offset=four (s+offset) 0 0 0 := by
  simp only [four,Prod.ext_iff]
  grind

-- Test vectors supported on a common axis. If the second quadratic form
-- is invariant under both planar quarter turns it is scalar on X,Y,Z.
def diag (a b c : R) (x y z : R) := a*x^2+b*y^2+c*z^2
theorem commonSpatial (a b c : R)
    (xy : ∀ x y z : R, diag a b c (-y) x z=diag a b c x y z)
    (yz : ∀ x y z : R, diag a b c x z (-y)=diag a b c x y z) :
    a=b ∧ b=c := by
  have h := xy 1 0 0
  have k := yz 0 1 0
  simp only [diag] at h k
  grind

end
theorem lostSplit :
    wave (1,0,0,(1:Int)) = 0 ∧
    split (1,0,0,(1:Int)) = 2 ∧ split (delay (1,0,0,(1:Int))) = 0 := by
  decide +kernel

theorem commonPowers :
    2*3^4-2^4=146 ∧ (256:Nat)-(4+3*3)=243 ∧ (256:Nat)-1=255 := by
  decide +kernel

theorem centralizers :
    (12870:Nat)-11440=1430 ∧ (70:Nat)-56=14 ∧ (6:Nat)-4=2 ∧
    (14:Nat)^2=196 ∧ (2:Nat)^2=4 := by decide +kernel

end Axes
#print axioms Axes.splitPairing
#print axioms Axes.signatures
#print axioms Axes.common
#print axioms Axes.delayTest
#print axioms Axes.gainTest
#print axioms Axes.phaseDevice
#print axioms Axes.gainDevice
#print axioms Axes.axisContrast
#print axioms Axes.axisBlind
#print axioms Axes.commonSpatial
#print axioms Axes.lostSplit
#print axioms Axes.commonPowers
#print axioms Axes.centralizers
