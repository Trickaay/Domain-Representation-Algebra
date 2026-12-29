import Std

/- Rational binary tensor words, no external libraries.
   false stands for a, true for b. E turns b into a, F turns a into b.
   Each operator acts in every slot, summed over slots.
   This file proves linear algebra. No assertion about a particular Hodge group is assumed or proved. -/
namespace AllLengths
open Lean.Grind
set_option maxHeartbeats 1600000
set_option maxRecDepth 5000

inductive Word : Nat → Type where
  | nil : Word 0
  | cons {n : Nat} (b : Bool) (w : Word n) : Word (n+1)
open Word
abbrev V (n : Nat) := Word n → Rat
variable {n : Nat}

def zero : V n := fun _ => 0
def add (v u : V n) : V n := fun w => v w + u w
def scale (r : Rat) (v : V n) : V n := fun w => r * v w
def cut (v : V (n+1)) (b : Bool) : V n := fun w => v (cons b w)
def weight : {n : Nat} → Word n → Int
  | _, nil => 0
  | _, cons false w => weight w + 1
  | _, cons true w => weight w - 1

def d (a : Bool) : {n : Nat} → V n → V n
  | _, _, nil => 0
  | _, v, cons b w => d a (cut v b) w + if b = a then cut v (!b) w else 0

abbrev E : V n → V n := d false
abbrev F : V n → V n := d true

theorem d_zero (a : Bool) : d a (zero : V n) = zero := by
  funext w
  induction w with
  | nil => rfl
  | cons b w ih =>
    rw [d,show cut zero b = zero from rfl,ih]
    simp [zero,cut]; grind

theorem d_add (a : Bool) (v u : V n) : d a (add v u) = add (d a v) (d a u) := by
  funext w
  induction w with
  | nil => change (0:Rat)=0+0; grind
  | cons b w ih =>
    rw [d, show cut (add v u) b = add (cut v b) (cut u b) from rfl, ih]
    change (_ + _ : Rat) = d a v (cons b w) + d a u (cons b w)
    simp only [d,add,cut]
    split <;> grind

theorem d_scale (a : Bool) (r : Rat) (v : V n) : d a (scale r v) = scale r (d a v) := by
  funext w
  induction w with
  | nil => change (0:Rat)=r*0; grind
  | cons b w ih =>
    rw [d, show cut (scale r v) b = scale r (cut v b) from rfl, ih]
    change (_ + _ : Rat) = r * d a v (cons b w)
    simp only [d,scale,cut]
    split <;> grind

theorem commutator (v : V n) (w : Word n) :
    E (F v) w = F (E v) w + (weight w : Rat) * v w := by
  induction w with
  | nil => change (0:Rat)=0+0*v nil; grind
  | cons b w ih =>
    have lf : cut (F v) false = F (cut v false) := by
      funext t
      change d true v (cons false t) = _
      simp [d,F]; grind
    have rt : cut (E v) true = E (cut v true) := by
      funext t
      change d false v (cons true t) = _
      simp [d,E]; grind
    have lt : cut (E v) false = add (E (cut v false)) (cut v true) := by
      funext t
      change d false v (cons false t) = _
      simp [d,E,add]
    have rf : cut (F v) true = add (F (cut v true)) (cut v false) := by
      funext t
      change d true v (cons true t) = _
      simp [d,F,add]
    cases b with
    | false =>
      change d false (F v) (cons false w) = d true (E v) (cons false w) + _ * _
      simp only [d, lf, lt, d_add, weight, Rat.intCast_add]
      have hh := ih (cut v false)
      change d false (d true (cut v false)) w + cut (F v) true w = _
      rw [rf]
      simp only [add, E,F,Rat.intCast_ofNat] at hh ⊢
      change _ = _ + _ * cut v false w
      grind
    | true =>
      change d false (F v) (cons true w) = d true (E v) (cons true w) + _ * _
      simp only [d, rf, rt, d_add, weight, Rat.intCast_sub]
      have hh := ih (cut v true)
      simp only [Bool.true_eq_false, ite_false, ite_true, Bool.not_true, lt, add, E,F,Rat.intCast_ofNat] at hh ⊢
      change _ = _ + _ * cut v true w
      grind

