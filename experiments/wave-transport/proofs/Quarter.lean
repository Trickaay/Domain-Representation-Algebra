import Std
namespace Quarter
open Lean.Grind Std
set_option maxHeartbeats 9000000

/- Phase action at a fixed nonzero reference, measured in 1/36 turns.
   Here s is a local half-phase bit. The geometric label and winding are separate. -/
def addr (j a s : Nat) := (4*j+9*a+18*s)%36

theorem invert (j a s : Nat) (hj : j<9) (ha : a<2) (hs : s<2) :
    let u := addr j a s
    (7*u%9,u%2,u/2%2)=(j,a,s) := by
  have simple : ∀ j : Fin 9, ∀ a s : Fin 2,
      let u := addr j.val a.val s.val
      (7*u%9,u%2,u/2%2)=(j.val,a.val,s.val) := by decide +kernel
  exact simple ⟨j,hj⟩ ⟨a,ha⟩ ⟨s,hs⟩

theorem cover (u : Nat) (hu : u<36) :
    addr (7*u%9) (u%2) (u/2%2) = u := by
  simp only [addr]
  omega

theorem carry (n : Int) :
    n = 4*(n/4) + 2*(n%4/2) + n%2 ∧ 0 ≤ n%4 ∧ n%4 < 4 := by omega

theorem turnLost (j k w : Int) :
    (4*j+9*(k+4*w))%36 = (4*j+9*k)%36 := by omega

theorem halfFlag (j a : Nat) : addr j a 1 = (addr j a 0 +18)%36 := by
  simp only [addr]
  omega

theorem quarterNew (j k s : Nat) : addr j 1 0 ≠ addr k 0 s := by
  simp only [addr]
  omega

theorem reverseStart : (-1:Int)%4=3 ∧ (-2:Int)%4=2 ∧ (-3:Int)%4=1 := by decide +kernel

section
variable {R : Type} [CommRing R]
-- Coordinate form of multiplication by i and by -i.
def fwd (p : R × R) := (-p.2,p.1)
def rev (p : R × R) := (p.2,-p.1)

theorem halfway (p : R × R) : fwd (fwd p) = (-p.1,-p.2) ∧
    rev (rev p) = (-p.1,-p.2) := by simp [fwd,rev]

theorem cycle (p : R × R) :
    fwd (fwd (fwd (fwd p)))=p ∧ rev (rev (rev (rev p)))=p := by
  cases p
  simp only [fwd,rev,Prod.mk.injEq]
  grind

theorem sense (x y : R) :
    x*(fwd (x,y)).2-y*(fwd (x,y)).1=x^2+y^2 ∧
    x*(rev (x,y)).2-y*(rev (x,y)).1= -(x^2+y^2) := by
  simp only [fwd,rev]
  grind

-- The four restricted bilinear readings, tested as diagnostics.
def point (a b c d : R) :=
  (a^2+b^2-c^2-d^2,a^2+b^2+c^2+d^2,2*(a*c+b*d),2*(b*c-a*d))

theorem common (a b c d : R) :
    point (-b) a (-d) c = point a b c d ∧
    point (-a) (-b) (-c) (-d) = point a b c d := by
  simp only [point,Prod.mk.injEq]
  grind

theorem contrast (a b c d : R) : point a b (-c) (-d) =
    (a^2+b^2-c^2-d^2,a^2+b^2+c^2+d^2,-(2*(a*c+b*d)),-(2*(b*c-a*d))) := by
  simp only [point,Prod.mk.injEq]
  grind

def norm (a b : R) := a^2+b^2
theorem realLink (x y u v : R) :
    norm (x+u) (y+v)-norm (x-u) (y-v)=4*(x*u+y*v) := by
  simp only [norm]
  grind

theorem imagLink (x y u v : R) :
    norm (x+v) (y-u)-norm (x-v) (y+u)=4*(x*v-y*u) := by
  simp only [norm]
  grind

theorem four (b x y : R) :
    (b+2*x)-(b-2*x)=4*x ∧ (b+2*y)-(b-2*y)=4*y := by grind

theorem three (b x y s : R) (hs : s^2=3) :
    let p := b+2*x
    let q := b-x-s*y
    let r := b-x+s*y
    2*p-q-r=6*x ∧ s*(r-q)=6*y := by
  dsimp
  grind

theorem product (a b c d : R) :
    norm (a*c+b*d) (a*d-b*c) = norm a b * norm c d := by
  simp only [norm]
  grind

theorem hermitian (x y z w a b c d : R) :
    norm (x+z) (y+w) + norm (x-z) (y-w) +
    norm (a+c) (b+d) + norm (d-b) (a-c) =
    2*(norm x y + norm z w + norm a b + norm c d) := by
  simp only [norm]
  grind

theorem conjugatePair (p q r s : R) :
    (p+r)+(p-r)=2*p ∧ (p+r)-(p-r)=2*r ∧
    (q+s)+(q-s)=2*q ∧ (q+s)-(q-s)=2*s := by grind

theorem augmentedPair (x y : R) :
    (-x-y)+(-x+y)= -2*x ∧ (-x+y)-(-x-y)=2*y := by grind

theorem conditionalGram (x y : R) :
    (-x-y)^2+(-x+y)^2=2*(x^2+y^2) := by grind

end

def charges : List Int := [-8,-6,-4,-2,0,2,4,6,8]
def mixed := charges ++ [1,-1]
def residues (l : List Int) (n : Int) := (l.map (·%n)).eraseDups.length

theorem clockCounts : residues charges 4=2 ∧ residues charges 9=9 ∧
    residues mixed 9=9 ∧ residues mixed 4=4 := by decide +kernel

theorem alias : (mixed.filter fun x => x%9 == 1)=[-8,1] ∧
    (mixed.filter fun x => x%9 == 8)=[8,-1] ∧
    (mixed.filter fun x => x%4 == 1)=[1] ∧ (-3:Int)%4=1 := by decide +kernel

theorem rows : (-1:Int)*0-(-1)*(-2) = -2 ∧
    (-1:Int)*1-(-1)*(-1)= -2 ∧ (-2:Int)*1-0*(-1)= -2 := by decide +kernel

end Quarter
#print axioms Quarter.invert
#print axioms Quarter.cover
#print axioms Quarter.carry
#print axioms Quarter.turnLost
#print axioms Quarter.halfFlag
#print axioms Quarter.quarterNew
#print axioms Quarter.reverseStart
#print axioms Quarter.halfway
#print axioms Quarter.cycle
#print axioms Quarter.sense
#print axioms Quarter.common
#print axioms Quarter.contrast
#print axioms Quarter.realLink
#print axioms Quarter.imagLink
#print axioms Quarter.four
#print axioms Quarter.three
#print axioms Quarter.product
#print axioms Quarter.hermitian
#print axioms Quarter.conjugatePair
#print axioms Quarter.augmentedPair
#print axioms Quarter.conditionalGram
#print axioms Quarter.clockCounts
#print axioms Quarter.alias
#print axioms Quarter.rows
