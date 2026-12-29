import Std
import Limit
namespace Counting
open Lean.Grind Std

set_option maxHeartbeats 7000000
set_option maxRecDepth 20000

def words := List.range 256
def digit (w p : Nat) := (w/p)%4

-- After complexification the four local letters have weights 0,+1,-1,0.
def shifted (x : Nat) : Nat :=
  if x = 1 then 2 else if x = 2 then 0 else 1
def sector (i : Nat) :=
  shifted (digit i 64) + shifted (digit i 16) + shifted (digit i 4) + shifted (digit i 1)
def dims := (List.range 9).map fun k =>
  (words.filter fun i => sector i == k).length

theorem weights : dims = [1,8,28,56,70,56,28,8,1] := by decide +kernel
theorem freedom : (dims.map fun n => n*n).sum = 12870 := by rw [weights]; decide
theorem centre : (words.filter fun i => sector i == 4).length = 70 := by decide +kernel
theorem clock : ((List.range 9).map fun k => (2*k)%9) = [0,2,4,6,8,1,3,5,7] := by decide
theorem effective : ((List.range 9).map fun k => (2*k)%9).Nodup := by rw [clock]; decide
theorem nextAlias : ((-4:Int)*2)%9 = (5*2)%9 ∧ (-4:Int) ≠ 5 := by decide
theorem ninth : ((List.range 8).all fun i => (2*(i+1))%9 != 0) = true := by decide

/-- Each full paired seed supplies one scalar constraint on a chosen output
    row of the trivial isotypic block. -/
theorem fewerThan70 {R : Type} [Field R] (readings : List (Limit.Row R))
    (small : readings.length < 70) :
    ∃ v, Limit.Supported (List.range 70) v ∧ (∃ i, v i ≠ 0) ∧ Limit.Silent readings v :=
  Limit.nullDirection readings (List.range 70) List.nodup_range (by simpa)

/-- Each coefficient row is multiplied by 18. The fourth uses the signed
    volume of the four distinct basis letters. -/
def entry (i j : Nat) : Int :=
  if i = j then (if i = 0 ∨ i = 3 then -1 else 1) else 0
def invs (i j : Nat) : Nat := if i > j then 1 else 0
def volume (a b c d : Nat) : Int :=
  if a=b ∨ a=c ∨ a=d ∨ b=c ∨ b=d ∨ c=d then 0 else
  if (invs a b+invs a c+invs a d+invs b c+invs b d+invs c d)%2=0 then -3 else 3
def coeff (i : Nat) : Int × Int × Int × Int :=
  let a := digit i 64
  let b := digit i 16
  let c := digit i 4
  let d := digit i 1
  let x := entry a b * entry c d
  let y := entry a c * entry b d
  let z := entry a d * entry b c
  (5*x-y-z, 5*y-z-x, 5*z-x-y, volume a b c d)
def support := words.filter fun i => coeff i != (0,0,0,0)
def tier (i : Nat) := ([64,16,4,1].filter fun p => digit i p == 3).length
def extras := support.filter fun i => tier i > 0

theorem nonzero : support.length = 64 := by decide +kernel
theorem layers :
    ((List.range 5).map fun n => (support.filter fun i => tier i == n).length) =
      [21,24,18,0,1] := by decide +kernel
theorem count : extras.length = 43 := by decide +kernel
theorem equalLetters : coeff 0 = coeff 85 ∧ coeff 85 = coeff 170 ∧
    coeff 170 = coeff 255 ∧ coeff 255 = (3,3,3,0) := by decide +kernel
theorem signMatters : coeff 27 = (0,0,0,-3) ∧ coeff 30 = (0,0,0,3) := by decide +kernel
theorem forAllExtra (i : Nat) (hi : i ∈ extras) :
    i ∈ Limit.extras ∧ coeff i ≠ (0,0,0,0) := by
  have h : (extras.all fun j => Limit.extras.contains j && coeff j != (0,0,0,0)) = true := by
    decide +kernel
  simpa using List.all_eq_true.mp h i hi

/-- A readout of words at fewer than 43 addresses leaves an influential
    in-range address unobserved. This theorem concerns addresses, not arbitrary
    linear functionals. -/
theorem missed (seen : List Nat) (small : seen.length < 43) :
    ∃ j, j ∈ extras ∧ j ∉ seen := by
  have nd : extras.Nodup := List.Nodup.sublist List.filter_sublist
    (List.Nodup.sublist List.filter_sublist List.nodup_range)
  apply Classical.byContradiction
  intro bad
  have sub : extras ⊆ seen := by
    intro j hj
    exact Classical.byContradiction fun ne => bad ⟨j,hj,ne⟩
  have := nd.length_le_of_subset sub
  rw [count] at this
  omega

end Counting

#print axioms Counting.weights
#print axioms Counting.freedom
#print axioms Counting.centre
#print axioms Counting.clock
#print axioms Counting.effective
#print axioms Counting.nextAlias
#print axioms Counting.ninth
#print axioms Counting.fewerThan70
#print axioms Counting.nonzero
#print axioms Counting.layers
#print axioms Counting.count
#print axioms Counting.equalLetters
#print axioms Counting.signMatters
#print axioms Counting.forAllExtra
#print axioms Counting.missed