def Layer (q : Int) (v : V n) : Prop := ∀ w, weight w ≠ q → v w = 0

theorem bound (w : Word n) : -(n:Int) ≤ weight w ∧ weight w ≤ n := by
  induction w with
  | nil => simp [weight]
  | cons b w ih => cases b <;> rw [weight] <;> omega

theorem shift (a : Bool) (q : Int) (v : V n) (hv : Layer q v) :
    Layer (q + if a then -2 else 2) (d a v) := by
  intro w
  induction w generalizing q with
  | nil => intro; rfl
  | cons b w ih =>
    intro h
    cases b <;> cases a <;> simp [weight] at h <;> simp [d]
    all_goals
      have ht : Layer (q-1) (cut v false) := by
        intro s hs
        apply hv
        rw [weight]
        omega
      have hb : Layer (q+1) (cut v true) := by
        intro s hs
        apply hv
        rw [weight]
        omega
      first
      | rw [ih _ _ ht (by simp; omega)]
      | rw [ih _ _ hb (by simp; omega)]
      first
      | solve | grind
      | rw [hb w (by omega)]; grind
      | rw [ht w (by omega)]; grind

def rep (a : Bool) : Nat → V n → V n
  | 0,v => v
  | j+1,v => d a (rep a j v)

theorem rep_zero (a : Bool) (j : Nat) : rep a j (zero : V n) = zero := by
  induction j with
  | zero => rfl
  | succ j ih => rw [rep,ih,d_zero]

theorem rep_layer (a : Bool) (j : Nat) (q : Int) (v : V n) (hv : Layer q v) :
    Layer (q + (if a then -2 else 2) * (j:Int)) (rep a j v) := by
  induction j with
  | zero => simpa [rep] using hv
  | succ j ih =>
    have tmp := shift a _ _ ih
    rw [rep]
    rw [show q + (if a then -2 else 2) * ((j.succ:Int)) =
        q + (if a then -2 else 2) * (j:Int) + (if a then -2 else 2) by cases a <;> simp <;> omega]
    exact tmp

theorem beyond (a : Bool) (m : Nat) (v : V n) (h : n < 2*(m+1)) (hv : Layer 0 v) :
    rep a (m+1) v = zero := by
  funext w
  apply rep_layer a (m+1) 0 v hv
  have := bound w
  cases a <;> simp <;> omega

theorem comm_layer (q : Int) (v : V n) (hv : Layer q v) :
    E (F v) = add (F (E v)) (scale (q:Rat) v) := by
  funext w
  rw [commutator]
  unfold add scale
  by_cases hw : weight w=q
  · rw [hw]
  · rw [hv w hw]
    grind

/-- Raising through j+1 lowering operators on a vector of weight q. -/
theorem cross (j : Nat) (q : Int) (v : V n) (hv : Layer q v) :
    E (rep true (j+1) v) = add (rep true (j+1) (E v))
      (scale (((j:Rat)+1) * ((q:Rat)-(j:Rat))) (rep true j v)) := by
  induction j with
  | zero =>
    change E (F v) = _
    rw [comm_layer q v hv]
    funext w
    simp only [add,scale,rep,F]
    grind
  | succ j ih =>
    change E (F (rep true (j+1) v)) = _
    have ht : Layer (q-2*((j+1:Nat):Int)) (rep true (j+1) v) := by
      rw [show q-2*((j+1:Nat):Int) = q + (if true then -2 else 2) * ((j+1:Nat):Int) by simp; omega]
      exact rep_layer true (j+1) q v hv
    rw [comm_layer _ _ ht, ih]
    unfold F
    rw [d_add, d_scale]
    funext w
    simp only [add, scale, rep, Rat.intCast_sub, Rat.intCast_mul, Rat.intCast_natCast, Rat.intCast_ofNat, Rat.natCast_add]
    grind

