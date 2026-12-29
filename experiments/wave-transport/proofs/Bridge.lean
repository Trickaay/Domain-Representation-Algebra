import Std

/- All four coordinates use ordinary column order. In wave space they are
   N,X,Y,Z. In the normalized target they are the four entries in row order. -/
namespace Bridge
open Lean.Grind Std
set_option maxHeartbeats 2000000

abbrev V (R : Type) := R × R × R × R
structure Par (R : Type) where
  a : R
  b : R
  c : R
  d : R
  p : R
  q : R

section
variable {R : Type} [CommRing R]

def lift (x : V R) : V R :=
  (x.1+x.2.1, x.2.2.1-x.2.2.2, x.2.2.1+x.2.2.2, x.1-x.2.1)

def unlift (h : R) (m : V R) : V R :=
  (h*(m.1+m.2.2.2), h*(m.1-m.2.2.2), h*(m.2.1+m.2.2.1), h*(m.2.2.1-m.2.1))

def rot (u v : R) (x : V R) : V R :=
  (x.1, u*x.2.1-v*x.2.2.1, v*x.2.1+u*x.2.2.1, x.2.2.2)

/-- R M R^t, with R = ((a,-b),(b,a)). -/
def both (a b : R) (m : V R) : V R :=
  (a*(a*m.1-b*m.2.2.1)-b*(a*m.2.1-b*m.2.2.2),
   b*(a*m.1-b*m.2.2.1)+a*(a*m.2.1-b*m.2.2.2),
   a*(b*m.1+a*m.2.2.1)-b*(b*m.2.1+a*m.2.2.2),
   b*(b*m.1+a*m.2.2.1)+a*(b*m.2.1+a*m.2.2.2))

theorem inverse (h : R) (half : 2*h=1) (x : V R) :
    unlift h (lift x) = x ∧ lift (unlift h x) = x := by
  simp only [unlift, lift, Prod.ext_iff]
  grind

theorem intertwines (a b : R) (unit : a*a+b*b=1) (x : V R) :
    lift (rot (a*a-b*b) (2*a*b) x) = both a b (lift x) := by
  simp only [lift, rot, both, Prod.mk.injEq]
  grind

def act (s : Par R) (x : V R) : V R :=
  (s.a*x.1+s.b*x.2.2.2, s.p*x.2.1-s.q*x.2.2.1,
   s.q*x.2.1+s.p*x.2.2.1, s.c*x.1+s.d*x.2.2.2)

theorem compose (c s u v : R) (x : V R) :
    rot c s (rot u v x) = rot (c*u-s*v) (s*u+c*v) x := by
  simp only [rot, Prod.mk.injEq]
  grind

theorem swapCharts (c s u v : R) (x : V R) :
    rot c s (rot u v x) = rot u v (rot c s x) := by
  rw [compose, compose]
  congr 1 <;> grind

theorem sixCommute (s : Par R) (u v : R) (x : V R) :
    act s (rot u v x) = rot u v (act s x) := by
  simp only [act, rot, Prod.mk.injEq]
  grind

theorem twoAnchors (s t : Par R)
    (equator : act s (1,1,0,0) = act t (1,1,0,0))
    (pole : act s (1,0,0,1) = act t (1,0,0,1)) :
    s = t := by
  cases s
  cases t
  simp only [act, Prod.mk.injEq] at *
  grind

/-- On a single fixed projection (n,z), this perturbation is invisible. -/
theorem oneAnchorRival (s : Par R) (n x y z : R) :
    let t := {s with a := s.a+z, b := s.b-n}
    act t (n,x,y,z) = act s (n,x,y,z) ∧ ((n≠0 ∨ z≠0) → t ≠ s) := by
  dsimp only [act]
  simp only [Prod.mk.injEq]
  constructor
  · grind
  · intro h e
    have ea := congrArg Par.a e
    have eb := congrArg Par.b e
    simp only at ea eb
    grind

