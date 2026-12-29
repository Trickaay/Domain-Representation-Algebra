import Std
import Limit

/- A purely rational, finite result. No assertion about Hodge groups or periods
   enters the proof. The two hypotheses are explicit rows of the diagonal and
   raising equations on the covariance, separately in each elliptic factor. -/
namespace Covariance
open Lean.Grind Std Lean.Grind.OrderedRing
set_option maxHeartbeats 1800000
set_option maxRecDepth 5000
attribute [local instance] Semiring.natCast Ring.intCast

abbrev Row := Nat → Rat
abbrev W := Fin 16
abbrev Tensor := W → W → Row

def ip : Nat → Row → Row → Rat
| 0, _, _ => 0
| n+1, v, w => ip n v w + v n * w n

theorem positive (n : Nat) (a : Row) : 0 ≤ ip n a a := by
  induction n with
  | zero => simp [ip]
  | succ n ih =>
    rw [ip]
    have h : 0 ≤ a n * a n := by
      by_cases p : 0 ≤ a n
      · exact mul_nonneg p p
      · exact mul_nonneg_of_nonpos_of_nonpos (by grind) (by grind)
    grind

theorem definite (n : Nat) (a : Row) (h : ip n a a = 0) :
    ∀ k, k < n → a k = 0 := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [ip] at h
    have hn := positive n a
    have hz : a n = 0 := by
      by_cases s : a n > 0
      · have := mul_pos s s
        grind
      · by_cases u : a n < 0
        · have := mul_pos_of_neg_of_neg u u
          grind
        · grind
    intro k hk
    by_cases k' : k = n
    · exact k' ▸ hz
    · exact ih (by rw [hz] at h; grind) k (by omega)

theorem vanish (n : Nat) (a b : Row) (h : ∀ k, k < n → a k = 0) :
    ip n a b = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [ip, ih (fun k hk => h k (by omega)), h n (by omega)]
    grind

def add3 (a b c : Row) : Row := fun k => a k + b k + c k

theorem right3 (n : Nat) (v a b c : Row) :
    ip n v (add3 a b c) = ip n v a + ip n v b + ip n v c := by
  induction n with
  | zero => simp [ip]; grind
  | succ n ih =>
    simp only [ip, ih, add3]
    grind

theorem left3 (n : Nat) (v a b c : Row) :
    ip n (add3 a b c) v = ip n a v + ip n b v + ip n c v := by
  induction n with
  | zero => simp [ip]; grind
  | succ n ih =>
    simp only [ip, ih, add3]
    grind

/-- The bit mask names the positions of b among the four letters. -/
def balanced (i : W) : Bool :=
  i == 3 || i == 5 || i == 6 || i == 9 || i == 10 || i == 12

/-- Rows of the raising operator E at all sixteen bit masks. -/
def raised (a : W → Row) (i : W) : Row := fun k =>
  (if i.val%2 = 0 then a ⟨(i.val+1)%16,by omega⟩ k else 0) +
  (if (i.val/2)%2 = 0 then a ⟨(i.val+2)%16,by omega⟩ k else 0) +
  (if (i.val/4)%2 = 0 then a ⟨(i.val+4)%16,by omega⟩ k else 0) +
  (if (i.val/8)%2 = 0 then a ⟨(i.val+8)%16,by omega⟩ k else 0)

structure Slice (n : Nat) (a : W → Row) : Prop where
  diagonal : ∀ i, balanced i = false → ip n (a i) (a i) = 0
  raising : ∀ i j, ip n (raised a i) (a j) + ip n (a i) (raised a j) = 0

structure Descent (n : Nat) (a : Tensor) : Prop where
  first : ∀ j, Slice n (fun i => a i j)
  second : ∀ i, Slice n (a i)

theorem singleton {n : Nat} {a : W → Row} (h : Slice n a)
    (i b c d : W) (unbal : balanced i = false)
    (spec : raised a i = add3 (a b) (a c) (a d)) (v : Row) :
    ip n (a b) v + ip n (a c) v + ip n (a d) v = 0 := by
  have zi := definite n (a i) (h.diagonal i unbal)
  have perp (j : W) : ip n (raised a i) (a j) = 0 := by
    have e := h.raising i j
    rw [vanish n (a i) (raised a j) zi] at e
    grind
  have z : ip n (raised a i) (raised a i) = 0 := by
    have e := right3 n (raised a i) (a b) (a c) (a d)
    rw [←spec, perp b, perp c, perp d] at e
    grind
  have result := vanish n (raised a i) v (definite n (raised a i) z)
  rw [spec, left3] at result
  exact result

