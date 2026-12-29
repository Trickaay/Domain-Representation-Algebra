import Std
namespace Caps
open Lean.Grind Std
set_option maxHeartbeats 15000000

def face (i : Nat) := if i < 4 then [4,i,(i+1)%4] else [5,(i+1)%4,i%4]
def links (i : Nat) :=
  (List.range 3).map fun j => ((face i)[j]!, (face i)[(j+1)%3]!)
def edges := (List.range 8).flatMap links
def grey (i : Nat) := [i/4,(i%4)/2, if i%4=1 ∨ i%4=2 then 1 else 0]
def dual (i j : Nat) :=
  (((face i).filter (fun t => (face j).contains t)).length == 2) ==
    ((((grey i).zip (grey j)).filter (fun p => p.1 != p.2)).length == 1)
theorem boundary : edges.length = 24 ∧ edges.Nodup ∧
    (edges.all fun e => edges.contains e.swap) = true ∧ 6+8=12+2 := by decide +kernel
theorem cube : ((List.range 8).all fun i => (List.range 8).all (dual i)) = true := by decide +kernel

theorem coverage (l : Nat) :
    8*(l+1)^2=(8*l^2+2)+16*l+6 ∧ 2*(2*l+1)^2=8*l^2+2+8*l := by grind
theorem slots : 8*9^2=648 ∧ 8*8^2+2=514 ∧ 17^2=289 ∧
    392+2*116+4*6=648 ∧ 392+116+6=514 := by decide +kernel

variable {R : Type} [CommRing R]
theorem mirror (h r : R) : (-h)^2-r^2=h^2-r^2 := by grind

theorem cosine (h r : R) :
    (2+(h-r)^2)*(2+(h+r)^2)=(h^2-r^2)^2+4*(h^2+r^2)+4 := by grind

theorem height (d s t u : R) (hs : d^2=1+2*t^2*(1-s^2))
    (hu : (1-s^2)*u=2*s*(s+d)) :
    (1-s^2)*(u^2-s^2*(u^2+4*(u+2*t^2)+4))=0 := by grind

theorem seam (p q r : R) (hp : p+q=1) :
    r*(p+q)=r := by grind

theorem curvature :
    162+319=481 ∧ 481-162=319 ∧
    (162:Int)*319-162*481+319^2+481^2=2*319*481 ∧
    481^2+319^2=333122 := by decide +kernel

-- Single intrinsic step, r^2=x^2+y^2, k^2=1.
theorem embedding (a b k : R) (hk : k*k=1) :
    let r := a^2+b^2
    (2*a)^2+(2*b)^2+k*(1-k*r)^2=k*(1+k*r)^2 := by
  grind

-- Write c = k times the embedded inner product of the endpoints.
-- s = inner product of the initial vector and the endpoint. A common
-- denominator 1+c clears the parallel transport formula.
theorem tangent (c s k : R) (hk : k^2=1) :
    (1+c)*s-k*s*(k*c+k)=0 ∧
    (1+c)^2-2*(1+c)*k*s^2+k^2*s^2*(2*k+2*k*c)=(1+c)^2 := by grind

def num (p d : Nat) := (400+p*81*1863^(d%9))%4339
def mul (p i j : Nat) := (num p i*num p (9+j-i)*num p (9-j))%4339
def rev (p i j : Nat) := mul p j i
def agrees (p i j : Nat) :=
  let n := mul p i j
  let d := rev p i j
  let a := num p 3 ^ 3
  let b := num p 6 ^ 3
  let s := i + ((9+j-i)%9) + (9-j)
  let w := (if i ≤ 4 then 0 else 9) +
      (if (9+j-i)%9 ≤ 4 then 0 else 9) + (if 9-j ≤ 4 then 0 else 9)
  if s=w then n==d else if s>w then n*b%4339 == d*a%4339 else n*a%4339 == d*b%4339

def alone (p : Nat) :=
  (List.range 9).all fun i => (List.range 9).all fun j =>
    i==0 || j==0 || i==j ||
    (agrees p i j == ((i==3 && j==6) || (i==6 && j==3)))

theorem units : (List.range 9).all (fun d => num 1 d != 0 && num 4338 d != 0) = true ∧
    1863^9%4339=1 ∧ 1863^3%4339≠1 := by decide +kernel
theorem short : alone 1=true ∧ alone 4338=true := by decide +kernel

end Caps
#print axioms Caps.boundary
#print axioms Caps.cube
#print axioms Caps.coverage
#print axioms Caps.slots
#print axioms Caps.mirror
#print axioms Caps.cosine
#print axioms Caps.height
#print axioms Caps.seam
#print axioms Caps.curvature
#print axioms Caps.embedding
#print axioms Caps.tangent
#print axioms Caps.units
#print axioms Caps.short
