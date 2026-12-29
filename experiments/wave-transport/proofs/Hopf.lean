import Std

/- A two-component spinor (a+ib, c+id) with an arbitrary derivative
   (e+if, g+ih). Use density-weighted coordinates, including the
   connection numerator. No square roots, chart patches or poles.
   Time evolution and the observer are treated separately. -/
namespace Hopf
open Lean.Grind Std
set_option maxHeartbeats 6000000
variable {R : Type} [CommRing R]

def N (a b c d : R) := a^2+b^2+c^2+d^2
def X (a b c d : R) := 2*(a*c+b*d)
def Y (a b c d : R) := 2*(a*d-b*c)
def Z (a b c d : R) := a^2+b^2-c^2-d^2
def U (a b c d e f g h : R) := a*e+b*f+c*g+d*h
def A (a b c d e f g h : R) := a*f-b*e+c*h-d*g
def J (a b c d e f g h : R) := a*h-b*g+c*f-d*e
def dx (a b c d e f g h : R) := 2*(a*g+b*h+c*e+d*f)
def dy (a b c d e f g h : R) := 2*(a*h-b*g+d*e-c*f)
def dz (a b c d e f g h : R) := 2*(a*e+b*f-c*g-d*h)

theorem cone (a b c d : R) :
    N a b c d ^ 2 = X a b c d ^ 2 + Y a b c d ^ 2 + Z a b c d ^ 2 := by
  simp only [N,X,Y,Z]
  grind

theorem dropSign (a b c d : R) :
    N (-a) (-b) (-c) (-d)=N a b c d ∧ X (-a) (-b) (-c) (-d)=X a b c d ∧
    Y (-a) (-b) (-c) (-d)=Y a b c d ∧ Z (-a) (-b) (-c) (-d)=Z a b c d := by
  simp only [N,X,Y,Z]
  grind

theorem phase (a b c d s t : R) :
    let a' := a*s-b*t
    let b' := b*s+a*t
    let c' := c*s-d*t
    let d' := d*s+c*t
    N a' b' c' d'=(s^2+t^2)*N a b c d ∧ X a' b' c' d'=(s^2+t^2)*X a b c d ∧
    Y a' b' c' d'=(s^2+t^2)*Y a b c d ∧ Z a' b' c' d'=(s^2+t^2)*Z a b c d := by
  simp only [N,X,Y,Z]
  grind

theorem upperJet (a b c d e f g h : R) :
    let p := dx a b c d e f g h
    let q := dy a b c d e f g h
    let r := dz a b c d e f g h
    let n := N a b c d
    let w := A a b c d e f g h
    r*a+p*c+q*d=2*n*e+2*w*b ∧ r*b+p*d-q*c=2*n*f-2*w*a := by
  simp only [N,A,dx,dy,dz]
  grind

theorem lowerJet (a b c d e f g h : R) :
    let p := dx a b c d e f g h
    let q := dy a b c d e f g h
    let r := dz a b c d e f g h
    let n := N a b c d
    let w := A a b c d e f g h
    p*a-q*b-r*c=2*n*g+2*w*d ∧ p*b+q*a-r*d=2*n*h-2*w*c := by
  simp only [N,A,dx,dy,dz]
  grind

theorem metric (a b c d e f g h : R) :
    dx a b c d e f g h ^ 2 + dy a b c d e f g h ^ 2 + dz a b c d e f g h ^ 2 =
      4*(N a b c d*N e f g h - A a b c d e f g h ^ 2) := by
  simp only [N,A,dx,dy,dz]
  grind

theorem pressure (a b c d e f g h : R) :
    2*N a b c d*J a b c d e f g h =
      Z a b c d*dy a b c d e f g h - Y a b c d*dz a b c d e f g h +
        2*X a b c d*A a b c d e f g h := by
  simp only [N,X,Y,Z,J,A,dy,dz]
  grind

theorem lostDerivative (a b c d k : R) :
    let e := -k*b
    let f := k*a
    let g := -k*d
    let h := k*c
    U a b c d e f g h=0 ∧ dx a b c d e f g h=0 ∧
    dy a b c d e f g h=0 ∧ dz a b c d e f g h=0 ∧
    A a b c d e f g h=k*N a b c d ∧ J a b c d e f g h=k*X a b c d := by
  simp only [U,N,A,X,J,dx,dy,dz]
  grind

-- Free time derivative changes by -i k sigma_x q.
theorem timeChange (a b c d k : R) :
    let e := k*d
    let f := -k*c
    let g := k*b
    let h := -k*a
    U a b c d e f g h=0 ∧ dx a b c d e f g h=0 ∧
    dy a b c d e f g h= -2*k*Z a b c d ∧ dz a b c d e f g h=2*k*Y a b c d ∧
    A a b c d e f g h= -k*X a b c d ∧ J a b c d e f g h= -k*N a b c d := by
  simp only [U,N,A,X,Y,Z,J,dx,dy,dz]
  grind

end Hopf
#print axioms Hopf.cone
#print axioms Hopf.dropSign
#print axioms Hopf.phase
#print axioms Hopf.upperJet
#print axioms Hopf.lowerJet
#print axioms Hopf.metric
#print axioms Hopf.pressure
#print axioms Hopf.lostDerivative
#print axioms Hopf.timeChange
