import Std
import Walk

/- A conditional no-period lemma. Specialization is a relation on the
   chosen subring, never a map on the whole complex field. The reductions
   on the path ring are justified separately in the manuscript. -/
namespace Orbit
open Lean.Grind Std Walk
set_option maxHeartbeats 25000000
set_option maxRecDepth 30000

def units : Bool := (List.range 241).all fun a =>
  decide (a = 0 ∨ (a * a^239)%241 = 1)

theorem inverses : units = true := by decide +kernel

theorem invert (n : Nat) (h : n%241 ≠ 0) : ∃ k, (n*k)%241 = 1 := by
  have e := List.all_eq_true.mp inverses (n%241) (List.mem_range.mpr (by omega))
  have t : n%241 = 0 ∨ ((n%241)*(n%241)^239)%241 = 1 := by simpa using e
  exact ⟨(n%241)^239, by rw [← Nat.mod_mul_mod]; exact t.resolve_left h⟩

theorem lift (x a : Nat) (h : x^a%prime=1) (k : Nat) : x^(a*k)%prime=1 := by
  rw [Nat.pow_mul, Nat.pow_mod, h, Nat.one_pow]
  rfl

theorem exponent (x n : Nat) (root : x^241%prime=1) (ne : x%prime≠1)
    (period : x^n%prime=1) : n%241=0 := by
  by_cases h : n%241=0
  · exact h
  obtain ⟨k,hk⟩ := invert n h
  have eq := lift x n period k
  have e := Nat.mod_add_div (n*k) 241
  rw [hk] at e
  rw [← e, Nat.pow_add, Nat.pow_one, Nat.mul_mod, lift x 241 root, Nat.mul_one,
    Nat.mod_mod] at eq
  exact False.elim (ne eq)

def good (z : Nat) := decide ((z^18)^241%prime=1 ∧ (z^18)%prime≠1)

theorem labels :
    ((nontrivial sphere ++ nontrivial disc ++ nontrivial chain).all good) = true := by
  decide +kernel

theorem forced {z : Nat} (ok : good z = true) (n : Nat) (period : z^n%prime=1) :
    n%241=0 := by
  have t : (z^18)^241%prime=1 ∧ (z^18)%prime≠1 := by simpa [good] using ok
  exact exponent (z^18) n t.1 t.2 (by
    rw [← Nat.pow_mul, Nat.mul_comm]
    exact lift z n period 18)

section
variable {R : Type} [Field R]

structure Reduction (R : Type) [Field R] (p : Nat) where
  atVal : R → Nat → Prop
  zero : atVal 0 0
  one : atVal 1 1
  mul : ∀ {x y a b}, atVal x a → atVal y b → atVal (x*y) (a*b)
  add : ∀ {x y a b}, atVal x a → atVal y b → atVal (x+y) (a+b)
  agree : ∀ {x a b}, atVal x a → atVal x b → a%p=b%p

theorem powers {p : Nat} (s : Reduction R p) {x : R} {a : Nat} (h : s.atVal x a)
    (m : Nat) : s.atVal (x^m) (a^m) := by
  induction m with
  | zero => rw [Semiring.pow_zero, Nat.pow_zero]; exact s.one
  | succ k ih => rw [Semiring.pow_succ, Nat.pow_succ]; exact s.mul ih h

def series (x : R) : Nat → R
  | 0 => 0
  | n+1 => x*series x n+1

theorem telescoping (x : R) (k : Nat) : (x-1)*series x k = x^k-1 := by
  induction k with
  | zero => rw [series, Semiring.pow_zero]; grind
  | succ k ih =>
    have e := congrArg (fun y => x*y) ih
    rw [series, Semiring.pow_succ]
    grind

theorem localSum (s : Reduction R 3) {x : R} (h : s.atVal x 1) (m : Nat) :
    s.atVal (series x m) m := by
  induction m with
  | zero => exact s.zero
  | succ k ih => simpa only [series, Nat.one_mul] using s.add (s.mul h ih) s.one

theorem unwind (s : Reduction R 3) {x : R} (h : s.atVal x 1)
    (p : x^241=1) : x=1 := by
  have t := telescoping x 241
  rw [p] at t
  have e : (x-1)*series x 241 = 0 := by grind
  rcases Field.of_mul_eq_zero e with q | q
  · grind
  · have d := localSum s h 241
    rw [q] at d
    have := s.agree d s.zero
    contradiction

theorem repeated (x : R) (a k : Nat) : x^(a*k) = (x^a)^k := by
  induction k with
  | zero => rw [Nat.mul_zero, Semiring.pow_zero, Semiring.pow_zero]
  | succ k ih => rw [Nat.mul_succ, Semiring.pow_add, ih, Semiring.pow_succ]

theorem infinite (s : Reduction R 3) (t : Reduction R prime) {g : R} {z : Nat}
    (a : s.atVal g 1) (b : t.atVal g z) (ok : good z = true)
    (n : Nat) (pos : 0<n) : g^n≠1 := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    intro eq
    have r := powers t b n
    rw [eq] at r
    have div := forced ok n (t.agree r t.one)
    have d : n = (n/241)*241 := by omega
    have w := powers s a (n/241)
    rw [Nat.one_pow] at w
    have small := unwind s w (by rw [← repeated, ← d]; exact eq)
    exact ih (n/241) (by omega) (by omega) small
end
end Orbit

#print axioms Orbit.inverses
#print axioms Orbit.invert
#print axioms Orbit.lift
#print axioms Orbit.exponent
#print axioms Orbit.labels
#print axioms Orbit.forced
#print axioms Orbit.powers
#print axioms Orbit.telescoping
#print axioms Orbit.localSum
#print axioms Orbit.unwind
#print axioms Orbit.repeated
#print axioms Orbit.infinite
