import Std
namespace Fixed
open Lean.Grind
set_option maxHeartbeats 4200000
set_option maxRecDepth 7500

/-- Rational trace of the sum of the two j-invariants, after clearing denominators.
    S/32 and T/32 are the sum and product of the two possible r's. -/
def top : Int :=
  let S : Int := -140721
  let T : Int := 46875
  128*(3*S*T^3 + 80*32*T^3 + 90*32*S*T^2 + 108*32*(S^2-2*32*T)*T +
    27*32*(S^3-3*32*S*T))

theorem traceNotIntegral :
    top*3814697265625 = (-6415979482039433708:Int)*(32*46875^3) ∧
    top % (32*46875^3) ≠ 0 := by decide +kernel

theorem discNegativeBound :
    (26301213446520789:Int)^2*19796399841 < (3702461106212723674235:Int)^2 := by
  decide +kernel

/- Algebraic cancellation in the projector on a balanced word space.
    For a fixed output coordinate take A_j = E F^j E^j v, B_j = F^j E^(j+1) v.
    The coefficient constraints are supplied, as is the commutator calculation. -/
section
variable {R : Type} [CommRing R]
def parts (c a : Nat → R) : Nat → R
  | 0 => c 0 * a 0
  | j+1 => parts c a j + c (j+1) * a (j+1)

theorem cancelInterior (a b c k : Nat → R) (m : Nat)
    (base : a 0=b 0) (step : ∀ j, j<m → a (j+1) = b (j+1) + k j*b j)
    (ratio : ∀ j, j<m → c (j+1)*k j = -c j) :
    parts c a m = c m * b m := by
  induction m with
  | zero => rw [parts,base]
  | succ j ih =>
    have previous := ih (fun t h => step t (by omega)) (fun t h => ratio t (by omega))
    rw [parts,previous,step j (by omega)]
    have last := ratio j (by omega)
    grind

theorem killsRaising (a b c k : Nat → R) (m : Nat)
    (base : a 0=b 0) (step : ∀ j, j<m → a (j+1) = b (j+1) + k j*b j)
    (ratio : ∀ j, j<m → c (j+1)*k j = -c j) (last : b m=0) :
    parts c a m = 0 := by
  rw [cancelInterior a b c k m base step ratio,last]
  grind

theorem fixesInvariants (a c : Nat → R) (m : Nat)
    (first : c 0=1) (fixed : ∀ j, j<m → a (j+1) = 0) :
    parts c a m = a 0 := by
  induction m with
  | zero => rw [parts,first]; grind
  | succ n ih =>
    rw [parts,ih (fun j h => fixed j (by omega)),fixed n (by omega)]
    grind

/-- The two polynomials on the balanced length-four block, scaled by 12. -/
theorem balancedFour (t : R) : 12-6*t+(t^2-2*t) = (2-t)*(6-t) := by grind
end

def ix : List Nat := [0,1,2,3,4,5]
/-- Balanced binary words are ordered 0011,0101,0110,1001,1010,1100. -/
def proj6 (i j : Nat) : Int := if i=j ∨ i+j=5 then 2 else -1
def composed (i j : Nat) := (ix.map (fun k => proj6 i k * proj6 k j)).sum
theorem projectionEntries :
    ix.all (fun i => ix.all (fun j => composed i j == 6*proj6 i j)) = true := by decide +kernel
theorem projectionTrace : (ix.map (fun i => proj6 i i)).sum = 2*6 := by decide +kernel
def dyckOne : List Int := [0,1,-1,-1,1,0]
def dyckTwo : List Int := [1,-1,0,0,-1,1]
def combine (a b : Int) := (dyckOne.zipWith (fun x y => a*x+b*y) dyckTwo)
theorem rangeTwo :
    ix.all (fun j => let v := ix.map (fun i => proj6 i j)
                     combine (proj6 0 j+proj6 1 j) (proj6 0 j) == v) = true := by decide +kernel

