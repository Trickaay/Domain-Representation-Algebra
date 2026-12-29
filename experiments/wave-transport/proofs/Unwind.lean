import Torus

/- The selector uses turns. For the marked schedules below, distances
   are in 1/18 turns, or in 1/144 turns for the error inequalities.
   The dynamic program, floating trace acquisition and the interpolation
   of the continuous rivals are checked separately. -/
namespace Unwind
open Lean.Grind Std
set_option maxHeartbeats 15000000

-- An arbitrary positive integer scale for *one* cycle.
theorem uniqueArc (d x y h P : Int) (hP : 0 < P) (hs : 2*h < P)
    (a : -h ≤ d+x*P) (b : d+x*P ≤ h)
    (c : -h ≤ d+y*P) (e : d+y*P ≤ h) : x=y := by
  by_cases t : x=y
  · exact t
  have q : (x-y)*P = x*P - y*P := by grind
  have w : (y-x)*P = y*P - x*P := by grind
  by_cases g : y < x
  · have u := Int.mul_le_mul_of_nonneg_right (show 1 ≤ x-y by omega) (show 0 ≤ P by omega)
    omega
  · have u := Int.mul_le_mul_of_nonneg_right (show 1 ≤ y-x by omega) (show 0 ≤ P by omega)
    omega

theorem localBudget (d a b bound ε : Int) (ha : -ε ≤ a ∧ a ≤ ε)
    (hb : -ε ≤ b ∧ b ≤ ε) (hd : -bound ≤ d ∧ d ≤ bound) :
    -bound-2*ε ≤ d+b-a ∧ d+b-a ≤ bound+2*ε := by omega

-- Sums telescope even if an endpoint reading has nonzero error.
theorem telescope (ls : List Int) (a b : Int) :
    ((a::ls).zipWith (fun x y => y-x) (ls++[b])).sum = b-a := by
  induction ls generalizing a with
  | nil => simp
  | cons c tail ih =>
    simp only [List.cons_append, List.zipWith_cons_cons, List.sum_cons]
    rw [ih c]
    omega

theorem oneMissing (low a b : Int)
    (ha : low ≤ 2*a ∧ 2*a ≤ low+1)
    (hb : low ≤ 2*b ∧ 2*b ≤ low+1) : a=b := by omega

theorem signedArc (budget amount observed y : Int) (k : Int)
    (a : 0 ≤ amount ∧ amount+budget ≤ 136)
    (b : amount-2 ≤ observed ∧ observed ≤ amount+2)
    (c : -budget-2 ≤ y ∧ y ≤ budget+2)
    (d : y=observed+144*k) : k=0 := by omega

theorem signedMarks : 6*8+11*8=136 ∧ 6*8+5*16=128 ∧ 2*8+11*8=104 := by decide +kernel

theorem squaredArc (budget amount observed y : Int) (k : Int)
    (a : 0 ≤ amount ∧ amount+budget ≤ 64)
    (b : amount-2 ≤ observed ∧ observed ≤ amount+2)
    (c : -budget-2 ≤ y ∧ y ≤ budget+2)
    (d : y=observed+72*k) : k=0 := by omega

theorem remainingArc (observed y k : Int) (a : 14 ≤ observed ∧ observed ≤ 50)
    (b : -90 ≤ y ∧ y ≤ 90) (d : y=observed+72*k) :
    -1 ≤ k ∧ k ≤ 1 ∧ (k%2=0 → k=0) := by omega

theorem savedRemaining (observed y k : Int) (a : 46 ≤ observed ∧ observed ≤ 50)
    (b : -90 ≤ y ∧ y ≤ 90) (d : y=observed+72*k) :
    k=0 ∨ k= -1 := by omega

theorem naive : 9*(12-18)=(-3:Int)*18 ∧ 9*12=6*18 ∧ (-3:Int)%2=1 := by decide +kernel

def y (l : List Torus.Point) (i : Nat) : Int := (Torus.pos l i).2
def canHide (l : List Torus.Point) (speed : Int) (a b : Nat) : Bool :=
  let change := y l b-y l a
  let budget := speed*((b:Int)-a)
  decide (-budget ≤ change-9 ∧ change-9 ≤ budget)

def unsplit (l : List Torus.Point) (speed : Int) : Bool :=
  (List.range (l.length+1)).all fun m =>
    canHide l speed 0 m || canHide l speed m l.length