theorem lower_vanishes (v : V n) (hv : Layer 0 v) (he : E v=zero) (j : Nat)
    (h : rep true (j+1) v=zero) : F v=zero := by
  induction j with
  | zero => exact h
  | succ j ih =>
    apply ih
    have eq := cross (j+1) 0 v hv
    rw [h, he, rep_zero] at eq
    change d false zero = _ at eq
    rw [d_zero] at eq
    funext w
    have f := congrFun eq w
    simp only [zero,add,scale] at f ⊢
    have hp : (j:Rat)+1 ≠ 0 := by grind
    have hq : (j:Rat)+2 ≠ 0 := by grind
    grind

theorem layer_add (q : Int) (v u : V n) (hv : Layer q v) (hu : Layer q u) :
    Layer q (add v u) := by
  intro w hw
  unfold add
  rw [hv w hw,hu w hw]
  grind

theorem layer_scale (q : Int) (v : V n) (s : Rat) (hv : Layer q v) :
    Layer q (scale s v) := by
  intro w hw
  unfold scale
  rw [hv w hw]
  grind

def denom (j : Nat) : Rat := ((j:Rat)+1)*((j:Rat)+2)
def coeff : Nat → Rat
  | 0 => 1
  | j+1 => -(coeff j) / denom j

theorem coeff_step (j : Nat) : coeff (j+1) * denom j = -(coeff j) := by
  rw [coeff]
  apply Rat.div_mul_cancel
  unfold denom
  rw [Ne, Rat.mul_eq_zero]
  grind

def term (j : Nat) (v : V n) := rep true j (rep false j v)
def remTerm (j : Nat) (v : V n) := rep true j (rep false (j+1) v)
def poly : Nat → V n → V n
  | 0,v => v
  | j+1,v => add (poly j v) (scale (coeff (j+1)) (term (j+1) v))

theorem term_step (v : V n) (hv : Layer 0 v) (j : Nat) :
    E (term (j+1) v) = add (remTerm (j+1) v) (scale (denom j) (remTerm j v)) := by
  have ht : Layer (2*((j+1:Nat):Int)) (rep false (j+1) v) := by
    simpa using rep_layer false (j+1) 0 v hv
  unfold term
  rw [cross _ _ _ ht]
  have ratio : ((j:Rat)+1) * (((2*((j+1:Nat):Int) : Int):Rat)-(j:Rat)) = denom j := by
    unfold denom
    simp only [Rat.intCast_mul,Rat.intCast_ofNat,Rat.intCast_natCast,Rat.natCast_add]
    grind
  rw [ratio]
  rfl

theorem polynomial_raises (v : V n) (hv : Layer 0 v) (m : Nat) :
    E (poly m v) = scale (coeff m) (remTerm m v) := by
  induction m with
  | zero =>
    funext w
    change E v w = (1:Rat) * E v w
    grind
  | succ j ih =>
    rw [poly]
    change d false (add _ _) = _
    rw [d_add,d_scale]
    change add (E (poly j v)) (scale (coeff (j+1)) (E (term (j+1) v))) = _
    rw [ih,term_step v hv j]
    funext w
    simp only [add,scale]
    have := coeff_step j
    grind

theorem polynomial_layer (v : V n) (hv : Layer 0 v) (m : Nat) :
    Layer 0 (poly m v) := by
  induction m with
  | zero => exact hv
  | succ j ih =>
    rw [poly]
    apply layer_add _ _ _ ih
    apply layer_scale
    have h := rep_layer true (j+1) _ _ (rep_layer false (j+1) 0 v hv)
    rw [show (0:Int)+(if false then -2 else 2)*((j+1:Nat):Int)
               +(if true then -2 else 2)*((j+1:Nat):Int) = 0 from by simp; omega] at h
    exact h

theorem rep_succ (a : Bool) (v : V n) (m : Nat) :
    rep a (m+1) v = rep a m (d a v) := by
  induction m with
  | zero => rfl
  | succ j ih =>
    change d a (rep a (j+1) v) = d a (rep a j (d a v))
    rw [ih]

theorem polynomial_fixes (v : V n) (he : E v = zero) (m : Nat) : poly m v=v := by
  induction m with
  | zero => rfl
  | succ j ih =>
    rw [poly,ih,term,rep_succ false]
    change d false v = zero at he
    rw [he,rep_zero,rep_zero]
    funext w
    unfold add scale zero
    grind

