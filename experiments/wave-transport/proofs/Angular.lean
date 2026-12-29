import Std

namespace Angular
open Lean.Grind Std
set_option maxHeartbeats 20000000

def slot (u v : Nat) := (max u v, (u:Int)-(v:Int))
def decode (l : Nat) (m : Int) := (l-(-m).toNat,l-m.toNat)
theorem inverse (u v : Nat) : decode (slot u v).1 (slot u v).2 = (u,v) := by
  simp only [slot,decode,Prod.mk.injEq]
  omega
theorem onto (l : Nat) (m : Int) (lo : -(l:Int) ≤ m) (hi : m ≤ l) :
    slot (decode l m).1 (decode l m).2=(l,m) := by
  simp only [slot,decode,Prod.mk.injEq]
  omega

theorem square (l : Nat) : (l+1)^2=l^2+(2*l+1) := by grind
theorem positions : slot 8 0=(8,8) ∧ slot 4 4=(4,0) ∧ (8+9-1)%9=7 := by decide +kernel

def order (a : Nat) := if a=1 then (-1:Int) else if a=3 then 1 else 0
def total (k : Nat) := order (k%4)+order (k/4%4)+order (k/16%4)+order (k/64)
def count (m : Nat) := ((List.range 256).filter fun k => total k=m).length
def mult (j : Nat) := count j-count (j+1)
def axial (n l : Nat) :=
  ((List.range 9).map fun (i : Nat) => min (count (4-i:Int).natAbs) (n*(l+1-(4-i:Int).natAbs))).sum
def full (n : Nat) := ((List.range 5).map fun j => (2*j+1)*min n (mult j)).sum

theorem weights : (List.range 6).map count=[70,56,28,8,1,0] := by decide +kernel
theorem harmonics : (List.range 5).map mult=[14,28,20,7,1] ∧
    14+3*28+5*20+7*7+9=256 := by decide +kernel
theorem bounds : axial 1 8=53 ∧ axial 4 7=154 ∧ axial 4 8=174 ∧
    full 1=25 ∧ full 4=73 := by decide +kernel

variable {R : Type} [CommRing R]

theorem addOne (l : R) : (2*l+1)*3=(2*l-1)+(2*l+1)+(2*l+3) := by grind

-- Raising the highest vectors in V_l tensor V_1.
theorem high (l v w : R) :
    l*v-l*v=0 ∧ l*(2*l-1)*v-(2*l-1)*l*v=0 ∧
    -(2*l-1)*w+(2*l-1)*w=0 := by grind

theorem normStep (l m : R) :
    (l+m)*(l-m+1)-(l+m+1)*(l-m)=2*m := by grind

theorem diagonal (t a b v p q x y : R) :
    (a*t)*(b*v)+(p*t)*(q*x) + y*t=t*(a*b*v+p*q*x+y) := by grind

theorem stokes (n x y z : R) (unit : n^2=x^2+y^2+z^2) (a b : R) :
    (n*n-x*x-y*y-z*z)*a*b=0 := by grind

-- Cramer's rule on two baseline differences, with global flat remainder.
theorem layers (p q u v s h : R) :
    let a := (p-1)*s+(q-1)*h
    let b := (u-1)*s+(v-1)*h
    let t := (p-1)*(v-1)-(q-1)*(u-1)
    (v-1)*a-(q-1)*b=t*s ∧ (p-1)*b-(u-1)*a=t*h := by grind

theorem remainder (p q s e h r d : R) :
    p*s+(e+d)+q*h+(r-d)=p*s+e+q*h+r := by grind

theorem counts : 72*3+9=225 ∧ 80*3+1=241 ∧ 241+81=322 ∧ 4*81=324 := by
  decide +kernel

end Angular
#print axioms Angular.inverse
#print axioms Angular.onto
#print axioms Angular.square
#print axioms Angular.positions
#print axioms Angular.weights
#print axioms Angular.harmonics
#print axioms Angular.bounds
#print axioms Angular.addOne
#print axioms Angular.high
#print axioms Angular.normStep
#print axioms Angular.diagonal
#print axioms Angular.stokes
#print axioms Angular.layers
#print axioms Angular.remainder
#print axioms Angular.counts
