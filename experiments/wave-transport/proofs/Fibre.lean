import Hopf

/- Plane observer. Local coordinates in fixed Cartesian axes, with the
   x-axis normal at the reference point. The equations are for jets.
   Invoking them for a differentiable solution is a paper-level step. -/
namespace Fibre
open Lean.Grind Std Hopf
set_option maxHeartbeats 6500000
variable {R : Type} [CommRing R]

def ta (b g l m : R) := -g-l+m*b
def tb (a h k m : R) := -h+k-m*a
def tc (d e j m : R) := -e+j-m*d
def td (c f i m : R) := -f-i+m*c

theorem continuity (a b c d e f g h i j k l m : R) :
    2*U a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m) + dx a b c d e f g h + dy a b c d i j k l=0 := by
  simp only [ta,tb,tc,td,U,dx,dy]
  grind

theorem first (a b c d e f g h i j k l m : R) :
    N a b c d*dx a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m)-2*U a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m)*X a b c d =
      (2*A a b c d i j k l-dz a b c d e f g h)*Z a b c d -
      (2*m*N a b c d+dy a b c d e f g h-dx a b c d i j k l)*Y a b c d := by
  simp only [ta,tb,tc,td,N,X,Y,Z,U,A,dx,dy,dz]
  grind

theorem second (a b c d e f g h i j k l m : R) :
    N a b c d*dy a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m)-2*U a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m)*Y a b c d =
      (2*m*N a b c d+dy a b c d e f g h-dx a b c d i j k l)*X a b c d -
      (2*A a b c d e f g h+dz a b c d i j k l)*Z a b c d := by
  simp only [ta,tb,tc,td,N,X,Y,Z,U,A,dx,dy,dz]
  grind

theorem third (a b c d e f g h i j k l m : R) :
    N a b c d*dz a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m)-2*U a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m)*Z a b c d =
      (2*A a b c d e f g h+dz a b c d i j k l)*Y a b c d -
      (2*A a b c d i j k l-dz a b c d e f g h)*X a b c d := by
  simp only [ta,tb,tc,td,N,X,Y,Z,U,A,dz]
  grind

theorem temporal (a b c d e f g h i j k l m : R) :
    -2*N a b c d*A a b c d (ta b g l m) (tb a h k m) (tc d e j m) (td c f i m) =
      (2*A a b c d e f g h+dz a b c d i j k l)*X a b c d +
      (2*A a b c d i j k l-dz a b c d e f g h)*Y a b c d +
      (2*m*N a b c d+dy a b c d e f g h-dx a b c d i j k l)*Z a b c d := by
  simp only [ta,tb,tc,td,N,X,Y,Z,A,dx,dy,dz]
  grind

theorem solved (x y z p q u v w : R) (a : u=q*z) (b : v= -p*z)
    (c : w=p*y-q*x) :
    -v=p*z ∧ u=q*z ∧ u*x+v*y+w*z=0 := by grind

theorem gram (x y z p q : R) :
    (q*z)^2+(-p*z)^2+(p*y-q*x)^2 =
      (p^2+q^2)*(x^2+y^2+z^2)-(p*x+q*y)^2 := by grind

theorem lower (x y z p q : R) :
    (q*z)^2+(-p*z)^2+(p*y-q*x)^2-z^2*(p^2+q^2)=(p*y-q*x)^2 := by grind

theorem along (x y z : R) :
    (y*z)^2+(-x*z)^2+(x*y-y*x)^2=z^2*(x^2+y^2) := by grind

theorem singular (x y p q h : R) :
    (p+h*x)*y-(q+h*y)*x=p*y-q*x := by grind

-- Constraint on two lifts of a nonvanishing ray solving the same equation.
-- (r I + p sigma_x + q sigma_y) z = 0 implies its Pauli components vanish.
theorem same (a b c d p q r : R)
    (u : r*a+p*c+q*d=0) (v : r*b+p*d-q*c=0)
    (w : r*c+p*a-q*b=0) (t : r*d+p*b+q*a=0) :
    N a b c d*p+r*X a b c d=0 ∧ N a b c d*q+r*Y a b c d=0 ∧
    r*Z a b c d=0 := by
  simp only [N,X,Y,Z]
  grind

theorem strip (a b m k : R) :
    ta b (-k*b) (m*b) m=k*b ∧ tb a (k*a) (m*a) m= -k*a ∧
    tc b (-k*b) (m*b) m=k*b ∧ td a (k*a) (m*a) m= -k*a ∧
    J a b a b (-k*b) (k*a) (-k*b) (k*a)=k*N a b a b := by
  simp only [ta,tb,tc,td,N,J]
  grind

theorem kinetic (k m : R) :
    let vy := 2*m
    let vz := 2*k*vy
    vz=4*m*k ∧ -2*m*vy= -4*m^2 := by grind

end Fibre
#print axioms Fibre.continuity
#print axioms Fibre.first
#print axioms Fibre.second
#print axioms Fibre.third
#print axioms Fibre.temporal
#print axioms Fibre.solved
#print axioms Fibre.gram
#print axioms Fibre.lower
#print axioms Fibre.along
#print axioms Fibre.singular
#print axioms Fibre.same
#print axioms Fibre.strip
#print axioms Fibre.kinetic
