import Waves
import Quarter

/- A sample phase and the orientation sign of the closed contour are
   independently variable. The winding estimator itself uses measured
   angles and a sampling test, outside the ordered ring calculation. -/
namespace PathSign
open Lean.Grind Std
set_option maxHeartbeats 1000000

section
variable {R : Type} [CommRing R]

def edge (p q : R × R) : R × R :=
  (p.1*q.1+p.2*q.2, p.1*q.2-p.2*q.1)

def times (u p : R × R) := (u.1*p.1-u.2*p.2, u.1*p.2+u.2*p.1)

theorem commonUnit (u p q : R × R) (h : u.1^2+u.2^2=1) :
    edge (times u p) (times u q)=edge p q := by
  simp only [edge,times,Prod.mk.injEq]
  grind

theorem reverseEdge (p q : R × R) :
    edge q p = ((edge p q).1, -(edge p q).2) := by
  simp only [edge,Prod.mk.injEq]
  grind

theorem fixedReference (p : R × R) :
    (edge p (Quarter.fwd p)).2 = p.1^2+p.2^2 ∧
    (edge p (Quarter.rev p)).2 = -(p.1^2+p.2^2) := by
  exact Quarter.sense p.1 p.2

end

/-- The experiment reuses the existing three-way agreement rule. -/
def winding9 (n : Int) := Waves.agree9 (some n) (some n) (some n)

theorem reverseSign (n : Int) :
    winding9 (-n) = (winding9 n).map (fun x => -x) := by
  simp [winding9, Waves.register, Int.sign]
  split <;> split <;> simp_all <;> omega

theorem missingDistinct :
    Waves.agree9 none (some 0) (some 0) ≠ winding9 0 ∧
    Waves.agree9 (some 0) (some 1) (some 1) ≠ winding9 0 := by decide +kernel

/-- An address of a single field cannot classify every independent contour. -/
theorem notFromPhase (j a s : Nat) :
    ¬ ∃ f : Nat → Option Int, ∀ n : Int, f (Quarter.addr j a s)=winding9 n := by
  rintro ⟨f,h⟩
  have bad : winding9 1=winding9 (-1) := (h 1).symm.trans (h (-1))
  exact (by decide +kernel : winding9 1 ≠ winding9 (-1)) bad

theorem notFromWinding (n : Int) :
    ¬ ∃ f : Option Int → Nat, ∀ s : Fin 2,
        f (winding9 n) = Quarter.addr 0 0 s.val := by
  rintro ⟨f,h⟩
  have bad := (h 0).symm.trans (h 1)
  exact (by decide +kernel : Quarter.addr 0 0 0 ≠ Quarter.addr 0 0 1) bad

theorem crossing :
    ((2:Int)%4=(-2:Int)%4) ∧ winding9 1=some 1 ∧ winding9 (-1)=some (-1) ∧
    winding9 0=some 0 := by decide +kernel

end PathSign
#print axioms PathSign.commonUnit
#print axioms PathSign.reverseEdge
#print axioms PathSign.fixedReference
#print axioms PathSign.reverseSign
#print axioms PathSign.missingDistinct
#print axioms PathSign.notFromPhase
#print axioms PathSign.notFromWinding
#print axioms PathSign.crossing