theorem fourStars {n : Nat} {a : W → Row} (h : Slice n a) (v : Row) :
    (ip n (a 3) v + ip n (a 5) v + ip n (a 9) v = 0) ∧
    (ip n (a 3) v + ip n (a 6) v + ip n (a 10) v = 0) ∧
    (ip n (a 5) v + ip n (a 6) v + ip n (a 12) v = 0) ∧
    (ip n (a 9) v + ip n (a 10) v + ip n (a 12) v = 0) := by
  refine ⟨singleton h 1 3 5 9 (by decide) ?_ v,
          singleton h 2 3 6 10 (by decide) ?_ v,
          singleton h 4 5 6 12 (by decide) ?_ v,
          singleton h 8 9 10 12 (by decide) ?_ v⟩
  all_goals
    funext k
    simp [raised, add3] <;> grind

/-- Positions 12,34 have entry x, 13,24 entry y, 14,23 entry -x-y. -/
def fill (x y : Rat) (i : W) : Rat :=
  if i = 3 ∨ i = 12 then x else
  if i = 5 ∨ i = 10 then y else
  if i = 6 ∨ i = 9 then -x-y else 0

theorem sliceFormula {n : Nat} {a : W → Row} (h : Slice n a) (v : Row) (i : W) :
    ip n (a i) v = fill (ip n (a 3) v) (ip n (a 5) v) i := by
  have hs := fourStars h v
  by_cases b : balanced i = false
  · rw [vanish n (a i) v (definite n (a i) (h.diagonal i b))]
    simp [balanced] at b
    unfold fill
    grind
  · simp [balanced] at b
    unfold fill
    grind

/-- This is a factorization through four coordinates, for any number of inputs. -/
theorem fourResponses {n : Nat} {a : Tensor} (h : Descent n a) (v : Row) (i j : W) :
    ip n (a i j) v =
      fill (fill (ip n (a 3 3) v) (ip n (a 3 5) v) j)
           (fill (ip n (a 5 3) v) (ip n (a 5 5) v) j) i := by
  calc
    _ = fill (ip n (a 3 j) v) (ip n (a 5 j) v) i := sliceFormula (h.first j) v i
    _ = _ := by rw [sliceFormula (h.second 3) v j, sliceFormula (h.second 5) v j]

theorem missedOutput {n : Nat} {a : Tensor} (h : Descent n a) (v : Row) :
    ip n (a 0 0) v = 0 := by
  rw [fourResponses h v 0 0]
  simp [fill]

theorem scalarLaw (n : Nat) (a x y : Row) (t : Rat) :
    ip n a (fun i => x i - t * y i) = ip n a x - t * ip n a y := by
  induction n with
  | zero => simp [ip]; grind
  | succ n ih =>
    simp only [ip, ih]
    grind

def probe (n : Nat) (r : Row) : Limit.Row Rat :=
  ⟨ip n r, scalarLaw n r⟩

theorem fillZero (i : W) : fill 0 0 i = 0 := by
  unfold fill
  grind

theorem nontrivialKernel {n : Nat} {a : Tensor} (h : Descent n a) (large : 4 < n) :
    ∃ v : Row, (∃ k, k < n ∧ v k ≠ 0) ∧ ∀ i j, ip n (a i j) v = 0 := by
  let l := [probe n (a 3 3), probe n (a 3 5), probe n (a 5 3), probe n (a 5 5)]
  have size : l.length < (List.range n).length := by simpa [l]
  obtain ⟨v, support, ⟨k, nz⟩, hidden⟩ :=
    Limit.nullDirection l (List.range n) List.nodup_range size
  have hk : k ∈ List.range n := by
    exact Classical.byContradiction fun miss => nz (support k miss)
  refine ⟨v, ⟨k, List.mem_range.mp hk, nz⟩, ?_⟩
  have x : ip n (a 3 3) v = 0 := hidden (probe n (a 3 3)) (by simp [l])
  have y : ip n (a 3 5) v = 0 := hidden (probe n (a 3 5)) (by simp [l])
  have z : ip n (a 5 3) v = 0 := hidden (probe n (a 5 3)) (by simp [l])
  have t : ip n (a 5 5) v = 0 := hidden (probe n (a 5 5)) (by simp [l])
  intro i j
  rw [fourResponses h v i j, x, y, z, t, fillZero, fillZero]

theorem noFullMap {a : Tensor} (h : Descent 256 a) :
    (∀ v, ip 256 (a 0 0) v = 0) ∧
    (∃ v : Row, (∃ k, k < 256 ∧ v k ≠ 0) ∧ ∀ i j, ip 256 (a i j) v = 0) :=
  ⟨missedOutput h, nontrivialKernel h (by decide)⟩

end Covariance

#print axioms Covariance.positive
#print axioms Covariance.definite
#print axioms Covariance.vanish
#print axioms Covariance.right3
#print axioms Covariance.left3
#print axioms Covariance.singleton
#print axioms Covariance.fourStars
#print axioms Covariance.sliceFormula
#print axioms Covariance.fourResponses
#print axioms Covariance.missedOutput
#print axioms Covariance.scalarLaw
#print axioms Covariance.fillZero
#print axioms Covariance.nontrivialKernel
#print axioms Covariance.noFullMap