def Invariant (v : V n) : Prop := Layer 0 v ∧ E v=zero ∧ F v=zero

theorem polynomial_invariant (v : V n) (hv : Layer 0 v) (m : Nat) (hm : n < 2*(m+1)) :
    Invariant (poly m v) := by
  have hl := polynomial_layer v hv m
  have he : E (poly m v)=zero := by
    rw [polynomial_raises v hv,remTerm,beyond false m v hm hv,rep_zero]
    funext w
    unfold scale zero
    grind
  exact ⟨hl, he, lower_vanishes _ hl he m (beyond true m _ hm hl)⟩

theorem parity (w : Word n) : weight w % 2 = (n:Int) % 2 := by
  induction w with
  | nil => rfl
  | cons b w ih => cases b <;> rw [weight] <;> omega

/-- On a word of length 2m, B m x acts by the balanced-word polynomial in its weight x. -/
def B : Nat → Int → Rat
  | 0,_ => 1
  | j+1,x => B j x * (1 - (x:Rat)^2 / (2*((j:Rat)+1))^2)

theorem B_zero (m : Nat) : B m 0=1 := by
  induction m with
  | zero => rfl
  | succ j ih =>
    rw [B,ih]
    grind

theorem B_kill (m : Nat) (x : Int) (h : x ≠ 0) (p : x%2 = 0)
    (low : -2*(m:Int) ≤ x) (high : x ≤ 2*(m:Int)) : B m x = 0 := by
  induction m with
  | zero => omega
  | succ j ih =>
    rw [B]
    by_cases hj : -2*(j:Int) ≤ x ∧ x ≤ 2*(j:Int)
    · rw [ih hj.1 hj.2]
      grind
    have hh : (x:Rat)^2 = (2*((j:Rat)+1))^2 := by
      have d : x = 2*((j:Int)+1) ∨ x = -(2*((j:Int)+1)) := by omega
      rcases d with r|r
      · rw [r]
        simp only [Rat.intCast_mul, Rat.intCast_add, Rat.intCast_ofNat, Rat.intCast_natCast]
      · rw [r]
        simp only [Rat.intCast_neg,Rat.intCast_mul, Rat.intCast_add, Rat.intCast_ofNat, Rat.intCast_natCast]
        grind
    rw [hh]
    have hp : (2*((j:Rat)+1))^2 ≠ 0 := by
      have : (j:Rat)+1 ≠ 0 := by grind
      grind
    grind

def balance (v : V n) : V n := fun w => if weight w=0 then v w else 0

theorem balance_is_polynomial (m : Nat) (v : V (2*m)) :
    balance v = fun w => B m (weight w) * v w := by
  funext w
  have hb := bound w
  have hp := parity w
  unfold balance
  by_cases h : weight w = 0
  · rw [h,B_zero]
    simp
  · rw [B_kill m (weight w) h (by omega) (by omega) (by omega),ite_eq_right h]
    grind

theorem balance_odd (m : Nat) (v : V (2*m+1)) : balance v = zero := by
  funext w
  have hp := parity w
  unfold balance zero
  rw [ite_eq_right (by omega)]

theorem balance_layer (v : V n) : Layer 0 (balance v) := by
  intro w h
  unfold balance
  rw [ite_eq_right h]

theorem balance_fixes (v : V n) (h : Layer 0 v) : balance v = v := by
  funext w
  unfold balance
  split
  · rfl
  · exact (h w (by assumption)).symm

def project (v : V n) := poly (n/2) (balance v)

theorem even_formula (m : Nat) (v : V (2*m)) :
    project v = poly m (fun w => B m (weight w) * v w) := by
  unfold project
  rw [balance_is_polynomial,show 2*m/2 = m by omega]

theorem project_invariant (v : V n) : Invariant (project v) :=
  polynomial_invariant _ (balance_layer v) _ (by omega)

theorem project_fixes (v : V n) (h : Invariant v) : project v = v := by
  unfold project
  rw [balance_fixes v h.1,polynomial_fixes v h.2.1]

theorem project_iff (v : V n) : project v = v ↔ Invariant v := by
  constructor
  · intro h
    exact h ▸ project_invariant v
  · exact project_fixes v

