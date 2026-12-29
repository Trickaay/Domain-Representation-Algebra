import Std
import Counting

namespace Orders
open Lean.Grind Std
set_option maxHeartbeats 10000000
set_option maxRecDepth 18000

-- The extrema give a+b+c+d = 4*u for the four absolute orders.
-- The second moment gives the other hypothesis.
theorem fromMoments (a b c d u : Int)
    (top : a+b+c+d=4*u) (second : a*a+b*b+c*c+d*d=4*u*u) :
    a=u ∧ b=u ∧ c=u ∧ d=u := by
  have h : (a-u)^2+(b-u)^2+(c-u)^2+(d-u)^2=0 := by
    have e := congrArg (fun x => x*u) top
    grind
  have x := OrderedRing.sq_nonneg (a := a-u)
  have y := OrderedRing.sq_nonneg (a := b-u)
  have z := OrderedRing.sq_nonneg (a := c-u)
  have w := OrderedRing.sq_nonneg (a := d-u)
  have nz (v : Int) (hv : v^2=0) : v=0 := by
    by_cases u : v = 0
    · exact u
    · have := OrderedRing.sq_pos u
      grind
  exact ⟨by have := nz (a-u) (by omega); omega, by have := nz (b-u) (by omega); omega,
         by have := nz (c-u) (by omega); omega, by have := nz (d-u) (by omega); omega⟩

-- For the clock it is enough to examine the 70 sorted residue types.
def step (m : Nat) (row : List Nat) := (List.range 9).map fun k =>
  2*row[k]!+row[(k+m)%9]!+row[(k+9-m)%9]!
def hist (a b c d : Nat) :=
  step d (step c (step b (step a [1,0,0,0,0,0,0,0,0])))
def types :=
  (List.range 5).flatMap fun a => (List.range 5).flatMap fun b =>
  (List.range 5).flatMap fun c => (List.range 5).filterMap fun d =>
    if a≤b ∧ b≤c ∧ c≤d then some (a,b,c,d) else none

theorem forms : types.length = 70 := by decide +kernel
theorem uniqueClock :
    (types.filter fun (a,b,c,d) => hist a b c d == hist 1 1 1 1) = [(1,1,1,1)] := by
  decide +kernel
theorem choices :
    ((List.range 17).map (fun i => Int.ofNat i - 8) |>.filter
      fun i => i%9 == 1 || i%9 == 8) = [-8,-1,1,8] ∧
    17^4=83521 ∧ 4^4=256 ∧ 2^4=16 := by decide +kernel

def signedWeight (i : Nat) : Int := (Int.ofNat (Counting.shifted i))-1
def weight (i j : Nat) : Int :=
  signedWeight (Counting.digit i 64) + signedWeight (Counting.digit i 16) +
  signedWeight (Counting.digit i 4) + (Int.ofNat j)*signedWeight (Counting.digit i 1)
def retained (j : Nat) :=
  ((List.range 9).map fun k =>
    min (Counting.dims[k]!) (Counting.words.filter fun i => weight i j == Int.ofNat k-4).length).sum

theorem rival :
    hist 1 1 1 8 = hist 1 1 1 1 ∧ retained 8 = 128 := by decide +kernel

end Orders

#print axioms Orders.fromMoments
#print axioms Orders.forms
#print axioms Orders.uniqueClock
#print axioms Orders.choices
#print axioms Orders.rival
