import Std

/- Power-visible and full coordinate bounds on positive mixtures of products.
   The mass of a shot includes the four local total powers. -/
namespace Cone
open Lean.Grind Std
set_option maxHeartbeats 2000000
attribute [local instance] Semiring.natCast Ring.intCast

structure State (R : Type) where
  x : R
  y : R
  z : R

structure Diagonal (R : Type) where
  n : R
  x : R
  y : R
  z : R

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R]
  [IsLinearOrder R] [OrderedRing R]

def valid (s : State R) : Prop := s.x^2 + s.y^2 + s.z^2 ≤ 1

theorem component (s : State R) (h : valid s) :
    s.x^2 ≤ 1 ∧ s.y^2 ≤ 1 ∧ s.z^2 ≤ 1 := by
  have hx := OrderedRing.sq_nonneg (a := s.x)
  have hy := OrderedRing.sq_nonneg (a := s.y)
  have hz := OrderedRing.sq_nonneg (a := s.z)
  unfold valid at h
  grind

theorem pair (a b : R) (ha : a^2 ≤ 1) (hb : b^2 ≤ 1) :
    2*(a*b)^2 ≤ a^2+b^2 := by
  have x := OrderedRing.mul_nonneg (OrderedRing.sq_nonneg (a := a))
    (show 0 ≤ 1-b^2 by grind)
  have y := OrderedRing.mul_nonneg (OrderedRing.sq_nonneg (a := b))
    (show 0 ≤ 1-a^2 by grind)
  grind

theorem single (a b c d : R) (ha : a^2 ≤ 1) (hb : b^2 ≤ 1)
    (hc : c^2 ≤ 1) (hd : d^2 ≤ 1) :
    4*(a*b*c*d) ≤ a^2+b^2+c^2+d^2 := by
  have h := OrderedRing.sq_nonneg (a := a*b-c*d)
  have u := pair a b ha hb
  have v := pair c d hc hd
  grind

theorem products (a b c d : State R) (ha : valid a) (hb : valid b)
    (hc : valid c) (hd : valid d) :
    let x := a.x*b.x*c.x*d.x
    let y := a.y*b.y*c.y*d.y
    let z := a.z*b.z*c.z*d.z
    x+y ≤ 1 ∧ x+y+z ≤ 1 := by
  obtain ⟨xa,ya,za⟩ := component a ha
  obtain ⟨xb,yb,zb⟩ := component b hb
  obtain ⟨xc,yc,zc⟩ := component c hc
  obtain ⟨xd,yd,zd⟩ := component d hd
  have x := single _ _ _ _ xa xb xc xd
  have y := single _ _ _ _ ya yb yc yd
  have z := single _ _ _ _ za zb zc zd
  have au := OrderedRing.sq_nonneg (a := a.z)
  have bu := OrderedRing.sq_nonneg (a := b.z)
  have cu := OrderedRing.sq_nonneg (a := c.z)
  have du := OrderedRing.sq_nonneg (a := d.z)
  unfold valid at *
  grind

inductive Mixture : Diagonal R → Prop where
  | zero : Mixture ⟨0,0,0,0⟩
  | shot (a b c d : State R) (t : R) (q : Diagonal R)
      (ha : valid a) (hb : valid b) (hc : valid c) (hd : valid d)
      (pos : 0 ≤ t) (prev : Mixture q) :
      Mixture ⟨q.n+t, q.x+t*(a.x*b.x*c.x*d.x), q.y+t*(a.y*b.y*c.y*d.y),
                    q.z+t*(a.z*b.z*c.z*d.z)⟩

theorem bound {q : Diagonal R} (m : Mixture q) :
    q.x+q.y ≤ q.n ∧ q.x+q.y+q.z ≤ q.n := by
  induction m with
  | zero => simp; grind
  | shot a b c d t q ha hb hc hd pos prev ih =>
    obtain ⟨p,r⟩ := products a b c d ha hb hc hd
    have u := OrderedRing.mul_nonneg pos
      (show 0 ≤ 1-(a.x*b.x*c.x*d.x+a.y*b.y*c.y*d.y) by grind)
    have v := OrderedRing.mul_nonneg pos
      (show 0 ≤ 1-(a.x*b.x*c.x*d.x+a.y*b.y*c.y*d.y+a.z*b.z*c.z*d.z) by grind)
    grind

/-- Only the upper error at NNNN and the lower errors at the spatial words are needed. -/
theorem powerGap {q : Diagonal R} (m : Mixture q) (s e : R)
    (hn : q.n ≤ s+e) (hx : s-e ≤ q.x) (hy : s-e ≤ q.y) :
    q.n ≤ 4*e := by
  have := (bound m).1
  grind

theorem fullGap {q : Diagonal R} (m : Mixture q) (s e : R)
    (hn : q.n ≤ s+e) (hx : s-e ≤ q.x) (hy : s-e ≤ q.y) (hz : s-e ≤ q.z) :
    q.n ≤ 3*e := by
  have := (bound m).2
  grind

theorem powerExclusion {q : Diagonal R} (m : Mixture q) (active : 0 < q.n) :
    ¬ (q.n = q.x ∧ q.n = q.y) := by
  have := (bound m).1
  grind

theorem endpoints :
    (1:Rat) - 3/4 = 1/4 ∧ 3/4-1/2 = (1:Rat)/4 ∧
    (1:Rat) - 2/3 = 1/3 ∧ 2/3-1/3 = (1:Rat)/3 := by decide +kernel

end Cone

#print axioms Cone.component
#print axioms Cone.pair
#print axioms Cone.single
#print axioms Cone.products
#print axioms Cone.bound
#print axioms Cone.powerGap
#print axioms Cone.fullGap
#print axioms Cone.powerExclusion
#print axioms Cone.endpoints