theorem project_twice (v : V n) : project (project v) = project v :=
  project_fixes _ (project_invariant v)

theorem odd_vanishes (m : Nat) (v : V (2*m+1)) : project v = zero := by
  unfold project
  rw [balance_odd, polynomial_fixes _ (d_zero false)]

/-- A map on rational coefficient tables preserves addition and scalar multiplication. -/
structure Linear (g : V n → V n) : Prop where
  plus : ∀ v u, g (add v u) = add (g v) (g u)
  times : ∀ c v, g (scale c v) = scale c (g v)

theorem Linear.zero_map {g : V n → V n} (l : Linear g) : g zero = zero := by
  have h := l.plus zero zero
  have t : add (zero : V n) zero = zero := by funext w; unfold zero add; grind
  rw [t] at h
  funext w
  have e := congrFun h w
  unfold add at e
  change g zero w=0
  grind

theorem Linear.after {g f : V n → V n} (l : Linear g) (r : Linear f) :
    Linear (fun v => g (f v)) :=
  ⟨fun v u => by rw [r.plus,l.plus],fun c v => by rw [r.times,l.times]⟩

theorem Linear.sum {g f : V n → V n} (l : Linear g) (r : Linear f) :
    Linear (fun v => add (g v) (f v)) := by
  constructor
  · intro v u
    rw [l.plus,r.plus]
    funext w; unfold add; grind
  · intro c v
    rw [l.times,r.times]
    funext w; unfold add scale; grind

theorem Linear.scaled {g : V n → V n} (l : Linear g) (r : Rat) :
    Linear (fun v => scale r (g v)) := by
  constructor
  · intro v u
    rw [l.plus]
    funext w; unfold add scale; grind
  · intro c v
    rw [l.times]
    funext w; unfold scale; grind

theorem linear_rep (a : Bool) (j : Nat) : Linear (rep (n:=n) a j) := by
  induction j with
  | zero => exact ⟨fun _ _ => rfl, fun _ _ => rfl⟩
  | succ j ih =>
    have h : Linear (d (n:=n) a) := ⟨d_add a,d_scale a⟩
    exact h.after ih

theorem linear_poly (m : Nat) : Linear (poly (n:=n) m) := by
  induction m with
  | zero => exact ⟨fun _ _ => rfl, fun _ _ => rfl⟩
  | succ j ih =>
    have l : Linear (term (n:=n) (j+1)) :=
      (linear_rep true (j+1)).after (linear_rep false (j+1))
    exact ih.sum (l.scaled (coeff (j+1)))

theorem linear_project : Linear (project (n:=n)) := by
  have h : Linear (balance (n:=n)) := by
    constructor
    · intro v u
      funext w; simp only [balance,add]; split <;> grind
    · intro c v
      funext w; simp only [balance,scale]; split <;> grind
  exact (linear_poly (n/2)).after h

/- A coefficient table with two independent binary alphabets. For equal
    lengths this is the regrouping of words on ac, ad, bc and bd. -/
variable {p : Nat}
abbrev Table (n p : Nat) := Word n → V p
def col (t : Table n p) (z : Word p) : V n := fun w => t w z
def left (t : Table n p) : Table n p := fun w z => project (col t z) w
def right (t : Table n p) : Table n p := fun w => project (t w)
def both (t : Table n p) := right (left t)
def Fixed (t : Table n p) : Prop :=
  (∀ z, Invariant (col t z)) ∧ (∀ w, Invariant (t w))

/-- The row map commutes with the one-slot sum acting on columns. -/
theorem commute (a : Bool) (t : Table n p) (w : Word n) :
    (fun z => d a (col (right t) z) w) =
    project (fun z => d a (col t z) w) := by
  induction w with
  | nil => exact linear_project.zero_map.symm
  | cons b w ih =>
    let u := fun s => t (cons b s)
    have h := ih u
    by_cases hba : b=a
    · simp only [d,ite_eq_left hba]
      change add (fun z => d a (col (right u) z) w) (project (t (cons (!b) w))) =
        project (add (fun z => d a (col u z) w) (t (cons (!b) w)))
      rw [h,linear_project.plus]
    · funext z
      simp only [d, ite_eq_right hba, Rat.add_zero]
      exact congrFun h z

