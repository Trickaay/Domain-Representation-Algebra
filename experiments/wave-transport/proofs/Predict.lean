import AngularSample

/- Learn a static multiplier without the radius, chart or loop direction.
   Data are shifted by eight polynomial indices as in AngularSample. -/
namespace Predict
open Lean.Grind Std AngularSample
set_option maxHeartbeats 4000000
set_option maxRecDepth 8000
variable {R : Type} [Field R]

/-- All the inner positive orders are determined on the same extra grid. -/
theorem inner (a b : Nat → R) (base more : List R) (m : Nat)
    (nine : base.length=9) (tags : base.Nodup) (unity : ∀ z ∈ base, z^9=1)
    (len : more.length=7) (unique : more.Nodup)
    (outside : ∀ z ∈ more, z^9≠1) (roots : ∀ z ∈ more, z^more.length= -1)
    (lo : 2≤m) (hi : m≤7)
    (data : ∀ z ∈ base ++ more, ev a z 17=ev b z 17) : a (8+m)=b (8+m) := by
  let r := fun i => a i-b i
  have h : ∀ z ∈ base ++ more, ev r z 17=0 := by
    intro z hz
    unfold r
    rw [difference, data z hz]
    grind
  have basezero : ∀ z ∈ base, ev (native r) z 9=0 := by
    intro z hz
    have eq := h z (List.mem_append.mpr (.inl hz))
    rw [decompose,unity z hz] at eq
    grind
  have folded := uniqueness _ _ _ nine tags basezero
  have residual : ∀ z ∈ more, ev (upper r) z 8=0 := by
    intro z hz
    have eq := h z (List.mem_append.mpr (.inr hz))
    rw [decompose,silent _ z 9 folded] at eq
    have p : (z^9-1)*ev (upper r) z 8=0 := by grind
    rcases Field.of_mul_eq_zero p with q|q
    · exact False.elim (outside z hz (by grind))
    exact q
  have eq := uniqueness (foldAt (upper r) more.length) more more.length rfl unique
    (fun x hx => (rootReduction (upper r) x more.length (by omega) (by omega)
      (roots x hx)).trans (residual x hx)) (m-1) (by omega)
  have hh : ¬ more.length+(m-1)<8 := by omega
  simp only [foldAt,hh,↓reduceIte,upper,show m-1+9=8+m by omega,r] at eq
  grind

def ratio (a b c d : R) := (d*a)*(b*c)⁻¹

theorem cross (a b c d g h : R) (j : Nat)
    (low : c=h*g^j*a) (high : d=h*g^(j+1)*b) : d*a=g*(b*c) := by
  rw [low,high,Semiring.pow_succ]
  grind

theorem read (a b c d g : R) (den : b*c≠0)
    (law : d*a=g*(b*c)) : ratio a b c d=g := by
  have e := Field.inv_mul_cancel den
  rw [ratio,law]
  grind

theorem calibration (a b c d g h : R) (j : Nat)
    (low : c=h*g^j*a) (high : d=h*g^(j+1)*b)
    (den : b*c≠0) : ratio a b c d=g :=
  read a b c d g den (cross a b c d g h j low high)

theorem unique (a b c d g h : R) (den : b*c≠0)
    (p : d*a=g*(b*c)) (q : d*a=h*(b*c)) : g=h :=
  (read a b c d g den p).symm.trans (read a b c d h den q)

/-- The recovered unit and its inverse propagate both signed orders. -/
def rotateOrder (g x : R) (negative : Bool) (j : Nat) :=
  (if negative then g⁻¹ else g)^j*x

theorem forecast (a b c d g h x : R) (negative : Bool) (j : Nat)
    (low : c=h*g^6*a) (high : d=h*g^7*b) (den : b*c≠0) :
    rotateOrder (ratio a b c d) x negative j=rotateOrder g x negative j := by
  rw [calibration a b c d g h 6 low high den]

theorem inverseTurns (g x : R) (j : Nat) (nz : g≠0) :
    rotateOrder g (rotateOrder g x false j) true j=x := by
  simp only [rotateOrder,↓reduceIte,Bool.false_eq_true]
  induction j with
  | zero => rw [Semiring.pow_zero,Semiring.pow_zero]; grind
  | succ j ih =>
    have r := Field.inv_mul_cancel nz
    rw [Semiring.pow_succ,Semiring.pow_succ]
    grind

theorem zeroOrder (g x : R) (negative : Bool) : rotateOrder g x negative 0=x := by
  rw [rotateOrder,Semiring.pow_zero]
  grind

theorem missing (b d g : R) : d*0=g*(b*0) := by grind

theorem relativeGain (a b c d g h r : R)
    (low : c=h*g^6*a) (high : d=r*h*g^7*b) (den : b*c≠0) :
    ratio a b c d=r*g := by
  apply read a b c d (r*g) den
  rw [low,high,show (7:Nat)=6+1 by decide,Semiring.pow_succ]
  grind

end Predict

#print axioms Predict.inner
#print axioms Predict.cross
#print axioms Predict.read
#print axioms Predict.calibration
#print axioms Predict.unique
#print axioms Predict.forecast
#print axioms Predict.inverseTurns
#print axioms Predict.zeroOrder
#print axioms Predict.missing
#print axioms Predict.relativeGain
