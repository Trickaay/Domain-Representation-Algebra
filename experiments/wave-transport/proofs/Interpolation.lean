import Std
import Counting

namespace Interpolation
open Lean.Grind Std
set_option maxHeartbeats 6000000
set_option maxRecDepth 16000

section
variable {R : Type} [Field R]

/-- A scalar response for a single angular weight block. -/
def moment (x c : Nat → R) (k : Nat) : List Nat → R
  | [] => 0
  | i :: t => c i * (x i)^k + moment x c k t

theorem subtract (x c : Nat → R) (k : Nat) (l : List Nat) (z : R) :
    moment x (fun i => (x i-z)*c i) k l = moment x c (k+1) l - z * moment x c k l := by
  induction l with
  | nil => simp [moment]; grind
  | cons j t ih =>
    rw [moment, ih, moment, moment, Semiring.pow_succ]
    grind

theorem silent (x c : Nat → R) (l : List Nat) (h : ∀ i ∈ l, c i=0) (k : Nat) :
    moment x c k l = 0 := by
  induction l with
  | nil => rfl
  | cons j t ih =>
    rw [moment, h j (by simp), ih (by intro i hi; exact h i (by simp [hi]))]
    grind

/-- The Vandermonde implication. No determinant formula is assumed. -/
theorem vandermonde (x c : Nat → R) (l : List Nat) (distinct : (l.map x).Nodup)
    (observed : ∀ k, k < l.length → moment x c k l = 0) :
    ∀ i ∈ l, c i = 0 := by
  induction l generalizing c with
  | nil => simp
  | cons j t ih =>
    rw [List.map_cons, List.nodup_cons] at distinct
    let d : Nat → R := fun i => (x i-x j)*c i
    have hd (k : Nat) (short : k < t.length) : moment x d k t = 0 := by
      have eq := subtract x c k (j::t) (x j)
      rw [observed _ (by simp; omega), observed _ (by simp; omega), moment] at eq
      change (x j - x j)*c j*x j^k + moment x d k t = _ at eq
      grind
    have rest : ∀ i ∈ t, c i = 0 := by
      intro i hi
      have r := ih d distinct.2 hd i hi
      dsimp [d] at r
      rcases Field.of_mul_eq_zero r with bad | good
      · have eq : x i = x j := by grind
        exact False.elim (distinct.1 (List.mem_map.mpr ⟨i,hi,eq⟩))
      · exact good
    have head := observed 0 (by simp)
    rw [moment, silent x c t rest, Semiring.pow_zero] at head
    intro i hi
    rcases List.mem_cons.mp hi with e | p
    · subst i
      grind
    · exact rest i p

theorem bound70 (x c : Nat → R) (l : List Nat) (distinct : (l.map x).Nodup)
    (size : l.length ≤ 70) (observed : ∀ k, k < 70 → moment x c k l = 0) :
    ∀ i ∈ l, c i = 0 :=
  vandermonde x c l distinct (fun k h => observed k (by omega))
end

abbrev Gaussian := Int × Int
def mul (x y : Gaussian) : Gaussian :=
  (x.1*y.1-x.2*y.2, x.1*y.2+x.2*y.1)
def choice (k : Nat) (a b : Int) : Gaussian :=
  match k with
  | 0 => (1,0)
  | 1 => (a,b)
  | 2 => (a,-b)
  | _ => (a*a+b*b,0)
def node (i : Nat) : Gaussian :=
  mul (mul (choice (Counting.digit i 64) 2 1) (choice (Counting.digit i 16) 3 2))
      (mul (choice (Counting.digit i 4) 4 1) (choice (Counting.digit i 1) 5 2))

theorem distinctNodes : (Counting.words.map node).Nodup := by decide +kernel

theorem maximumBlock :
    (Counting.dims.all fun n => n ≤ 70) = true ∧ 70 ∈ Counting.dims := by
  rw [Counting.weights]
  decide

end Interpolation

#print axioms Interpolation.subtract
#print axioms Interpolation.silent
#print axioms Interpolation.vandermonde
#print axioms Interpolation.bound70
#print axioms Interpolation.distinctNodes
#print axioms Interpolation.maximumBlock
