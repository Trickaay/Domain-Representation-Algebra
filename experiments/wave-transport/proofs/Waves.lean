import Std
namespace Waves
open Lean.Grind
set_option maxHeartbeats 1200000

section
variable {R : Type} [CommRing R]

/-- Opposite rotations of F = a+ib and R = c+id. The input pair (u,v)
    specifies the calibrated displacement (cos θ, sin θ). -/
def re (a b c d u v : R) := a*u - b*v + (c*u + d*v)
def im (a b c d u v : R) := a*v + b*u + (d*u - c*v)
def pow2 (a b : R) := a*a + b*b
def nn (a b c d : R) := pow2 a b + pow2 c d
def xx (a b c d : R) := 2*(a*c + b*d)
def yy (a b c d : R) := 2*(a*d - b*c)
def zz (a b c d : R) := pow2 a b - pow2 c d

theorem halfSeparately (a b c d : R) :
    re a b c d (-1) 0 = -(a+c) ∧ im a b c d (-1) 0 = -(b+d) ∧
    pow2 (re a b c d (-1) 0) (im a b c d (-1) 0) = pow2 (a+c) (b+d) := by
  unfold re im pow2
  grind

theorem blindHalf (a b c d r s : R) :
    (a+r)+(c-r) = a+c ∧ (b+s)+(d-s) = b+d ∧
    re (a+r) (b+s) (c-r) (d-s) (-1) 0 = re a b c d (-1) 0 ∧
    im (a+r) (b+s) (c-r) (d-s) (-1) 0 = im a b c d (-1) 0 := by
  unfold re im
  grind

theorem powerSpan (a b c d u v : R) :
    pow2 (re a b c d u v) (im a b c d u v) =
      (u*u + v*v)*nn a b c d + (u*u - v*v)*xx a b c d + (2*u*v)*yy a b c d := by
  unfold nn pow2 re im xx yy
  grind

theorem threePowers (a b c d k : R) (h : 2*k*k=1) :
    pow2 (a+c) (b+d) = nn a b c d + xx a b c d ∧
    pow2 (re a b c d 0 1) (im a b c d 0 1) = nn a b c d - xx a b c d ∧
    pow2 (re a b c d k k) (im a b c d k k) = nn a b c d + yy a b c d := by
  rw [powerSpan,powerSpan]
  have kk : k*k+k*k=1 := by grind
  rw [kk,h]
  unfold nn xx pow2
  grind

theorem directionPort (a b c d u v : R) :
    (a+c)*im a b c d u v - (b+d)*re a b c d u v = v*zz a b c d ∧
    (a+c)*re a b c d u v + (b+d)*im a b c d u v = u*(nn a b c d + xx a b c d) + v*yy a b c d := by
  unfold re im zz nn pow2 xx yy
  grind

theorem quarterSeparately (a b c d : R) :
    (a+c)*im a b c d 0 1 - (b+d)*re a b c d 0 1 = zz a b c d ∧
    (a+c)*re a b c d 0 1 + (b+d)*im a b c d 0 1 = yy a b c d ∧
    a+c+im a b c d 0 1 = 2*a ∧ b+d-re a b c d 0 1 = 2*b ∧
    a+c-im a b c d 0 1 = 2*c ∧ b+d+re a b c d 0 1 = 2*d := by
  unfold re im zz pow2 yy
  grind

theorem localInverse (n x y z h : R) (unit : 2*h=1) :
    h*((n+x)+(n-x))=n ∧ h*((n+x)-(n-x))=x ∧
    (n+y)-h*((n+x)+(n-x))=y ∧ (z+y)-y=z ∧ (z-y)+y=z := by grind

theorem noDirectionAtNode (a b c d : R) (s : a+c=0) (t : b+d=0) :
    zz a b c d = 0 := by
  unfold zz pow2
  grind

/-- Spatial half reversal and orientation reversal have different algebra.
    Negating every hand leaves every adjacent dot and signed area unchanged. -/
theorem unchangedEdges (a b c d : R) :
    (-a)*(-c)+(-b)*(-d) = a*c+b*d ∧ (-a)*(-d)-(-b)*(-c)=a*d-b*c ∧
    c*b-d*a = -(a*d-b*c) := by grind
end

def agree9 (a b c : Option Int) : Option Int :=
  match a,b,c with
  | some x,some y,some z => if x=y ∧ y=z then some x.sign else none
  | _,_,_ => none

theorem register (n : Int) : agree9 (some n) (some n) (some n) = some n.sign := by
  simp [agree9]

theorem withhold (n m : Int) (h : n ≠ m) :
    agree9 (some n) (some m) (some n) = none ∧
    agree9 none (some n) (some n) = none ∧ agree9 (some 0) (some 0) (some 0) = some 0 := by
  simp [agree9,h]

end Waves

#print axioms Waves.halfSeparately
#print axioms Waves.blindHalf
#print axioms Waves.powerSpan
#print axioms Waves.threePowers
#print axioms Waves.directionPort
#print axioms Waves.quarterSeparately
#print axioms Waves.localInverse
#print axioms Waves.noDirectionAtNode
#print axioms Waves.unchangedEdges
#print axioms Waves.register
#print axioms Waves.withhold
