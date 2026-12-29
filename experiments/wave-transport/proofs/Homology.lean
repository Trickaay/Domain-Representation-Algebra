import Std
import Counting

/- Two-term complexes for the observer. Endpoints are allowed independent
   maps until an identity arrow identifies them. No faces are imposed. -/
namespace Homology
open Lean.Grind Std Counting
set_option maxHeartbeats 22000000
set_option maxRecDepth 22000

def pull {U V R : Type} (f : U → V) (l : V → R) : U → R := fun x => l (f x)

theorem arrows {U V W R : Type} (f : U → V) (g : V → W) (l : W → R) :
    pull (g ∘ f) l = pull f (pull g l) := rfl

/-- A chosen section exists for our coordinate projections. -/
theorem descent {U V R : Type} (p : U → V) (s : V → U) (f : U → R)
    (right : ∀ v, p (s v) = v) :
    (∃ l, f = pull p l) ↔ (∀ x y, p x = p y → f x = f y) := by
  constructor
  · rintro ⟨l,rfl⟩ x y h
    exact congrArg l h
  · intro h
    refine ⟨pull s f, ?_⟩
    funext x
    exact h x (s (p x)) (right _).symm

section
variable {U V R : Type} [IntModule V] [IntModule R]

def edge (w : U → U) (h : V → V) (a b : U → V) : U → V :=
  fun x => h (a x) - b (w x)

theorem closed (w : U → U) (h : V → V) (a b : U → V) :
    (∀ x, edge w h a b x = 0) ↔ h ∘ a = b ∘ w := by
  constructor
  · intro e
    funext x
    have := e x
    simp only [Function.comp_apply, edge] at *
    grind
  · intro e x
    have := congrFun e x
    simp only [Function.comp_apply, edge] at *
    grind

theorem flat (a b : U → V) (e : ∀ x, edge id id a b x = 0) : a = b :=
  (closed id id a b).mp e

/-- A fixed input paired with a fixed output functional detects a loop error. -/
theorem loop (w : U → U) (h : V → V) (a b : U → V) (x : U) (l : V → R)
    (fixed : w x = x) (dual : ∀ y, l (h y) = l y)
    (lin : ∀ y z, l (y-z) = l y-l z) :
    l (edge w h a b x) - l (edge id id a b x) = 0 := by
  simp only [edge, fixed, id, lin, dual]
  grind
end

def kept (cap : Nat) := words.filter fun i => tier i <= cap
def homDim (cap : Nat) :=
  ((List.range 9).map fun k =>
    ((kept cap).filter fun i => sector i == k).length * dims[k]!).sum

theorem filtration : ((List.range 5).map fun j => (kept j).length) = [81,189,243,255,256] :=
  by decide +kernel
theorem powers : homDim 0 = 3748 := by decide +kernel
theorem one : homDim 1 = 9132 := by decide +kernel
theorem two : homDim 2 = 12072 := by decide +kernel
theorem three : homDim 3 = 12800 := by decide +kernel
theorem four : homDim 4 = 12870 := by decide +kernel
theorem last : homDim 4 - homDim 3 = 70 ∧ sector 255 = 4 := by
  rw [three, four]; decide

theorem graphDimensions :
    (2*16-6, 3*16-(2*16-6)) = (26,22) ∧
    (2*256^2-12870, 3*256^2-(2*256^2-12870)) = (118202,78406) := by decide

/-- Changes of basis on n inputs. Both have diagonal one and integer entries.
    First form consecutive differences and the total, then discard the
    weighted difference contribution to the last row. -/
def delta (n i j : Nat) : Int :=
  if i+1=n then 1 else if i=j then 1 else if i+1=j then -1 else 0
def u (i j : Nat) : Int := if i ≤ j then 1 else 0
def v (n i j : Nat) : Int :=
  if i=j then 1 else if i+1=n then -(Int.ofNat (j+1)) else 0
def productEntry (n i j : Nat) : Int :=
  ((List.range n).map fun r => v n i r *
     ((List.range n).map fun k => delta n r k * u k j).sum).sum
def normal (n : Nat) : Bool :=
  (List.range n).all fun i => (List.range n).all fun j =>
    productEntry n i j == (if i≠j then 0 else if i+1=n then Int.ofNat n else 1)

theorem tripleIntegral : normal 3 = true := by decide +kernel
theorem nineIntegral : normal 9 = true := by decide +kernel
def constants (n q : Nat) := (List.range q).filter fun j => (n*j)%q == 0
theorem afterReduction :
    constants 9 2 = [0] ∧ constants 9 3 = [0,1,2] ∧
    constants 9 6 = [0,2,4] ∧ constants 9 9 = List.range 9 ∧
    constants 3 9 = [0,3,6] := by decide +kernel

end Homology

#print axioms Homology.arrows
#print axioms Homology.descent
#print axioms Homology.closed
#print axioms Homology.flat
#print axioms Homology.loop
#print axioms Homology.filtration
#print axioms Homology.powers
#print axioms Homology.one
#print axioms Homology.two
#print axioms Homology.three
#print axioms Homology.four
#print axioms Homology.last
#print axioms Homology.graphDimensions
#print axioms Homology.tripleIntegral
#print axioms Homology.nineIntegral
#print axioms Homology.afterReduction