theorem preserve_kernel (a : Bool) (t : Table n p) (h : ∀ z, d a (col t z)=zero) :
    ∀ z, d a (col (right t) z)=zero := by
  intro z
  funext w
  have eq := commute a t w
  simp only [h] at eq
  change _ = project (zero : V p) at eq
  rw [linear_project.zero_map] at eq
  exact congrFun eq z

theorem preserve_columns (t : Table n p) (h : ∀ z, Invariant (col t z)) :
    ∀ z, Invariant (col (right t) z) := by
  intro z
  refine ⟨?_,preserve_kernel false t (fun r => (h r).2.1) z,
             preserve_kernel true t (fun r => (h r).2.2) z⟩
  intro w hw
  have hh : t w=zero := by
    funext r
    exact (h r).1 w hw
  change project (t w) z = 0
  rw [hh,linear_project.zero_map]
  rfl

theorem both_fixed (t : Table n p) : Fixed (both t) :=
  ⟨preserve_columns (left t) (fun z => project_invariant (col t z)),
   fun w => project_invariant (left t w)⟩

theorem both_fixes (t : Table n p) (h : Fixed t) : both t = t := by
  have hl : left t=t := by
    funext w z
    exact congrFun (project_fixes _ (h.1 z)) w
  unfold both
  rw [hl]
  funext w
  exact project_fixes _ (h.2 w)

theorem both_iff (t : Table n p) : both t=t ↔ Fixed t := by
  constructor
  · intro h
    exact h ▸ both_fixed t
  · exact both_fixes t

theorem both_twice (t : Table n p) : both (both t)=both t :=
  both_fixes _ (both_fixed t)

/-- The weight test is itself a consequence of the two differential equations. -/
theorem two_equations (v : V n) : Invariant v ↔ E v=zero ∧ F v=zero := by
  refine ⟨fun h => h.2, ?_⟩
  rintro ⟨he,hf⟩
  refine ⟨?_,he,hf⟩
  intro w hw
  have h := commutator v w
  rw [hf,he] at h
  unfold E F at h
  rw [d_zero,d_zero] at h
  have a : (weight w : Rat) ≠ 0 := by
    intro hz
    apply hw
    exact Rat.intCast_inj.mp hz
  have hz : (weight w:Rat)*v w = 0 := by grind
  exact (Rat.mul_eq_zero.mp hz).resolve_left a

theorem two_equations_per_axis (t : Table n p) :
    both t=t ↔ (∀ z, E (col t z)=zero ∧ F (col t z)=zero) ∧
               (∀ w, E (t w)=zero ∧ F (t w)=zero) := by
  simp only [both_iff,Fixed,two_equations]

/-- Both projections are linear on the *whole* table, including correlated inputs. -/
theorem joint_add (t u : Table n p) :
    both (fun w z => t w z + u w z) = fun w z => both t w z + both u w z := by
  funext w
  have h : left (fun w z => t w z + u w z) w = add (left t w) (left u w) := by
    funext z
    exact congrFun (linear_project.plus (col t z) (col u z)) w
  exact (congrArg project h).trans (linear_project.plus _ _)

theorem joint_scale (r : Rat) (t : Table n p) :
    both (fun w z => r * t w z) = fun w z => r * both t w z := by
  funext w
  have h : left (fun w z => r * t w z) w = scale r (left t w) := by
    funext z
    exact congrFun (linear_project.times r (col t z)) w
  exact (congrArg project h).trans (linear_project.times _ _)

/- Small exact checks bridge the abstract operations and the stored convention. -/
def ab : Word 2 := cons false (cons true nil)
def ba : Word 2 := cons true (cons false nil)
def pair : V 2
  | cons false (cons true nil) => 1
  | cons true (cons false nil) => -1
  | _ => 0
def symm : V 2
  | cons false (cons true nil) => 1
  | cons true (cons false nil) => 1
  | _ => 0

