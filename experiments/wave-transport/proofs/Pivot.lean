import Std
namespace Pivot
open Lean.Grind
set_option maxHeartbeats 1500000

variable {R : Type} [Field R]
abbrev Table (R : Type) := Nat → R
abbrev Row (R : Type) := Table R → R
def Agree (b : List (Row R)) (x y : Table R) := ∀ a ∈ b, a x = a y
def Predictable (b : List (Row R)) (u : Row R) := ∀ x y, Agree b x y → u x = u y

/-- One fraction-free elimination and any exact nonzero common rescaling.
    No hypothesis about the sensor labels or the unknown coordinates. -/
theorem elimination (u v saved : Row R) (s z divisor : R) (hs : s ≠ 0) (hd : divisor ≠ 0)
    (eq : ∀ t, divisor*v t = s*u t - z*saved t)
    (x y : Table R) (same : saved x = saved y) : u x = u y ↔ v x = v y := by
  have ex := eq x
  have ey := eq y
  constructor
  · intro h
    have k : divisor*(v x - v y) = 0 := by grind
    rcases Field.of_mul_eq_zero k with a | a
    · contradiction
    · grind
  · intro h
    have k : s*(u x - u y) = 0 := by grind
    rcases Field.of_mul_eq_zero k with a | a
    · contradiction
    · grind

/-- Relate a new offer to its final reduced row through already stored pivots. -/
inductive Reduction (b : List (Row R)) : Row R → Row R → Prop
  | refl (u) : Reduction b u u
  | step {u v w} (earlier : Reduction b u v) (saved : Row R) (member : saved ∈ b)
      (s z d : R) (a : s ≠ 0) (h : d ≠ 0)
      (equation : ∀ t, d*w t = s*v t - z*saved t) : Reduction b u w

theorem preserves (b : List (Row R)) (u v : Row R) (reduce : Reduction b u v)
    (x y : Table R) (same : Agree b x y) : u x = u y ↔ v x = v y := by
  induction reduce with
  | refl => rfl
  | step _ p member s z d hs hd eq ih =>
    exact ih.trans (elimination _ _ p s z d hs hd eq x y (same p member))

theorem skip (b : List (Row R)) (u : Row R) (reduce : Reduction b u (fun _ => 0)) :
    Predictable b u := by
  intro x y same
  exact (preserves b _ _ reduce x y same).mpr rfl

/-- A nonzero residual can separate two inputs left indistinguishable by
    the old ledger. A different value in this direction is genuinely useful. -/
theorem ask (b : List (Row R)) (u v : Row R) (reduce : Reduction b u v)
    (x y : Table R) (same : Agree b x y) (different : v x ≠ v y) : ¬Predictable b u := by
  intro f
  exact different ((preserves b u v reduce x y same).mp (f x y same))

theorem span (b : List (Row R)) (u v : Row R) (reduce : Reduction b u v)
    (x y : Table R) : Agree (u::b) x y ↔ Agree (v::b) x y := by
  have h (r : Row R) : Agree (r::b) x y ↔ r x = r y ∧ Agree b x y := by
    simp [Agree]
  rw [h,h]
  constructor
  · rintro ⟨e,k⟩
    exact ⟨(preserves b _ _ reduce x y k).mp e,k⟩
  · rintro ⟨e,k⟩
    exact ⟨(preserves b _ _ reduce x y k).mpr e,k⟩

omit [Field R] in
/-- Any full set of triangular pivots separates its table. An equation
    at i only uses that slot and entries with strictly higher index. -/
theorem backsolve (n : Nat) (x y : Table R)
    (pivot : ∀ i, i<n → (∀ j, i<j → j<n → x j = y j) → x i = y i) :
    ∀ i, i<n → x i = y i := by
  have h : ∀ k, ∀ i, i<n → n ≤ i+k → x i = y i := by
    intro k
    induction k with
    | zero => intro i a c; omega
    | succ k ih =>
      intro i a c
      exact pivot i a fun j p q => ih j q (by omega)
  intro i p
  exact h n i p (by omega)

/-- A row whose index is free has a separating witness when no prior row
    contains lower slots and the already solved larger slots agree. -/
theorem nonzeroPivot (s a x y : R) (ns : s ≠ 0) (different : x ≠ y) :
    s*x+a ≠ s*y+a := by
  intro e
  have t : s*(x-y) = 0 := by grind
  rcases Field.of_mul_eq_zero t with h | h
  · contradiction
  · grind

end Pivot

#print axioms Pivot.elimination
#print axioms Pivot.preserves
#print axioms Pivot.skip
#print axioms Pivot.ask
#print axioms Pivot.span
#print axioms Pivot.backsolve
#print axioms Pivot.nonzeroPivot
