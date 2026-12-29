import Products

/- Two coherent endpoints in the lab clock frame. Take stations 0,3,6
   at the lower latitude and 0 at the upper. The rows are rescaled
   by 13,13,13,5. The four-factor experiment uses all products.
   Timing changes input states. It does not change detector axes. -/
namespace Latitude
open Lean.Grind Std Products Products.Axis
set_option maxHeartbeats 3600000
variable {R : Type} [CommRing R]

def forward (s : R) (f : Axis → R) : Axis → R
  | n => 13*f n-5*f z+12*f y
  | x => 13*f n-5*f z-6*f y-6*s*f x
  | y => 13*f n-5*f z-6*f y+6*s*f x
  | z => 5*f n+3*f z-4*f y

def backward (s h : R) (m : Axis → R) : Axis → R :=
  let u := 12*(m n+m x+m y)
  let b := 2*m n-m x-m y
  let v := 36*m z+4*b
  fun
  | n => h*(3*u+5*v)
  | x => h*64*s*(m y-m x)
  | y => h*64*b
  | z => h*(13*v-5*u)

theorem one (s h : R) (hs : s^2=3) (hh : h*2304=1) (f : Axis → R) :
    backward s h (forward s f) = f := by
  funext i
  cases i <;> simp only [backward,forward] <;> grind

def probes (s : R) : (k : Nat) → (Slots k → R) → Slots k → R
  | 0, f => f
  | k+1, f => fun ij => forward s (fun v => probes s k (fun t => f (v,t)) ij.2) ij.1

def fit (s h : R) : (k : Nat) → (Slots k → R) → Slots k → R
  | 0, f => f
  | k+1, f => fun ij => fit s h k (fun t => backward s h (fun v => f (v,t)) ij.1) ij.2

theorem recover (s h : R) (hs : s^2=3) (hh : h*2304=1) (k : Nat) (f : Slots k → R) :
    fit s h k (probes s k f) = f := by
  induction k with
  | zero => rfl
  | succ k ih =>
    funext ij
    simp only [fit,probes,one s h hs hh,ih]
    rfl

theorem all256 (s h : R) (hs : s^2=3) (hh : h*2304=1) (f g : Slots 4 → R)
    (same : probes s 4 f=probes s 4 g) : f=g := by
  rw [← recover s h hs hh 4 f,same,recover s h hs hh 4 g]

theorem sharedLoss (p q r a b : R) :
    (a*p*b*q-a*q*b*p)*r=0 := by grind

-- Any one mask misses a coefficient in the dual basis of endpoint contrasts.
def pick (target observed : Bool) : Int :=
  let u := if observed then 5 else 13
  let v := if observed then 3 else -5
  if target then 5*u+13*v else 3*u-5*v

theorem delta (t b : Bool) : pick t b = if t=b then 64 else 0 := by
  cases t <;> cases b <;> decide +kernel

theorem mask (a b c d u v w t : Bool) :
    pick a u*pick b v*pick c w*pick d t =
      if (a,b,c,d)=(u,v,w,t) then 64^4 else 0 := by
  simp only [delta,Prod.mk.injEq]
  by_cases u1 : a=u <;> by_cases u2 : b=v <;> by_cases u3 : c=w <;>
    by_cases u4 : d=t <;> simp [u1,u2,u3,u4]

def ranks (j : Nat) :=
  16 + 32*min j 2 + 24*min j 3 + 8*min j 4 + min j 5

theorem series : [1,2,3,4,5,6].map ranks=[81,146,179,188,189,189] ∧
    2^4=16 ∧ 6^4=1296 := by decide +kernel

theorem rangeIdentity (c : R) :
    13*(-1-4*c)+5*(9+4*c)=32*(1-c) ∧
    3*(9+4*c)-5*(-1-4*c)=32*(1+c) := by grind

theorem ceiling (q : R) :
    32^2-(65*q-7)^2=(65*q+25)*(39-65*q) := by grind

theorem triad (p q t s : R) (hs : s*s=3) :
    (t+2*q)^2+(t-q+s*p)^2+(t-q-s*p)^2=3*t^2+6*(p^2+q^2) := by grind

-- Gram in (N,Z) order scaled by 27781.
theorem gram :
    2249*5*5 < 2249*13*13 ∧ 4274-2249=2025 ∧
    27781*((-5:Int)*2249*5+3*2025*13)=2275*4274*65 ∧
    27781*(25*2249*25+9*2025*169)=6901*4274*65^2 ∧
    2*10440+6901=27781 := by decide +kernel

theorem minimum :
    27781*(-7:Int)+2275*65=6656 *(-7) ∧
    2275*(-7:Int)+6901*65=6656 *65 ∧
    27781+6901=6656+28026 ∧ 6656 < 10440 ∧ 10440<28026 ∧
    32^2*27781=6656*(65^2+7^2) := by decide +kernel

theorem band (l a b c d : R) :
    l^4-a*b*c*d=(l-a)*l^3+a*(l-b)*l^2+a*b*(l-c)*l+a*b*c*(l-d) := by grind

end Latitude
#print axioms Latitude.one
#print axioms Latitude.recover
#print axioms Latitude.all256
#print axioms Latitude.sharedLoss
#print axioms Latitude.delta
#print axioms Latitude.mask
#print axioms Latitude.series
#print axioms Latitude.rangeIdentity
#print axioms Latitude.ceiling
#print axioms Latitude.triad
#print axioms Latitude.gram
#print axioms Latitude.minimum
#print axioms Latitude.band
