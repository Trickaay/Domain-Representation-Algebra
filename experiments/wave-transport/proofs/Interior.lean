import Std
import Limit
import Rivals

namespace Interior
open Lean.Grind Std Limit
set_option maxHeartbeats 2200000
set_option maxRecDepth 7500
attribute [local instance] Semiring.natCast Ring.intCast

def letter (i : Nat) : Rivals.Axis :=
  match i%4 with
  | 0 => .N
  | 1 => .X
  | 2 => .Y
  | _ => .Z
def unpack (i : Nat) : Rivals.Word :=
  (letter (i/64), letter (i/16), letter (i/4), letter i)
def digit : Rivals.Axis → Nat
  | .N => 0
  | .X => 1
  | .Y => 2
  | .Z => 3
def pack (v : Rivals.Word) := 64*digit v.1 + 16*digit v.2.1 + 4*digit v.2.2.1 + digit v.2.2.2

theorem labels : ((List.range 256).all fun i => pack (unpack i) == i) = true := by decide +kernel
theorem indexOK (i : Nat) (h : i < 256) : pack (unpack i) = i :=
  eq_of_beq (List.all_eq_true.mp labels i (List.mem_range.mpr h))
theorem extrasNonzero (j : Nat) (p : j ∈ extras) : j < 256 ∧ j ≠ 0 := by
  have h := List.mem_filter.mp p
  exact ⟨List.mem_range.mp h.1,by intro e; subst j; revert p; decide +kernel⟩

variable {R : Type} [Field R]
def e (j i : Nat) : R := if i=j then 1 else 0
def a (j i : Nat) : R := e 0 i + e j i
def b (j i : Nat) : R := e 0 i - e j i

/-- The generating pairs used below are the actual signed travelling and
    standing ensembles from Rivals, in its exact integer units. -/
theorem generators (j i : Nat) (h : j ∈ extras) (small : i < 256) :
    (Int.cast (Rivals.left (unpack j) (unpack i)) : R) = 16 * a j i ∧
    (Int.cast (Rivals.right (unpack j) (unpack i)) : R) = 16 * b j i := by
  obtain ⟨hj,nj⟩ := extrasNonzero j h
  have inv (k : Nat) (hk : k<256) : unpack i = unpack k ↔ i=k := by
    constructor
    · intro t
      rw [← indexOK i small, t, indexOK k hk]
    · exact congrArg unpack
  have diff : unpack j ≠ Rivals.blank := by
    intro u
    have t := indexOK j hj
    rw [u] at t
    exact nj t.symm
  obtain ⟨x,y⟩ := Rivals.endpoints (unpack j) (unpack i) diff
  rw [x,y]
  have empty : unpack i = Rivals.blank ↔ i=0 := inv 0 (by decide)
  simp only [empty,inv j hj,a,b,e]
  split <;> split <;> grind

/-- Each generating pair has coefficients (h-d j, h+d j). -/
def mixture (h : R) (d : Table R) : List Nat → Table R
  | [], _ => 0
  | j :: tail, i => (h-d j)*a j i + (h+d j)*b j i + mixture h d tail i

theorem formula (h : R) (d : Table R) (s : List Nat) (unique : s.Nodup) (i : Nat) :
    mixture h d s i = 2*(Nat.cast s.length:R)*h*e 0 i -
      (if i ∈ s then 2*d i else 0) := by
  induction s with
  | nil => simp only [mixture,List.length_nil,Semiring.natCast_zero,List.not_mem_nil,ite_false]; grind
  | cons j l ih =>
    obtain ⟨hj,unique⟩ := List.nodup_cons.mp unique
    rw [mixture,ih unique,List.length_cons,Semiring.natCast_succ]
    unfold a b
    by_cases hij : i=j
    · subst i
      rw [show (e j j:R)=1 by simp [e]]
      simp only [List.mem_cons,true_or,ite_true,ite_eq_right hj]
      grind
    · rw [show (e j i:R)=0 by simp [e,hij]]
      simp only [List.mem_cons,hij,false_or]
      grind

theorem scaled (ask : Ask R) (x v : Table R) (t : R) (n : Nat)
    (h : Silent (route ask x n) v) :
    listen ask (fun i => x i - t * v i) n = listen ask x n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    have a := h (ask (listen ask x k)) (by simp [route])
    have tail : Silent (route ask x k) v := fun r hr => h r (by simp [route,hr])
    rw [listen,listen,ih tail]
    rw [Row.law,a]
    congr 1
    grind

variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

theorem bounded (s : List Nat) (f : Table R) :
    ∃ M : R, 0<M ∧ ∀ i∈s, -M < f i ∧ f i < M := by
  induction s with
  | nil => exact ⟨1, by grind, by simp⟩
  | cons i s ih =>
    obtain ⟨M,p,h⟩ := ih
    by_cases z : 0 ≤ f i
    · refine ⟨M+f i,by grind,?_⟩
      intro j hj
      rcases List.mem_cons.mp hj with eq | m
      · grind
      · have := h j m
        grind
    · refine ⟨M-f i,by grind,?_⟩
      intro j hj
      rcases List.mem_cons.mp hj with eq | m
      · grind
      · have := h j m
        grind

