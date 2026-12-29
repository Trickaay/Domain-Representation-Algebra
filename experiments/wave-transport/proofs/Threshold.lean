import Std

/- The two real products and the real and imaginary parts of a complex product.
   Positive shots include unnormalized rays and points in the closed ball. -/
namespace Threshold
open Lean.Grind Std
set_option maxHeartbeats 3500000
attribute [local instance] Semiring.natCast Ring.intCast

structure Packet (R : Type) where
  plus : R
  minus : R
  re : R
  im : R

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R]
  [IsLinearOrder R] [OrderedRing R]

def leaf (n x y z : R) : Packet R := ⟨n+y,n-y,x,z⟩
def mul (u v : Packet R) : Packet R :=
  ⟨u.plus*v.plus, u.minus*v.minus, u.re*v.re-u.im*v.im, u.re*v.im+u.im*v.re⟩
def add (u v : Packet R) : Packet R :=
  ⟨u.plus+v.plus,u.minus+v.minus,u.re+v.re,u.im+v.im⟩
def smul (t : R) (u : Packet R) : Packet R :=
  ⟨t*u.plus,t*u.minus,t*u.re,t*u.im⟩
def valid (u : Packet R) : Prop :=
  0 ≤ u.plus ∧ 0 ≤ u.minus ∧ u.re^2+u.im^2 ≤ u.plus*u.minus

theorem fromRay {n x y z : R} (hn : 0 ≤ n) (h : x^2+y^2+z^2 ≤ n^2) :
    valid (leaf n x y z) ∧ valid (leaf n x y 0) := by
  have hx := OrderedRing.sq_nonneg (a := x)
  have hz := OrderedRing.sq_nonneg (a := z)
  have hp : 0 ≤ n+y := by
    apply Classical.byContradiction
    intro bad
    have a : 0 < -(n+y) := by grind
    have b : 0 < n-y := by grind
    have := OrderedRing.mul_pos a b
    grind
  have hm : 0 ≤ n-y := by
    apply Classical.byContradiction
    intro bad
    have a : 0 < -(n-y) := by grind
    have b : 0 < n+y := by grind
    have := OrderedRing.mul_pos a b
    grind
  simp only [valid, leaf]
  grind

theorem multiply {u v : Packet R} (a : valid u) (b : valid v) : valid (mul u v) := by
  obtain ⟨p,q,r⟩ := a
  obtain ⟨l,m,t⟩ := b
  have h₁ := OrderedRing.sq_nonneg (a := v.re)
  have h₂ := OrderedRing.sq_nonneg (a := v.im)
  have h := OrderedRing.mul_nonneg (show 0 ≤ u.plus*u.minus-(u.re^2+u.im^2) by grind)
    (show 0 ≤ v.re^2+v.im^2 by grind)
  have k := OrderedRing.mul_nonneg (OrderedRing.mul_nonneg p q)
    (show 0 ≤ v.plus*v.minus-(v.re^2+v.im^2) by grind)
  refine ⟨OrderedRing.mul_nonneg p l, OrderedRing.mul_nonneg q m, ?_⟩
  simp only [mul]
  grind

def test (u : Packet R) : R := u.plus+u.minus-2*u.re

theorem positive {u : Packet R} (a : valid u) : 0 ≤ test u := by
  obtain ⟨p,q,r⟩ := a
  have h := OrderedRing.sq_nonneg (a := u.plus-u.minus)
  have k := OrderedRing.sq_nonneg (a := u.im)
  unfold test
  apply Classical.byContradiction
  intro bad
  have := OrderedRing.mul_pos (show 0 < 2*u.re-(u.plus+u.minus) by grind)
    (show 0 < 2*u.re+(u.plus+u.minus) by grind)
  grind

theorem shot {u v w s : Packet R}
    (a : valid u) (b : valid v) (c : valid w) (d : valid s) :
    0 ≤ test (mul (mul u v) (mul w s)) :=
  positive (multiply (multiply a b) (multiply c d))

inductive Mixture : Packet R → Prop where
  | empty : Mixture ⟨0,0,0,0⟩
  | shot {u v w s prev : Packet R} {t : R}
      (a : valid u) (b : valid v) (c : valid w) (d : valid s) (mass : 0 ≤ t)
      (earlier : Mixture prev) :
      Mixture (add prev (smul t (mul (mul u v) (mul w s))))

theorem mixture {v : Packet R} (a : Mixture v) : 0 ≤ test v := by
  induction a with
  | empty => unfold test; grind
  | shot a b c d mass _ ih =>
    have h := OrderedRing.mul_nonneg mass (shot a b c d)
    simp only [test, add, smul] at *
    grind

theorem exchange (u v : Packet R) : mul u v = mul v u := by
  simp only [mul, Packet.mk.injEq]
  grind

theorem regroup (u v w : Packet R) : mul (mul u v) w = mul u (mul v w) := by
  simp only [mul, Packet.mk.injEq]
  grind

theorem linear (u v w : Packet R) (t : R) :
    mul (add u (smul t v)) w = add (mul u w) (smul t (mul v w)) := by
  simp only [add, smul, mul, Packet.mk.injEq]
  grind

def pair (a b c : R) : Packet R :=
  let n := leaf 1 0 0 (0:R)
  let x := leaf 0 1 0 (0:R)
  let y := leaf 0 0 1 (0:R)
  let z := leaf 0 0 0 (1:R)
  add (mul n n) (add (smul (-a) (add (mul x x) (mul y y)))
    (add (smul b (add (mul n z) (mul z n))) (smul c (mul z z))))

theorem pairValue (a b c : R) : pair a b c = ⟨1-a,1-a,-a-c,0⟩ := by
  simp only [pair, add, leaf, mul, smul, Packet.mk.injEq]
  grind

theorem fullValue (a b c : R) :
    test (mul (pair a b c) (pair a b c)) = 2*(1+c)*(1-2*a-c) := by
  rw [pairValue]
  simp only [test,mul]
  grind

theorem visibleValue (a : R) :
    test (mul (pair a 0 0) (pair a 0 0)) = 2*(1-2*a) := by
  rw [fullValue]
  grind

theorem noOverlap {a b c m : R} (hc : 0 ≤ c) (hm : 0 < m)
    (bad : 1 < 2*a+c) {v : Packet R}
    (value : test v = m*test (mul (pair a b c) (pair a b c))) : ¬ Mixture v := by
  intro h
  have n := mixture h
  rw [fullValue] at value
  have := OrderedRing.mul_pos hm (OrderedRing.mul_pos (show 0 < 2*(1+c) by grind)
    (show 0 < -(1-2*a-c) by grind))
  grind

end Threshold

#print axioms Threshold.fromRay
#print axioms Threshold.multiply
#print axioms Threshold.positive
#print axioms Threshold.shot
#print axioms Threshold.mixture
#print axioms Threshold.exchange
#print axioms Threshold.regroup
#print axioms Threshold.linear
#print axioms Threshold.pairValue
#print axioms Threshold.fullValue
#print axioms Threshold.visibleValue
#print axioms Threshold.noOverlap
