import Std
namespace Visibility
open Lean.Grind Std
set_option maxHeartbeats 5800000
variable {R : Type} [CommRing R]

def h (x : R) := 256*x^2-1440*x+3321
def wt (v : R) := (9+4*v)*(64*v^3-80*v^2-180*v+369)
def out (v : R) := 9+4*v
def top (v : R) := -1-4*v
def mid (x : R) := 16*x-9
def den (x : R) := 81-16*x
def low (x : R) := 512*x
def poly (x : R) := 3321-4284*x+4352*x^2-1024*x^3

theorem pure (v : R) : (9+4*v)^2-(4+8*v)^2-(-1-4*v)^2=64*(1-v^2) := by grind

theorem midpoint (v : R) :
    top v*out (-v)+top (-v)*out v=2*mid (v^2) ∧
    top (-v)*out v-top v*out (-v)=64*v ∧ out v*out (-v)=den (v^2) := by
  simp only [top,mid,out,den]
  grind

theorem norm (x : R) :
    (den x)^2+(mid x)^2=2*h x ∧ (32:R)^2*x=2*low x := by
  simp only [h,low,den,mid]
  grind

theorem weights (v : R) : wt v+wt (-v)=2*h (v^2) := by
  simp only [wt,h]
  grind

theorem first (v : R) :
    wt v*top v*out (-v)+wt (-v)*top (-v)*out v=
    2*mid (v^2)*(h (v^2)-low (v^2)) := by
  simp only [wt,h,low,mid,top,out]
  grind

theorem second (v : R) :
    wt v*(top v*out (-v))^2+wt (-v)*(top (-v)*out v)^2=
    2*(mid (v^2))^2*(h (v^2)-low (v^2))+2*low (v^2)*(den (v^2))^2 := by
  simp only [wt,h,low,mid,top,out,den]
  grind

theorem transverse (v : R) :
    4*(wt v*((1+2*v)*out (-v))^2 + wt (-v)*((1-2*v)*out v)^2) -
      low (v^2)*(den (v^2))^2 = 8*poly (v^2)*den (v^2) := by
  simp only [wt,out,low,den,poly]
  grind

theorem sign (x : R) : poly x=832*(2*x-1)^2+1533+(956+1024*x^2)*(1-x) := by
  simp only [poly]
  grind

theorem gain (x y : R) :
    y*h x-x*h y=(y-x)*(3321-256*x*y) := by
  simp only [h]
  grind

theorem room : 3321>256 ∧ 369>64+80+180 ∧ 3321>1440+2*512 := by decide +kernel

end Visibility
#print axioms Visibility.pure
#print axioms Visibility.midpoint
#print axioms Visibility.norm
#print axioms Visibility.weights
#print axioms Visibility.first
#print axioms Visibility.second
#print axioms Visibility.transverse
#print axioms Visibility.sign
#print axioms Visibility.gain
#print axioms Visibility.room