def clear (l : List Torus.Point) (speed : Int) (a b : Nat) : Bool :=
  let change := y l b-y l a
  decide (0 ≤ change ∧ change+speed*((b:Int)-a) ≤ 8)

def visits (l : List Torus.Point) (speed : Int) : Bool :=
  let a := l.length/2
  let b := (l.length+a)/2
  clear l speed 0 a && clear l speed a b && clear l speed b l.length

theorem cuts : unsplit Torus.kag 1 ∧ unsplit Torus.tri 2 := by decide +kernel
theorem repair : visits Torus.kag 1 ∧ visits Torus.tri 2 := by decide +kernel

def graphClear (l : List Torus.Point) (speed : Int) : Bool :=
  let a := l.length/2
  let y0 := Torus.s (Torus.pos l a)
  let y1 := Torus.s (Torus.pos l l.length) - y0
  decide (0 ≤ y0 ∧ 0 ≤ y1 ∧ y0+13*speed*a ≤ 104 ∧
          y1+13*speed*((l.length:Int)-a) ≤ 104)

theorem graphRepair : graphClear Torus.kag 1 ∧ graphClear Torus.tri 2 := by decide +kernel

theorem graphCuts : (-10:Int) ≤ 2-9 ∧ 2-9 ≤ (10:Int) ∧ 2+6 ≤ 8 := by decide +kernel

theorem oneTurn (x y z : Int) :
    (x-9)+y+(z-9) = x+y+z-18 := by omega

theorem parityShift (t j : Int) : 2*(t-9*j)=2*t-18*j := by omega

theorem graphChange (j k : Int) (h : j=k) (x y : Int) :
    (x-9*j)-(y-9*k)=x-y := by omega

-- If at most one block is unprotected, at least eight are protected.
theorem nineBlocks (light heavy cost : Nat) (r : Nat)
    (a : light+heavy=9) (b : light ≤ 1) (d : r*heavy ≤ cost) :
    r*8 ≤ cost := by
  exact Nat.le_trans (Nat.mul_le_mul_left _ (show 8 ≤ heavy by omega)) d

theorem adaptiveCounts : 9+8*2=25 ∧ 9+8=17 := by decide +kernel

theorem fixedCount (q : Nat) : (45 ≤ q*4 → 12 ≤ q) ∧ (99 ≤ q*8 → 13 ≤ q) := by omega
theorem fixedBounds : 4*16+2 < 72 ∧ 8*8+2 < 72 ∧ 5*16 ≥ 72 ∧ 9*8=72 := by decide +kernel

theorem constantFlag (p a b : Int) :
    (a+p)-(b+p)=a-b := by omega

theorem connectedSigns (g : Nat → Int)
    (h : ∀ i, i < 8 → g (i+1) = g i) (i : Nat) (hi : i < 9) :
    g i = g 0 := by
  induction i with
  | zero => rfl
  | succ i ih => exact (h i (by omega)).trans (ih (by omega))

theorem cutCost (A B d : Int) (ha : A=0 ∨ A=1) (hb : B=0 ∨ B=1)
    (hd : d=2 ∨ d=6) :
    let c : Int := if A=B then 0 else 1;
    -10 ≤ d-9*c ∧ d-9*c ≤ 10 ∧ (A+c)%2 = B := by
  dsimp
  split <;> omega

theorem intervalCount (p q r s : Int) (h : r ≤ p ∧ p ≤ s)
    (b : r ≤ q ∧ q ≤ s) (hp : p%2=0) (hq : q%2=0) (w : s-r ≤ 1) :
    p=q := by omega

end Unwind
#print axioms Unwind.uniqueArc
#print axioms Unwind.localBudget
#print axioms Unwind.telescope
#print axioms Unwind.oneMissing
#print axioms Unwind.signedArc
#print axioms Unwind.signedMarks
#print axioms Unwind.squaredArc
#print axioms Unwind.remainingArc
#print axioms Unwind.savedRemaining
#print axioms Unwind.naive
#print axioms Unwind.cuts
#print axioms Unwind.repair
#print axioms Unwind.graphRepair
#print axioms Unwind.graphCuts
#print axioms Unwind.oneTurn
#print axioms Unwind.parityShift
#print axioms Unwind.graphChange
#print axioms Unwind.nineBlocks
#print axioms Unwind.adaptiveCounts
#print axioms Unwind.fixedCount
#print axioms Unwind.fixedBounds
#print axioms Unwind.constantFlag
#print axioms Unwind.connectedSigns
#print axioms Unwind.cutCost
#print axioms Unwind.intervalCount