theorem at_two : Layer 0 pair ∧ Layer 0 symm ∧ project pair=pair ∧ project symm=zero := by
  refine ⟨?_,?_,?_,?_⟩
  all_goals
    first | intro w | funext w
    cases w with
    | cons a w =>
      cases w with
      | cons b w =>
        cases w
        cases a <;> cases b <;> decide +kernel

theorem same_half_different_projection :
    scale ((-1:Rat)^2) pair=pair ∧ scale ((-1:Rat)^2) symm=symm ∧
    project pair ab=1 ∧ project symm ab=0 := by
  refine ⟨?_,?_,?_,?_⟩
  · funext w; unfold scale; grind
  · funext w; unfold scale; grind
  · rw [at_two.2.2.1]; rfl
  · rw [at_two.2.2.2]; rfl

def aabb : Word 4 := cons false (cons false (cons true (cons true nil)))
def abab : Word 4 := cons false (cons true (cons false (cons true nil)))
def bbaa : Word 4 := cons true (cons true (cons false (cons false nil)))
def unit4 : V 4
  | cons false (cons false (cons true (cons true nil))) => 1
  | _ => 0

theorem at_four :
    project unit4 aabb = 1/3 ∧ project unit4 abab = -1/6 ∧ project unit4 bbaa = 1/3 := by
  decide +kernel

theorem two_axes_at_four :
    both (fun w z => unit4 w * unit4 z) aabb aabb = 1/9 ∧
    both (fun w z => unit4 w * unit4 z) abab aabb = -1/18 := by
  decide +kernel

def outer (x : V n) (y : V p) : Table n p := fun w z => x w * y z

/-- On a decomposable table this is exactly the tensor product action. -/
theorem factors (x : V n) (y : V p) :
    both (outer x y) = outer (project x) (project y) := by
  have hh : left (outer x y) = outer (project x) y := by
    funext w z
    have cc : col (outer x y) z = scale (y z) x := by
      funext a
      unfold col outer scale
      grind
    change project (col (outer x y) z) w = project x w * y z
    rw [cc,linear_project.times]
    unfold scale
    grind
  unfold both
  rw [hh]
  funext w
  exact linear_project.times (project x w) y

/-- In a table with arbitrary correlations either axis may be projected first. -/
def liftCols (g : V n → V n) (t : Table n p) : Table n p :=
  fun w z => g (col t z) w
def Compatible (g : V n → V n) (p : Nat) : Prop :=
  ∀ t : Table n p, liftCols g (right t)=right (liftCols g t)

theorem Compatible.after {f g : V n → V n} (hf : Compatible f p) (hg : Compatible g p) :
    Compatible (fun v => f (g v)) p := by
  intro t
  change liftCols f (liftCols g (right t))=right (liftCols f (liftCols g t))
  rw [hg t,hf]

theorem Compatible.plus {f g : V n → V n} (hf : Compatible f p) (hg : Compatible g p) :
    Compatible (fun v => add (f v) (g v)) p := by
  intro t
  funext w
  change add (liftCols f (right t) w) (liftCols g (right t) w) =
    project (add (liftCols f t w) (liftCols g t w))
  rw [hf t,hg t,linear_project.plus]
  rfl

theorem Compatible.times {f : V n → V n} (hf : Compatible f p) (r : Rat) :
    Compatible (fun v => scale r (f v)) p := by
  intro t
  funext w
  change scale r (liftCols f (right t) w) = project (scale r (liftCols f t w))
  rw [hf t,linear_project.times]
  rfl

theorem compatible_rep (a : Bool) (j : Nat) : Compatible (rep (n:=n) a j) p := by
  induction j with
  | zero => intro; rfl
  | succ j ih =>
    have h : Compatible (d (n:=n) a) p := by
      intro t
      funext w
      exact commute a t w
    exact h.after ih

theorem compatible_poly (m : Nat) : Compatible (poly (n:=n) m) p := by
  induction m with
  | zero => intro; rfl
  | succ j ih =>
    have h : Compatible (term (n:=n) (j+1)) p :=
      (compatible_rep true (j+1)).after (compatible_rep false (j+1))
    exact ih.plus (h.times (coeff (j+1)))

