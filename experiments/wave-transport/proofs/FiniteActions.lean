import Std
import Covariance

/- Only two rational SL2 elements are needed on each of the two axes.
   Equality of the diagonal entries of their transformed covariance suffices. -/
namespace FiniteActions
open Lean.Grind Std Covariance
set_option maxHeartbeats 3500000
set_option maxRecDepth 6000
attribute [local instance] Semiring.natCast Ring.intCast

def pop (i : W) : Nat :=
  i.val%2+(i.val/2)%2+(i.val/4)%2+(i.val/8)%2
def one (i : W) : Bool := pop i == 1
def factorA (i : W) : Rat := 2^(2*(4-pop i))
def factorB (i : W) : Rat := 2^(2*pop i)

/-- The four singleton output rows of ((1,1),(0,1)) on four letters.
    Each is the sum over supersets of that singleton. No other row is tested. -/
def upper (a : W → Row) (i : W) : Row := fun r =>
  match i.val with
  | 1 => a 1 r+a 3 r+a 5 r+a 7 r+a 9 r+a 11 r+a 13 r+a 15 r
  | 2 => a 2 r+a 3 r+a 6 r+a 7 r+a 10 r+a 11 r+a 14 r+a 15 r
  | 4 => a 4 r+a 5 r+a 6 r+a 7 r+a 12 r+a 13 r+a 14 r+a 15 r
  | 8 => a 8 r+a 9 r+a 10 r+a 11 r+a 12 r+a 13 r+a 14 r+a 15 r
  | _ => 0

structure Checks (n : Nat) (a : W → Row) : Prop where
  split : ∀ i, factorA i * ip n (a i) (a i) = factorB i * ip n (a i) (a i)
  shear : ∀ i, one i = true → ip n (upper a i) (upper a i) = ip n (a i) (a i)

theorem factorTest : ∀ i : W, balanced i = false → factorA i ≠ factorB i := by
  decide +kernel

theorem off {n : Nat} {a : W → Row} (h : Checks n a) (i : W) (p : balanced i = false) :
    ip n (a i) (a i) = 0 := by
  have e := h.split i
  have eq : (factorA i - factorB i)*ip n (a i) (a i) = 0 := by grind
  have ne := factorTest i p
  rcases Field.of_mul_eq_zero eq with fail | ok
  · grind
  · exact ok

theorem zeros {n : Nat} {a : W → Row} (h : Checks n a)
    (i : W) (r : Nat) (hr : r<n) : raised a i r = 0 := by
  have coarse (j : W) (p : balanced j = false) : a j r = 0 :=
    definite n (a j) (off h j p) r hr
  have move (j : W) (p : one j = true) : upper a j r = 0 := by
    have obs := h.shear j p
    have ub : ∀ j : W, one j = true → balanced j = false := by decide +kernel
    rw [off h j (ub j p)] at obs
    exact definite n (upper a j) obs r hr
  have c0 := coarse 0 (by decide)
  have c1 := coarse 1 (by decide)
  have c2 := coarse 2 (by decide)
  have c4 := coarse 4 (by decide)
  have c7 := coarse 7 (by decide)
  have c8 := coarse 8 (by decide)
  have c11 := coarse 11 (by decide)
  have c13 := coarse 13 (by decide)
  have c14 := coarse 14 (by decide)
  have c15 := coarse 15 (by decide)
  have cases16 : ∀ i : W, i=0 ∨ i=1 ∨ i=2 ∨ i=3 ∨ i=4 ∨ i=5 ∨ i=6 ∨ i=7 ∨
      i=8 ∨ i=9 ∨ i=10 ∨ i=11 ∨ i=12 ∨ i=13 ∨ i=14 ∨ i=15 := by decide +kernel
  rcases cases16 i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · simp [raised] <;> grind
  · have hp := move 1 (by decide)
    simp [raised, upper] at hp ⊢
    grind
  · have hp := move 2 (by decide)
    simp [raised, upper] at hp ⊢
    grind
  · simp [raised] <;> grind
  · have hp := move 4 (by decide)
    simp [raised, upper] at hp ⊢
    grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · have hp := move 8 (by decide)
    simp [raised, upper] at hp ⊢
    grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind
  · simp [raised] <;> grind

theorem symmetry (n : Nat) (v w : Row) : ip n v w = ip n w v := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [ip, ip, ih]
    grind

theorem differential {n : Nat} {a : W → Row} (h : Checks n a) : Slice n a := by
  refine ⟨off h, ?_⟩
  intro i j
  rw [vanish n (raised a i) (a j) (zeros h i), symmetry n (a i) (raised a j),
      vanish n (raised a j) (a i) (zeros h j)]
  grind

structure Both (n : Nat) (a : Tensor) : Prop where
  first : ∀ j, Checks n (fun i => a i j)
  second : ∀ i, Checks n (a i)

theorem sufficient {n : Nat} {a : Tensor} (h : Both n a) : Descent n a :=
  ⟨fun j => differential (h.first j), fun i => differential (h.second i)⟩

theorem obstruction {a : Tensor} (h : Both 256 a) :
    (∀ v, ip 256 (a 0 0) v = 0) ∧
    (∃ v : Row, (∃ k, k < 256 ∧ v k ≠ 0) ∧ ∀ i j, ip 256 (a i j) v = 0) :=
  noFullMap (sufficient h)

end FiniteActions

#print axioms FiniteActions.factorTest
#print axioms FiniteActions.off
#print axioms FiniteActions.zeros
#print axioms FiniteActions.symmetry
#print axioms FiniteActions.differential
#print axioms FiniteActions.sufficient
#print axioms FiniteActions.obstruction
