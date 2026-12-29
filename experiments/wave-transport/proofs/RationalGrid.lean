import Std

namespace RationalGrid
open Lean.Grind Std
attribute [local instance] Semiring.natCast Ring.intCast
set_option maxHeartbeats 8000000
set_option maxRecDepth 16000

def powers (x y : Int) : Nat → Int × Int
  | 0 => (1,0)
  | n+1 => let (a,b) := powers x y n
           (a*x-b*y,a*y+b*x)

/-- t = -4,...,4. The output is multiplied by (1+t^2)^4. -/
def row (i j : Nat) : Int :=
  let t := (i : Int)-4
  let k := (j+1)/2
  let (x,y) := powers (1-t*t) (2*t) k
  (if j = 0 ∨ j%2 = 1 then x else y)*(1+t*t)^(4-k)

def scale : Int := 1290240
def left (i j : Nat) : Int :=
  let m : List (List Int) :=
    [[-17,276,-2156,31612,293370,31612,-2156,276,-17],
     [-36,456,-3696,31416,508200,31416,-3696,456,-36],
     [280,-3024,16016,-94640,0,94640,-16016,3024,-280],
     [8,-64,224,-20608,323120,-20608,224,-64,8],
     [392,-4200,22960,-105448,0,105448,-22960,4200,-392],
     [20,-328,3248,-30520,135800,-30520,3248,-328,20],
     [280,-3024,16016,-54320,0,54320,-16016,3024,-280],
     [25,-340,2380,-11900,29750,-11900,2380,-340,25],
     [100,-1020,4760,-11900,0,11900,-4760,1020,-100]]
  m[i]![j]!

abbrev ZRow := Nat → Int
def combine (a : ZRow) (m : Nat → ZRow) : List Nat → ZRow
  | [] => fun _ => 0
  | i :: t => fun j => a i*m i j + combine a m t j

def ids := List.range 9
def inverse (a b : Nat → ZRow) : Bool :=
  ids.all fun i => ids.all fun j =>
    decide (combine (a i) b ids j = if i = j then scale else 0)

theorem both : inverse left row = true ∧ inverse row left = true := by decide +kernel

theorem eight :
    ((List.range 8).all fun i => combine (row i) left ids 8 == 0) = true ∧
    combine (row 8) left ids 8 = 1290240 := by decide +kernel

theorem unitPoint (t : Int) :
    (1-t*t)*(1-t*t)+(2*t)*(2*t)=(1+t*t)*(1+t*t) := by grind

section
variable {R : Type} [CommRing R]
def lin (a : ZRow) (v : Nat → R) : List Nat → R
  | [] => 0
  | i :: t => (a i : R) * v i + lin a v t

theorem split (a b : ZRow) (k : Int) (v : Nat → R) (t : List Nat) :
    lin (fun j => k*a j+b j) v t = (k : R)*lin a v t + lin b v t := by
  induction t with
  | nil => simp only [lin]; grind
  | cons j t ih =>
    rw [lin, lin, lin, ih, Ring.intCast_add, Ring.intCast_mul]
    grind

theorem empty (a : ZRow) (v : Nat → R) (s : List Nat) (h : ∀ i ∈ s, a i=0) :
    lin a v s = 0 := by
  induction s with
  | nil => rfl
  | cons i s ih =>
    rw [lin,h i (by simp), Ring.intCast_zero, ih (fun j m => h j (by simp [m]))]
    grind

theorem compose (a : ZRow) (m : Nat → ZRow) (v : Nat → R) (s t : List Nat) :
    lin a (fun i => lin (m i) v t) s = lin (combine a m s) v t := by
  induction s with
  | nil => exact (empty _ _ _ (by intros; rfl)).symm
  | cons i s ih =>
    simp only [lin,combine,ih,split]

theorem one (a : ZRow) (v : Nat → R) (s : List Nat) (i : Nat)
    (u : s.Nodup) (mem : i ∈ s)
    (h : ∀ j ∈ s, a j = if i=j then scale else 0) :
    lin a v s = (scale : R)*v i := by
  induction s with
  | nil => simp at mem
  | cons j t ih =>
    rw [List.nodup_cons] at u
    rw [lin, h j (by simp)]
    by_cases e : i=j
    · subst j
      have z : ∀ k ∈ t, a k = 0 := by
        intro k hk
        have ne : i≠k := fun eq => u.1 (eq.symm ▸ hk)
        rw [h k (by simp [hk]), ite_eq_right ne]
      rw [ite_eq_left rfl, empty a v t z]
      grind
    · have m := (List.mem_cons.mp mem).resolve_left e
      rw [ite_eq_right e, Ring.intCast_zero, ih u.2 m (fun k hk => h k (by simp [hk]))]
      grind

/-- Scaled recovery in any commutative ring. Divide only where the
    scale is a unit, in particular over the rational or real numbers. -/
theorem recover (v : Nat → R) (i : Nat) (hi : i < 9) :
    lin (left i) (fun j => lin (row j) v ids) ids = (scale : R)*v i := by
  have mem : i ∈ ids := List.mem_range.mpr hi
  rw [compose]
  apply one _ v ids i List.nodup_range mem
  intro j hj
  have h := List.all_eq_true.mp (List.all_eq_true.mp both.1 i mem) j hj
  simpa using h
end
end RationalGrid

#print axioms RationalGrid.both
#print axioms RationalGrid.eight
#print axioms RationalGrid.unitPoint
#print axioms RationalGrid.split
#print axioms RationalGrid.empty
#print axioms RationalGrid.compose
#print axioms RationalGrid.one
#print axioms RationalGrid.recover