theorem shrink (s : List Nat) (v : Table R) (h : R) (p : 0<h) :
    ∃ t : R, 0<t ∧ ∀ i∈s, 0<h-t*v i ∧ 0<h+t*v i := by
  obtain ⟨M,pos,bound⟩ := bounded s v
  let t := h*M⁻¹
  have ht : 0<t := OrderedRing.mul_pos p (Field.IsOrdered.inv_pos_iff.mpr pos)
  have k : t*M = h := by
    have u := Field.inv_mul_cancel (show M≠0 by grind)
    dsimp [t]
    grind
  refine ⟨t,ht,?_⟩
  intro i hi
  obtain ⟨low,high⟩ := bound i hi
  have m := (Field.IsOrdered.mul_lt_mul_iff_of_pos_left ht).mpr low
  have n := (Field.IsOrdered.mul_lt_mul_iff_of_pos_left ht).mpr high
  have q : t*(-M) = -(t*M) := by grind
  rw [q,k] at m
  rw [k] at n
  grind

def Physical (x : Table R) : Prop :=
  ∃ (h : R) (d : Table R), 350*h=1 ∧
     (∀ j∈extras, 0<h-d j ∧ 0<h+d j) ∧ x = mixture h d extras

omit [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] in
theorem normalized (h t : R) (v : Table R) (u : 350*h=1) (p : Supported extras v) :
    mixture h (fun i => t*v i) extras = fun i => e 0 i - (2*t)*v i := by
  have nd : extras.Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range
  funext i
  rw [formula h _ extras nd i, count,show (Nat.cast 175:R) = 175 from Semiring.natCast_eq_ofNat 175]
  have u' : 2*(175:R)*h=1 := by grind
  rw [u']
  by_cases mem : i ∈ extras
  · rw [ite_eq_left mem]
    grind
  · rw [ite_eq_right mem,p i mem]
    grind

theorem fixedPowers (x : Table R) (hx : Physical x) (i : Nat) (hi : i ∉ extras) :
    x i = e 0 i := by
  obtain ⟨h,d,u,_,hxd⟩ := hx
  have nd : extras.Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range
  rw [hxd,formula h d extras nd i,count,show (Nat.cast 175:R) = 175 from Semiring.natCast_eq_ofNat 175,ite_eq_right hi]
  grind

theorem unitPower (x : Table R) (hx : Physical x) : x 0 = 1 := by
  rw [fixedPowers x hx 0 (by decide +kernel)]
  simp [e]

/-- The lower bound survives an ensemble constraint. Each table is a
    convex mixture of exactly the paired generators above. Each weight is
    strictly positive. By construction every lane has unit power. -/
theorem positiveMixtures (ask : Ask R) (n : Nat) (short : n < 175) :
    ∃ x y : Table R, Physical x ∧ Physical y ∧
       (∃ i ∈ extras, x i ≠ y i) ∧ (∀ i, i ∉ extras → x i = y i) ∧
       listen ask x n = listen ask y n := by
  let x : Table R := e 0
  have nd : extras.Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range
  obtain ⟨v,p,⟨j,nz⟩,silent⟩ := nullDirection (route ask x n) extras nd
      (by rwa [routeLength,count])
  have jmem : j ∈ extras := Classical.byContradiction fun out => nz (p j out)
  let h := (350:R)⁻¹
  have hpos : 0<h := Field.IsOrdered.inv_pos_iff.mpr (by grind)
  have u : 350*h=1 := Field.mul_inv_cancel (by grind)
  obtain ⟨t,ht,safe⟩ := shrink extras v h hpos
  let y : Table R := fun i => x i - (2*t)*v i
  have left : Physical x := by
    refine ⟨h,fun i => 0*v i,u,?_,?_⟩
    · intros; grind
    · rw [normalized h 0 v u p]
      funext i
      change e 0 i = e 0 i - 2*0*v i
      grind
  have right : Physical y :=
    ⟨h,fun i => t*v i,u,safe,(normalized h t v u p).symm⟩
  refine ⟨x,y,left,right,⟨j,jmem,?_⟩,?_,(scaled ask x v (2*t) n silent).symm⟩
  · intro eq
    change x j = x j - 2*t*v j at eq
    have zero : 2*t*v j = 0 := by grind
    rcases Field.of_mul_eq_zero zero with bad | bad
    · have pos : 0 < 2*t := OrderedRing.mul_pos (by grind) ht
      grind
    · contradiction
  · intro i hi
    rw [fixedPowers x left i hi,fixedPowers y right i hi]

end Interior

#print axioms Interior.labels
#print axioms Interior.indexOK
#print axioms Interior.extrasNonzero
#print axioms Interior.generators
#print axioms Interior.formula
#print axioms Interior.scaled
#print axioms Interior.bounded
#print axioms Interior.shrink
#print axioms Interior.normalized
#print axioms Interior.fixedPowers
#print axioms Interior.unitPower
#print axioms Interior.positiveMixtures
