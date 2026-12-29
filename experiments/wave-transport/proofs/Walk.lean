import Std
namespace Walk
set_option maxHeartbeats 16000000
set_option maxRecDepth 24000

-- Specialize a primitive ninth root of unity. A non-identity in this
-- arithmetic refutes equality of the cleared polynomials over the integers.
def prime : Nat := 4339
def zeta : Nat := 1863
def den (k d : Nat) := (400+k*81*zeta^d)%prime
def sphere := [1,1311,598,4166,4189,3153,3411,4027,1913]
def plane := List.replicate 9 1
def disc := [1,1351,943,4232,1682,2639,3163,3612,2746]
def certified (k : Nat) (f : List Nat) : Bool :=
  (List.range 9).all fun d =>
    den k (9-d) != 0 && den k d != 0 &&
    den k (9-d) * f[d]! % prime == den k d

theorem primeTrial : ((List.range 64).all fun x => prime%(x+2) != 0) = true ∧
    66^2 > prime := by decide +kernel
theorem root : (zeta^6+zeta^3+1)%prime=0 ∧ zeta^9%prime=1 ∧ zeta^3%prime≠1 := by
  decide +kernel
theorem threeTables :
    certified 1 sphere = true ∧ certified 0 plane = true ∧
    certified (prime-1) disc = true := by decide +kernel

/-- Phase-class increments on one of the nine registered subintervals. -/
def triangle := [8,1,8,1,8]
def kagome := [7,0,1,0,8,0,1,0,8,0,1]
def trip (motif : List Nat) := (List.replicate 9 motif).flatten
def rev (ds : List Nat) := ds.reverse.map fun d => (9-d)%9

def walk (f : List Nat) (x : Nat) : List Nat → List Nat
  | [] => [x]
  | d :: t => x :: walk f ((x*f[d]!)%prime) t

def allSteps (f : List Nat) :=
  [trip triangle, rev (trip triangle), trip kagome, rev (trip kagome)].flatMap (walk f 1)

theorem lengths : (trip triangle).length = 45 ∧ (trip kagome).length = 99 ∧
    (allSteps plane).length = 292 := by decide +kernel
theorem flat : ((allSteps plane).all fun z => z == 1) = true := by decide +kernel

def nontrivial (f : List Nat) := (allSteps f).filter fun z => z != 1
theorem split :
    (allSteps sphere).length=292 ∧ (allSteps disc).length=292 ∧
    (nontrivial sphere).length=280 ∧ (nontrivial disc).length=280 ∧
    292*17*3 = 14892 ∧ 2*280*16 = 8960 ∧ 14892-8960 = 5932 := by decide +kernel

def separated (z : Nat) := (List.range 64).all fun k => z^(k+1)%prime != 1
theorem sphereGaps : ((nontrivial sphere).all separated) = true := by decide +kernel
theorem discGaps : ((nontrivial disc).all separated) = true := by decide +kernel

def chain := List.zipWith (fun x y => x*y%prime) sphere disc
theorem serialGaps :
    (nontrivial chain).length=280 ∧ ((nontrivial chain).all separated)=true ∧
    292*17*6=29784 := by decide +kernel

/-- Integer replay of the drift cancellation in the other three planes. -/
theorem depth (c t k a b g : Int) :
    (c+a) - 2*(t+a+b+g) + (k+a+2*b+4*g) = c-2*t+k+2*g := by omega
theorem uniqueDepth (a b c : Int) (offset : a+b+c=0) (slope : b+2*c=0) :
    a=c ∧ b= -2*c := by omega

end Walk

#print axioms Walk.primeTrial
#print axioms Walk.root
#print axioms Walk.threeTables
#print axioms Walk.lengths
#print axioms Walk.flat
#print axioms Walk.split
#print axioms Walk.sphereGaps
#print axioms Walk.discGaps
#print axioms Walk.serialGaps
#print axioms Walk.depth
#print axioms Walk.uniqueDepth