def pairing (x y : V R) : R :=
  -x.1*y.2.2.2 + x.2.1*y.2.2.1 + x.2.2.1*y.2.1 - x.2.2.2*y.1

theorem splitForm (n x y z m u v w : R) :
    pairing (lift (n,x,y,z)) (lift (m,u,v,w)) = 2*(-n*m+x*u+y*v-z*w) := by
  unfold pairing lift
  grind

theorem coneDifference (n x y z : R) (h : n*n=x*x+y*y+z*z) :
    pairing (lift (n,x,y,z)) (lift (n,x,y,z)) = -4*z*z := by
  rw [splitForm]
  grind

def leftRight (a b c d p q r s : R) (m : V R) : V R :=
  (p*(a*m.1+b*m.2.2.1)+q*(a*m.2.1+b*m.2.2.2),
   r*(a*m.1+b*m.2.2.1)+s*(a*m.2.1+b*m.2.2.2),
   p*(c*m.1+d*m.2.2.1)+q*(c*m.2.1+d*m.2.2.2),
   r*(c*m.1+d*m.2.2.1)+s*(c*m.2.1+d*m.2.2.2))

theorem framePair (a b c d p q r s : R) (x y : V R) :
    pairing (leftRight a b c d p q r s x) (leftRight a b c d p q r s y) =
    (a*d-b*c)*(p*s-q*r)*pairing x y := by
  unfold pairing leftRight
  grind

theorem removeFrame (a b c d p q r s : R)
    (det1 : a*d-b*c=1) (det2 : p*s-q*r=1) (x y : V R) :
    pairing (leftRight a b c d p q r s x) (leftRight a b c d p q r s y) = pairing x y := by
  rw [framePair, det1, det2]
  grind
end

section
variable {R : Type} [Field R]

/-- Each off-diagonal block of a commuting operator vanishes. This uses
    invertibility of I-R, not an estimate of a small singular value. -/
theorem fixedVector (c s x y : R) (unitGap : (1-c)*(1-c)+s*s ≠ 0)
    (a : c*x-s*y = x) (b : s*x+c*y = y) : x = 0 ∧ y = 0 := by
  have h := Field.inv_mul_cancel unitGap
  have m : ((1-c)*(1-c)+s*s)*x = 0 := by grind
  have n : ((1-c)*(1-c)+s*s)*y = 0 := by grind
  grind

/-- On the rotating plane the only commuting matrices are p I + q J. -/
theorem rotatingBlock (c s a b d f : R) (nonreal : s≠0)
    (one : a*c+b*s = c*a-s*d) (two : -a*s+b*c = c*b-s*f) :
    b = -d ∧ f = a := by
  have h := Field.inv_mul_cancel nonreal
  grind

/-- Cancellation of each noncentral character after taking the covariance.
    For negative exponents first multiply through by the positive power. -/
theorem characterKill (w value : R) (gap : w ≠ 1) (fixed : w*value = value) :
    value = 0 := by
  have ne : w-1 ≠ 0 := by grind
  have := Field.inv_mul_cancel ne
  grind
end

/-- The row-covariance step. The same-row action on the right is an isometry. -/
theorem covariance {I V S : Type} (a moved : I → V) (k : V → V)
    (dot : V → V → S) (turn : ∀ x y, dot (k x) (k y) = dot x y)
    (law : ∀ i, moved i = k (a i)) (i j : I) :
    dot (moved i) (moved j) = dot (a i) (a j) := by
  rw [law, law, turn]

end Bridge

#print axioms Bridge.inverse
#print axioms Bridge.intertwines
#print axioms Bridge.compose
#print axioms Bridge.swapCharts
#print axioms Bridge.sixCommute
#print axioms Bridge.twoAnchors
#print axioms Bridge.oneAnchorRival
#print axioms Bridge.splitForm
#print axioms Bridge.coneDifference
#print axioms Bridge.framePair
#print axioms Bridge.removeFrame
#print axioms Bridge.fixedVector
#print axioms Bridge.rotatingBlock
#print axioms Bridge.characterKill
#print axioms Bridge.covariance
