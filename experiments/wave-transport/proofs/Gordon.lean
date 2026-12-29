import Std
import Dirac

/- Algebraic Dirac and Gordon identities for first derivatives treated as
   variables. i is a chosen square root of -1. The row and column are
   independent, with both contracted equations imposed in gordon. -/
namespace Gordon
open Lean.Grind Std
set_option maxHeartbeats 3500000

inductive Axis where
  | t | x | y | z
open Axis

def sum4 {R : Type} [CommRing R] (f : Axis → R) := f t+f x+f y+f z
abbrev V (R : Type) := R × R × R × R

section
variable {R : Type} [CommRing R]

def eta : Axis → Axis → R
  | t, t => 1
  | x, x | y, y | z, z => -1
  | _, _ => 0

def gamma (i : R) (a : Axis) (v : V R) : V R :=
  let (p,q,r,s) := v
  match a with
  | t => (p,q,-r,-s)
  | x => (s,r,-q,-p)
  | y => (-i*s,i*r,i*q,-i*p)
  | z => (r,-s,-p,q)

def dot (b w : V R) : R := b.1*w.1 + b.2.1*w.2.1 +
  b.2.2.1*w.2.2.1 + b.2.2.2*w.2.2.2
def gg (i : R) (a b : Axis) (r w : V R) := dot r (gamma i a (gamma i b w))
def tensor2 (i : R) (a b : Axis) (r w : V R) :=
  i*(gg i a b r w-gg i b a r w)

theorem clifford (i : R) (hi : i*i= -1) (a b : Axis) (r w : V R) :
    gg i a b r w + gg i b a r w = 2*eta a b * dot r w := by
  cases a <;> cases b <;> simp only [gg,gamma,eta,dot] <;> grind

theorem antisymmetry (i : R) (a b : Axis) (r w : V R) :
    tensor2 i a b r w = -tensor2 i b a r w := by
  simp only [tensor2]
  grind

def convection2 (i : R) (a b : Axis) (r w dr dw : V R) :=
  2*i*eta a b*(dot r dw-dot dr w)
def divergence2 (i : R) (a b : Axis) (r w dr dw : V R) :=
  tensor2 i a b dr w+tensor2 i a b r dw

theorem oneDerivative (i : R) (hi : i*i= -1) (a b : Axis) (r w dr dw : V R) :
    convection2 i a b r w dr dw+divergence2 i a b r w dr dw =
    2*i*(gg i a b r dw-gg i b a dr w) := by
  have h1 := clifford i hi a b r dw
  have h2 := clifford i hi a b dr w
  simp only [convection2,divergence2,tensor2]
  grind

-- Both sides multiplied by two to avoid division by a ring element.
theorem gordon (i m : R) (hi : i*i= -1) (a : Axis) (r w : V R) (dr dw : Axis → V R)
    (column : i*sum4 (fun b => gg i a b r (dw b))=m*dot r (gamma i a w))
    (row : -i*sum4 (fun b => gg i b a (dr b) w)=m*dot r (gamma i a w)) :
    4*m*dot r (gamma i a w) =
      sum4 (fun b => convection2 i a b r w (dr b) (dw b)+
                     divergence2 i a b r w (dr b) (dw b)) := by
  simp only [oneDerivative i hi, sum4] at *
  grind

def profile (u v : R) : V R := (u,0,0,v)
def deriv (i p u v : R) : Axis → V R
  | t => profile (-3*i*u) (-3*i*v)
  | x => profile (p*i*u) (p*i*v)
  | y => profile (Dirac.du p u v) (Dirac.dv p u v)
  | z => profile 0 0

theorem free (i p u v : R) (hi : i*i= -1) (r : V R) :
    i*sum4 (fun b => dot r (gamma i b (deriv i p u v b))) = dot r (profile u v) := by
  simp only [sum4,dot,gamma,deriv,profile,Dirac.du,Dirac.dv]
  grind

theorem spinComponents (i u v : R) (hi : i*i= -1) :
    let r := profile u (-v)
    let w := profile u v
    dot r w=Dirac.scalar u v ∧ dot r (gamma i t w)=Dirac.rho u v ∧
    dot r (gamma i x w)=Dirac.current u v ∧ dot r (gamma i y w)=0 ∧
    dot r (gamma i z w)=0 ∧ tensor2 i x y r w=2*Dirac.rho u v ∧
    tensor2 i t y r w=2*Dirac.current u v := by
  simp only [profile,dot,tensor2,gg,gamma,Dirac.scalar,Dirac.rho,Dirac.current]
  grind

end
end Gordon
#print axioms Gordon.clifford
#print axioms Gordon.antisymmetry
#print axioms Gordon.oneDerivative
#print axioms Gordon.gordon
#print axioms Gordon.free
#print axioms Gordon.spinComponents