theorem order_independent (t : Table n p) : left (right t) = right (left t) := by
  have h : Compatible (balance (n:=n)) p := by
    intro u
    funext w
    change (fun z => if weight w = 0 then project (u w) z else 0) =
      project (fun z => if weight w = 0 then u w z else 0)
    by_cases hw : weight w=0
    · simp only [ite_eq_left hw]
    · simp only [ite_eq_right hw]
      exact linear_project.zero_map.symm
  exact ((compatible_poly (n/2)).after h) t

def residual (t : Table n p) : Table n p := fun w z => t w z - both t w z

theorem residual_killed (t : Table n p) :
    both (residual t) = fun _ _ => 0 := by
  have eq : residual t = fun w z => t w z + (-1:Rat) * both t w z := by
    funext w z
    unfold residual
    grind
  rw [eq,joint_add t (fun w z => (-1:Rat)*both t w z),joint_scale,both_twice]
  funext w z
  grind

theorem unique_split (t h r : Table n p) (a : Fixed h)
    (b : both r = fun _ _ => 0) (c : t = fun w z => h w z + r w z) :
    h = both t ∧ r = residual t := by
  have gx : both t=h := by
    rw [c,joint_add,both_fixes _ a,b]
    funext w z
    grind
  refine ⟨gx.symm,?_⟩
  funext w z
  unfold residual
  rw [gx,c]
  grind

end AllLengths

#print axioms AllLengths.d_zero
#print axioms AllLengths.d_add
#print axioms AllLengths.d_scale
#print axioms AllLengths.commutator
#print axioms AllLengths.bound
#print axioms AllLengths.shift
#print axioms AllLengths.rep_zero
#print axioms AllLengths.rep_layer
#print axioms AllLengths.beyond
#print axioms AllLengths.comm_layer
#print axioms AllLengths.cross
#print axioms AllLengths.lower_vanishes
#print axioms AllLengths.layer_add
#print axioms AllLengths.layer_scale
#print axioms AllLengths.coeff_step
#print axioms AllLengths.term_step
#print axioms AllLengths.polynomial_raises
#print axioms AllLengths.polynomial_layer
#print axioms AllLengths.rep_succ
#print axioms AllLengths.polynomial_fixes
#print axioms AllLengths.polynomial_invariant
#print axioms AllLengths.parity
#print axioms AllLengths.B_zero
#print axioms AllLengths.B_kill
#print axioms AllLengths.balance_is_polynomial
#print axioms AllLengths.balance_odd
#print axioms AllLengths.balance_layer
#print axioms AllLengths.balance_fixes
#print axioms AllLengths.even_formula
#print axioms AllLengths.project_invariant
#print axioms AllLengths.project_fixes
#print axioms AllLengths.project_iff
#print axioms AllLengths.project_twice
#print axioms AllLengths.odd_vanishes
#print axioms AllLengths.Linear.zero_map
#print axioms AllLengths.Linear.after
#print axioms AllLengths.Linear.sum
#print axioms AllLengths.Linear.scaled
#print axioms AllLengths.linear_rep
#print axioms AllLengths.linear_poly
#print axioms AllLengths.linear_project
#print axioms AllLengths.commute
#print axioms AllLengths.preserve_kernel
#print axioms AllLengths.preserve_columns
#print axioms AllLengths.both_fixed
#print axioms AllLengths.both_fixes
#print axioms AllLengths.both_iff
#print axioms AllLengths.both_twice
#print axioms AllLengths.two_equations
#print axioms AllLengths.two_equations_per_axis
#print axioms AllLengths.joint_add
#print axioms AllLengths.joint_scale
#print axioms AllLengths.at_two
#print axioms AllLengths.same_half_different_projection
#print axioms AllLengths.at_four
#print axioms AllLengths.two_axes_at_four
#print axioms AllLengths.factors
#print axioms AllLengths.Compatible.after
#print axioms AllLengths.Compatible.plus
#print axioms AllLengths.Compatible.times
#print axioms AllLengths.compatible_rep
#print axioms AllLengths.compatible_poly
#print axioms AllLengths.order_independent
#print axioms AllLengths.residual_killed
#print axioms AllLengths.unique_split