/-- Coordinate order ac, ad, bc, bd on the product. -/
abbrev V := Int × Int × Int × Int
def dot (a b : V) := a.1*b.1 + a.2.1*b.2.1 + a.2.2.1*b.2.2.1 + a.2.2.2*b.2.2.2
def graph (a : V) : V :=
  (dot a (8,0,-8,0),dot a (-16,0,40,-24),dot a (16,0,8,24),dot a (0,48,0,0))
def D : V := (1,0,0,0)
def T : V := (0,-1,0,0)
def I : V := (1,0,1,0)
def R : V := (-3,-1,0,2)
def pair (a b : V) := -a.1*b.2.2.2+a.2.1*b.2.2.1+a.2.2.1*b.2.1-a.2.2.2*b.1
def m3 (a b c : V) :=
  a.1*(b.2.1*c.2.2.1-b.2.2.1*c.2.1) -
  a.2.1*(b.1*c.2.2.1-b.2.2.1*c.1) + a.2.2.1*(b.1*c.2.1-b.2.1*c.1)
def det (a b c d : V) :=
  -a.2.2.2*m3 b c d + b.2.2.2*m3 a c d - c.2.2.2*m3 a b d + d.2.2.2*m3 a b c
def read4 (u v w t : V) : V :=
  let a := graph u
  let b := graph v
  let c := graph w
  let d := graph t
  (pair a b * pair c d,pair a c * pair b d,pair a d * pair b c,det a b c d)

def scale : Int := 48^4

theorem diagonalReads :
    read4 D D I I = (-589824,0,0,0) ∧
    read4 D I D I = (0,-589824,0,0) ∧
    read4 D I I D = (0,0,-589824,0) ∧
    read4 D T I R = (0,0,0,-884736) ∧
    589824*9=scale ∧ 884736*6=scale := by decide +kernel

theorem readback (v : V) :
    -9*dot (read4 D D I I) v = scale*v.1 ∧
    -9*dot (read4 D I D I) v = scale*v.2.1 ∧
    -9*dot (read4 D I I D) v = scale*v.2.2.1 ∧
    -6*dot (read4 D T I R) v = scale*v.2.2.2 := by
  obtain ⟨a,b,c,d,_,_⟩ := diagonalReads
  rw [a,b,c,d,show scale=5308416 from by decide]
  simp only [dot]
  omega

theorem uniqueOnSpan (v w : V)
    (a : dot (read4 D D I I) v = dot (read4 D D I I) w)
    (b : dot (read4 D I D I) v = dot (read4 D I D I) w)
    (c : dot (read4 D I I D) v = dot (read4 D I I D) w)
    (d : dot (read4 D T I R) v = dot (read4 D T I R) w) : v=w := by
  have hv := readback v
  have hw := readback w
  rw [a,b,c,d] at hv
  rw [show scale=5308416 from by decide] at hv hw
  simp only [Prod.ext_iff]
  omega

def silent : V := (0,-2,0,-1)
def probe (a b c d : V) : Int :=
  dot a silent*dot b silent*dot c silent*dot d silent

theorem silentTensor :
    probe D D I I=0 ∧ probe D I D I=0 ∧ probe D I I D=0 ∧ probe D T I R=0 ∧
    probe T T T T=16 ∧ read4 T T T T=(0,0,0,0) := by decide +kernel

theorem outside (v : V) : dot (read4 T T T T) v ≠ scale*probe T T T T := by
  rw [show probe T T T T=16 from by decide, show read4 T T T T=(0,0,0,0) from by decide]
  simp [dot,scale]

#print axioms Fixed.traceNotIntegral
#print axioms Fixed.discNegativeBound
#print axioms Fixed.cancelInterior
#print axioms Fixed.killsRaising
#print axioms Fixed.fixesInvariants
#print axioms Fixed.balancedFour
#print axioms Fixed.projectionEntries
#print axioms Fixed.projectionTrace
#print axioms Fixed.rangeTwo
#print axioms Fixed.diagonalReads
#print axioms Fixed.readback
#print axioms Fixed.uniqueOnSpan
#print axioms Fixed.silentTensor
#print axioms Fixed.outside
end Fixed
