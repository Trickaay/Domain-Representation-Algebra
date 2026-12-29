import Std
import FiniteActions

/- Real finite Fourier coefficients. The constant appears twice, then the
   cosine and sine of each successive positive frequency. The dot product
   is twice the continuous second moment. The passage to Hodge-group
   invariance of that rational tensor is an external hypothesis. -/
namespace Moments
open Lean.Grind Std Covariance
set_option maxHeartbeats 2400000
attribute [local instance] Semiring.natCast Ring.intCast

section
variable {R : Type} [CommRing R]

def gram (a b : Nat → R) : Nat → R
  | 0 => 0
  | n+1 => gram a b n + a (2*n)*b (2*n) + a (2*n+1)*b (2*n+1)

def shifted (u v a : Nat → R) (j : Nat) : R :=
  let n := j/2
  if j%2 = 0 then a (2*n)*u n + a (2*n+1)*v n
  else a (2*n+1)*u n - a (2*n)*v n

theorem rotate (u v a b : Nat → R) (unit : ∀ j, u j*u j+v j*v j=1) (n : Nat) :
    gram (shifted u v a) (shifted u v b) n = gram a b n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have p := congrArg (fun x => x * (a (2*n)*b (2*n)+a (2*n+1)*b (2*n+1))) (unit n)
    rw [gram,gram,ih]
    simp only [shifted,show (2*n)/2=n by omega,show (2*n+1)/2=n by omega,
      show (2*n)%2=0 by omega,show (2*n+1)%2=1 by omega]
    grind

/-- With u 0 = 1 and v 0 = 0 both copies of the constant stay unchanged. -/
theorem constant (u v a : Nat → R) (h : u 0 = 1) (k : v 0 = 0) :
    shifted u v a 0 = a 0 ∧ shifted u v a 1 = a 1 := by
  simp [shifted, h, k] <;> grind

theorem momentCondition {I : Type} (u v : Nat → R) (unit : ∀ j, u j*u j+v j*v j=1)
    (a moved : I → Nat → R) (equiv : ∀ i, moved i = shifted u v (a i))
    (n : Nat) (i j : I) :
    gram (moved i) (moved j) n = gram (a i) (a j) n := by
  rw [equiv, equiv, rotate u v _ _ unit]
end

def even : Row := fun j => if j%2 = 0 then 1 else 0
def origin (a : Row) : Nat → Rat
  | 0 => 0
  | n+1 => origin a n + a (2*n)

theorem twiceMoment (a b : Row) (n : Nat) : gram a b n = ip (2*n) a b := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [show 2*(n+1) = 2*n+1+1 by omega,ip,ip,gram,ih]

theorem value (a : Row) (n : Nat) : origin a n = ip (2*n) a even := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [show 2*(n+1) = 2*n+1+1 by omega,ip,ip,origin,ih]
    simp only [even,show (2*n)%2=0 by omega,show (2*n+1)%2=1 by omega]
    grind

/-- If the two group tests hold for every factor slice of this moment
    matrix, the value at phase zero has the two-by-two form. -/
theorem polynomialImage {n : Nat} {a : Tensor} (h : FiniteActions.Both (2*n) a) (i j : W) :
    origin (a i j) n =
    fill (fill (origin (a 3 3) n) (origin (a 3 5) n) j)
         (fill (origin (a 5 3) n) (origin (a 5 5) n) j) i := by
  simp only [value]
  exact fourResponses (FiniteActions.sufficient h) even i j

theorem higherAlias : 12%9 = 3%9 ∧ 12%25 ≠ 3%25 ∧ 2*12 < 25 := by decide

end Moments

#print axioms Moments.rotate
#print axioms Moments.constant
#print axioms Moments.momentCondition
#print axioms Moments.twiceMoment
#print axioms Moments.value
#print axioms Moments.polynomialImage
#print axioms Moments.higherAlias
