import Std
namespace Products
open Lean.Grind
set_option maxHeartbeats 1100000

inductive Axis where | n | x | y | z
open Axis

/-- The recursive shape follows the earlier signed-clock calculation.
    The extra port can now have a different gain and tilt at every lane. -/
def Slots : Nat → Type
  | 0 => Unit
  | k+1 => Axis × Slots k

variable {R : Type} [CommRing R]
structure Wiring (R : Type) [CommRing R] where
  gain : R
  undo : R
  mix : R
  calibrated : undo * gain = 1

/-- A joint scalar can be taken in either the power basis or the
    preconverted NXY basis. -/
def encode (powers : Bool) (w : Wiring R) (f : Axis → R) : Axis → R
  | n => if powers then f n + f x else f n
  | x => if powers then f n - f x else f x
  | y => if powers then f n + f y else f y
  | z => w.gain*(f z+w.mix*f y)
def decode (powers : Bool) (w : Wiring R) (h : R) (f : Axis → R) : Axis → R
  | n => if powers then h*(f n+f x) else f n
  | x => if powers then h*(f n-f x) else f x
  | y => if powers then f y-h*(f n+f x) else f y
  | z => w.undo*f z - w.mix*(if powers then f y-h*(f n+f x) else f y)

theorem one (powers : Bool) (w : Wiring R) (h : R) (hh : 2*h=1) (f : Axis → R) :
    decode powers w h (encode powers w f) = f := by
  have := w.calibrated
  funext i
  cases powers <;> cases i <;> simp [decode,encode] <;> grind

def sense (p : Bool) (ports : Nat → Wiring R) : (k : Nat) → (Slots k → R) → (Slots k → R)
  | 0, f => f
  | k+1, f => fun ij => encode p (ports k) (fun v => sense p ports k (fun t => f (v,t)) ij.2) ij.1
def solve (p : Bool) (ports : Nat → Wiring R) (h : R) : (k : Nat) → (Slots k → R) → (Slots k → R)
  | 0, f => f
  | k+1, f => fun ij => solve p ports h k (fun t => decode p (ports k) h (fun v => f (v,t)) ij.1) ij.2

theorem anyLanes (p : Bool) (w : Nat → Wiring R) (h : R) (hh : 2*h=1)
    (k : Nat) (f : Slots k → R) : solve p w h k (sense p w k f) = f := by
  induction k with
  | zero => rfl
  | succ k ih =>
    funext ij
    simp only [solve,sense,one p _ h hh,ih]
    rfl

theorem recover256 (p : Bool) (w : Nat → Wiring R) (h : R) (hh : 2*h=1)
    (f g : Slots 4 → R) (same : sense p w 4 f = sense p w 4 g) : f = g := by
  rw [← anyLanes p w h hh 4 f,same,anyLanes p w h hh]

/-- The lane map commutes with a common weighted sum, allowing per-shot
    measurements and equivalent linear rows on the mean product table. -/
def avg (shots : List (R × (Axis → R))) (j : Axis) : R :=
  match shots with
  | [] => 0
  | (m,t) :: tail => m*t j + avg tail j
theorem weighted (p : Bool) (w : Wiring R) (shots : List (R × (Axis → R))) :
    encode p w (avg shots) = avg (shots.map fun q => (q.1,encode p w q.2)) := by
  induction shots with
  | nil =>
    funext j
    cases p <;> cases j <;> simp [avg,encode] <;> grind
  | cons q tail ih =>
    rcases q with ⟨m,t⟩
    funext j
    simp only [List.map_cons,avg]
    rw [← ih]
    cases p <;> cases j <;> simp [encode] <;> grind

/-- A simple exact counterexample to taking four marginal means first. -/
theorem averagesLoseJoint :
    let a : Int := 1
    let b : Int := -1
    (a+b)*(a+b)*(a+b)*(a+b)=0 ∧ a*a*a*a+b*b*b*b=2 := by decide +kernel

end Products

#print axioms Products.one
#print axioms Products.anyLanes
#print axioms Products.recover256
#print axioms Products.weighted
#print axioms Products.averagesLoseJoint
