import Std
namespace Rivals
open Lean.Grind
set_option maxHeartbeats 1200000

inductive Axis where
  | N | X | Y | Z
  deriving DecidableEq, Repr
open Axis
abbrev Word := Axis × Axis × Axis × Axis
def blank : Word := (N,N,N,N)

/-- Pure normalized waves along an axis. For the N letter, mix the two Z
    directions with equal sign. Every other letter uses opposite signs. -/
def plus (a j : Axis) : Int := if j=N ∨ j=(if a=N then Z else a) then 1 else 0
def minus (a j : Axis) : Int := if j=N then 1 else -(plus a j)
def amplitude (a : Axis) (positive : Bool) : Int × Int × Int × Int :=
  match a with
  | X => (1,0,if positive then 1 else -1,0)
  | Y => (1,0,0,if positive then 1 else -1)
  | _ => if positive then (1,1,0,0) else (0,0,1,1)
def state (f : Int × Int × Int × Int) (j : Axis) : Int :=
  let (a,b,c,d) := f
  match j with
  | N => a*a+b*b+(c*c+d*d)
  | X => 2*(a*c+b*d)
  | Y => 2*(a*d-b*c)
  | Z => (a*a+b*b)-(c*c+d*d)

theorem realized (a j : Axis) :
    state (amplitude a true) j = 2*plus a j ∧
    state (amplitude a false) j = 2*minus a j := by
  cases a <;> cases j <;> decide +kernel

/-- First sum collects positive parity, second sum collects negative parity.
    A letter N does not change the parity bit. -/
abbrev Pair := Int × Int
def pair (a j : Axis) : Pair :=
  if a=N then (plus a j + minus a j,0) else (plus a j,minus a j)
def append (r s : Pair) : Pair :=
  (r.1*s.1+r.2*s.2, r.1*s.2+r.2*s.1)
def balance (r : Pair) : Int := r.1-r.2
def mass (r : Pair) : Int := r.1+r.2
def table (u v : Word) : Pair :=
  let (a,b,c,d) := u
  let (w,x,y,z) := v
  append (append (pair a w) (pair b x)) (append (pair c y) (pair d z))

theorem localDelta (a j : Axis) : balance (pair a j) = if a=j then 2 else 0 := by
  cases a <;> cases j <;> decide +kernel

theorem appendDiff (r s : Pair) : balance (append r s) = balance r * balance s := by
  unfold balance append
  grind

theorem appendSum (r s : Pair) : mass (append r s) = mass r * mass s := by
  unfold mass append
  grind

theorem total (u : Word) : mass (table u blank) = 16 := by
  have k (a : Axis) : mass (pair a N) = 2 := by cases a <;> decide +kernel
  rcases u with ⟨a,b,c,d⟩
  simp only [blank,table,appendSum,k]
  decide +kernel

/-- All sixteen products expand by the parity convolution. Their signed sum
    vanishes on every other word and is 16 at the chosen one. -/
theorem isolated (u v : Word) : balance (table u v) = if u=v then 16 else 0 := by
  rcases u with ⟨a,b,c,d⟩
  rcases v with ⟨w,x,y,z⟩
  simp only [table,appendDiff,localDelta,Prod.mk.injEq]
  split <;> split <;> split <;> split <;> simp_all

theorem equalSize (u : Word) (h : u ≠ blank) :
    (table u blank).1=8 ∧ (table u blank).2=8 := by
  have e := isolated u blank
  rw [ite_eq_right h] at e
  have m := total u
  unfold mass at m
  unfold balance at e
  omega

theorem allN (v : Word) : (table blank v).2 = 0 := by
  rcases v with ⟨w,x,y,z⟩
  simp [blank,table,append,pair]

/-- Units of 1/16. Nonempty direction sets have eight shots on each side.
    To isolate NNNN allow total power to change by scaling lane 1 by 3. -/
def left (u v : Word) : Int :=
  if u=blank then 3*(table u v).1 else 2*(table u v).1
def right (u v : Word) : Int :=
  if u=blank then (table u v).1 else 2*(table u v).2

theorem allOmissions (u v : Word) : left u v - right u v = if u=v then 32 else 0 := by
  have e := isolated u v
  unfold balance at e
  by_cases h : u=blank
  · subst u
    simp only [left,right,ite_true,allN] at *
    split at e <;> split <;> grind
  · simp only [left,right,ite_eq_right h]
    split at e <;> split <;> grind

theorem onlyMissing (u : Word) :
    (∀ v, u ≠ v → left u v = right u v) ∧ left u u ≠ right u u := by
  constructor
  · intro v h
    have e := allOmissions u v
    rw [ite_eq_right h] at e
    omega
  · have e := allOmissions u u
    rw [ite_eq_left rfl] at e
    omega

theorem parity :
    left (Z,Z,Z,Z) (Z,Z,Z,Z) = 16 ∧ right (Z,Z,Z,Z) (Z,Z,Z,Z) = -16 := by
  decide +kernel

theorem productSum (u v : Word) :
    mass (table u v) = if v=blank then 16 else 0 := by
  have h (a j : Axis) : mass (pair a j) = if j=N then 2 else 0 := by
    cases a <;> cases j <;> decide +kernel
  rcases u with ⟨a,b,c,d⟩
  rcases v with ⟨w,x,y,z⟩
  simp only [blank,table,appendSum,h,Prod.mk.injEq]
  split <;> split <;> split <;> split <;> simp_all

/-- A stronger identity for unit-power states. Every nonconstant target
    produces e_empty + e_target and e_empty - e_target, in units of 1/16. -/
theorem endpoints (u v : Word) (h : u ≠ blank) :
    left u v = (if v=blank then 16 else 0)+(if v=u then 16 else 0) ∧
    right u v = (if v=blank then 16 else 0)-(if v=u then 16 else 0) := by
  have s := productSum u v
  have d := isolated u v
  unfold balance at d
  unfold mass at s
  simp only [left,right,ite_eq_right h]
  by_cases eq : u=v
  · subst v
    simp only [ite_true] at d ⊢
    omega
  · rw [ite_eq_right eq] at d
    simp only [ite_eq_right (Ne.symm eq)]
    omega

end Rivals

#print axioms Rivals.realized
#print axioms Rivals.localDelta
#print axioms Rivals.appendDiff
#print axioms Rivals.appendSum
#print axioms Rivals.total
#print axioms Rivals.isolated
#print axioms Rivals.equalSize
#print axioms Rivals.allN
#print axioms Rivals.allOmissions
#print axioms Rivals.onlyMissing
#print axioms Rivals.parity
#print axioms Rivals.productSum
#print axioms Rivals.endpoints
