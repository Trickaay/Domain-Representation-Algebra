import Std
import Geometry9
/- Standalone coefficient recovery for the degree-seven residual.
   This module uses only fields. The existence of the named complex
   sampling sites and the Fourier interpretation are in the paper. -/
namespace AngularSample
open Lean.Grind Std
set_option maxHeartbeats 6000000
set_option maxRecDepth 8000
variable {R : Type} [Field R]

def tail {R : Type} (c : Nat → R) (j : Nat) := c (j+1)

/-- The n coefficients start at the constant term. -/
def ev {R : Type} [CommRing R] (c : Nat → R) (x : R) : Nat → R
 | 0 => 0
 | n+1 => c 0 + x*ev (tail c) x n

theorem expand (c : Nat → R) (x : R) (n : Nat) :
    ev c x (n+1)=c 0 + x*ev (tail c) x n := by rfl

def divAt (c : Nat → R) (a : R) (n i : Nat) :=
  ev (fun j => c (j+(i+1))) a (n-(i+1))

theorem nextDiv (c : Nat → R) (a : R) (n : Nat) :
    tail (divAt c a (n+1))=divAt (tail c) a n := by
  funext i
  simp only [tail,divAt,Nat.succ_sub_succ_eq_sub]
  have eq : (fun j => c (j+(i+1+1)))=(fun j => c (j+(i+1)+1)) := by
    funext j
    congr 1
  rw [eq]

theorem quotient (c : Nat → R) (a x : R) (n : Nat) :
    ev c x (n+1)-ev c a (n+1) = (x-a)*ev (divAt c a (n+1)) x n := by
  induction n generalizing c with
  | zero => simp only [ev]; grind
  | succ n ih =>
    have h := ih (tail c)
    rw [expand c x (n+1),expand c a (n+1),expand (divAt c a (n+2)) x n,nextDiv]
    have k : divAt c a (n+2) 0 = ev (tail c) a (n+1) := by rfl
    rw [k]
    grind

theorem headDiv (c : Nat → R) (a : R) (n : Nat) :
    divAt c a (n+2) n=c (n+1) := by
  have hn : n+2-(n+1) = 1 := by omega
  simp only [divAt,hn,ev,Nat.zero_add]
  grind

theorem leading (c : Nat → R) (l : List R) (n : Nat)
    (len : l.length=n+1) (unique : l.Nodup) (zero : ∀ x ∈ l, ev c x (n+1)=0) :
    c n = 0 := by
  induction n generalizing l c with
  | zero =>
    cases l with
    | nil => simp at len
    | cons a l =>
      have h := zero a (by simp)
      simp only [ev] at h
      grind
  | succ n ih =>
    cases l with
    | nil => simp at len
    | cons a l =>
      rw [List.length_cons] at len
      rw [List.nodup_cons] at unique
      rw [← headDiv c a n]
      apply ih (divAt c a (n+2)) l (by omega) unique.2
      intro x hx
      have step := (quotient c a x (n+1)).symm
      rw [zero x (by simp [hx]), zero a (by simp)] at step
      have p : (x-a)*ev (divAt c a (n+2)) x (n+1) = 0 := by grind
      rcases Field.of_mul_eq_zero p with h|h
      · have e : x=a := by grind
        exact False.elim (unique.1 (e ▸ hx))
      · exact h

theorem truncate (c : Nat → R) (x : R) (n : Nat) (h : c n=0) :
    ev c x (n+1)=ev c x n := by
  induction n generalizing c with
  | zero => simp only [ev]; grind
  | succ n ih =>
    have e := ih (tail c) h
    rw [expand c x (n+1), expand c x n, e]

theorem uniqueness (c : Nat → R) (l : List R) (n : Nat)
    (len : l.length=n) (unique : l.Nodup) (zero : ∀ x ∈ l, ev c x n=0) :
    ∀ j, j<n → c j = 0 := by
  induction n generalizing l with
  | zero => intro j hj; omega
  | succ n ih =>
    have top := leading c l n len unique zero
    intro j hj
    by_cases h : j=n
    · exact h ▸ top
    cases l with
    | nil => simp at len
    | cons a l =>
      simp only [List.length_cons] at len
      apply ih l (by omega) (List.nodup_cons.mp unique).2 _ j (by omega)
      intro x hx
      rw [← truncate c x n top]
      exact zero x (by simp [hx])

def timesLinear (c : Nat → R) (a : R) : Nat → R
 | 0 => -a*c 0
 | j+1 => c j - a*c (j+1)

theorem tailTimes (c : Nat → R) (a x : R) (n : Nat) :
    ev (tail (timesLinear c a)) x n =
    ev c x n - a*ev (tail c) x n := by
  induction n generalizing c with
  | zero => simp only [ev]; grind
  | succ n ih =>
    rw [expand _ x n, expand c x n, expand (tail c) x n]
    have e : tail (tail (timesLinear c a)) = tail (timesLinear (tail c) a) := by rfl
    rw [e, ih]
    simp only [tail,timesLinear]
    grind

theorem times (c : Nat → R) (a x : R) (n : Nat) (h : c n=0) :
    ev (timesLinear c a) x (n+1)=(x-a)*ev c x n := by
  rw [ev,tailTimes,timesLinear]
  have t := truncate c x n h
  rw [ev] at t
  grind

theorem zeros (l : List R) :
    ∃ c : Nat → R, c l.length=1 ∧ (∀ i, l.length<i → c i=0) ∧
    (∀ x ∈ l, ev c x (l.length+1)=0) ∧ ((∀ x ∈ l, x≠0) → c 0≠0) := by
  induction l with
  | nil =>
    refine ⟨fun j => if j=0 then 1 else 0, rfl, ?_, ?_, ?_⟩
    · intro i hi; simp at hi; simp [Nat.ne_of_gt hi]
    · simp
    · simp; grind
  | cons a l ih =>
    obtain ⟨c,top,rest,zero,low⟩ := ih
    refine ⟨timesLinear c a, ?_, ?_, ?_, ?_⟩
    · rw [List.length_cons,timesLinear,top,rest (l.length+1) (by omega)]
      grind
    · intro i hi
      simp only [List.length_cons] at hi
      cases i with
      | zero => omega
      | succ j =>
        rw [timesLinear,rest j (by omega),rest (j+1) (by omega)]
        grind
    · intro x hx
      rw [List.length_cons,times c a x (l.length+1) (rest _ (by omega))]
      rcases List.mem_cons.mp hx with h|h
      · rw [h]; grind
      · rw [zero x h]; grind
    · intro nz h
      rw [timesLinear] at h
      rcases Field.of_mul_eq_zero h with e|e
      · exact nz a (by simp) (by grind)
      · exact low (fun x hx => nz x (by simp [hx])) e

theorem atMostSix (l : List R) (size : l.length≤6) :
    ∃ c : Nat → R, c 6=1 ∧ c 7=0 ∧ ∀ x ∈ l, ev c x 8=0 := by
  let padded := l ++ List.replicate (6-l.length) (0 : R)
  have len : padded.length=6 := by simp only [padded,List.length_append,List.length_replicate]; omega
  obtain ⟨c,top,rest,zero,_⟩ := zeros padded
  rw [len] at top rest zero
  refine ⟨c,top,rest 7 (by decide),?_⟩
  intro x hx
  rw [truncate c x 7 (rest 7 (by decide))]
  exact zero x (List.mem_append.mpr (.inl hx))

def foldAt {R : Type} [CommRing R] (c : Nat → R) (n j : Nat) := c j - if n+j<8 then c (n+j) else 0

theorem rootReduction (c : Nat → R) (z : R) (n : Nat)
    (lo : 5≤n) (hi : n≤8) (hz : z^n = -1) :
    ev (foldAt c n) z n = ev c z 8 := by
  have cases : n=5 ∨ n=6 ∨ n=7 ∨ n=8 := by omega
  rcases cases with rfl|rfl|rfl|rfl <;>
    simp [ev,tail,foldAt] <;> grind

theorem sufficient (c : Nat → R) (l : List R) (m : Nat) (lo : 1≤m) (hi : m≤8)
    (len : l.length=Geometry9.cost m) (unique : l.Nodup)
    (roots : ∀ x ∈ l, x^l.length = -1) (zero : ∀ x ∈ l, ev c x 8=0) : c (m-1)=0 := by
  have h := len
  unfold Geometry9.cost at h
  have eq := uniqueness (foldAt c l.length) l l.length rfl unique
    (fun x hx => (rootReduction c x l.length (by omega) (by omega) (roots x hx)).trans
      (zero x hx)) (m-1) (by omega)
  have hh : ¬ l.length+(m-1)<8 := by omega
  simp only [foldAt,hh,↓reduceIte] at eq
  grind

theorem extend (c : Nat → R) (x : R) (n j : Nat)
    (h : n≤j) (rest : ∀ i, n≤i → c i=0) : ev c x j=ev c x n := by
  induction j with
  | zero => have hn : n=0 := by omega
            rw [hn]
  | succ j ih =>
    by_cases ht : n=j+1
    · rw [ht]
    rw [truncate c x j (rest j (by omega)), ih (by omega)]

theorem silent (c : Nat → R) (x : R) (n : Nat) (h : ∀ i, i<n → c i=0) :
    ev c x n=0 := by
  induction n with
  | zero => rfl
  | succ k ih =>
    rw [truncate c x k (h k (by omega)), ih (fun i j => h i (by omega))]

def push (c : Nat → R) (d j : Nat) := if j<d then 0 else c (j-d)

theorem shift (c : Nat → R) (x : R) (n d : Nat) :
    ev (push c d) x (n+d)=x^d*ev c x n := by
  induction d with
  | zero =>
    have h : push c 0=c := by funext j; simp [push]
    rw [h,Semiring.pow_zero]
    grind
  | succ d ih =>
    have ht : tail (push c (d+1)) = push c d := by
      funext j
      simp [tail,push]
    have first : push c (d+1) 0=0 := by simp [push]
    rw [← Nat.add_assoc, expand _ x (n+d),ht,first,ih,Semiring.pow_succ]
    grind

theorem necessary (l : List R) (m : Nat) (lo : 1≤m) (hi : m≤8)
    (nz : ∀ x ∈ l, x≠0) (few : l.length<Geometry9.cost m) :
    ∃ c : Nat → R, c (m-1)≠0 ∧ ∀ x ∈ l, ev c x 8=0 := by
  rcases Geometry9.lower m l.length lo hi few with ⟨s,hs,h7⟩|small
  · let p := l ++ List.replicate s (0 : R)
    have len : p.length=m-1 := by simp only [p,List.length_append,List.length_replicate]; omega
    obtain ⟨c,top,rest,zero,_⟩ := zeros p
    rw [len] at top rest zero
    refine ⟨c,by rw [top]; exact Ne.symm Field.zero_ne_one,?_⟩
    intro x hx
    rw [extend c x (m-1+1) 8 (by omega) (fun i ih => rest i (by omega))]
    exact zero x (List.mem_append.mpr (.inl hx))
  · obtain ⟨c,_,rest,zero,low⟩ := zeros l
    refine ⟨push c (m-1),?_,?_⟩
    · simpa [push] using low nz
    intro x hx
    have rest' : ∀ i, l.length+1+(m-1)≤i → push c (m-1) i=0 := by
      intro i ih
      have h : ¬i<m-1 := by omega
      simp only [push,h,↓reduceIte]
      apply rest; omega
    rw [extend _ x (l.length+1+(m-1)) 8 (by omega) rest',shift,zero x hx]
    grind

-- Multiply the Laurent polynomial by z^8. The resulting 17 coefficients
-- are ordered from the angular mode -8 through the angular mode +8.
def native {R : Type} [CommRing R] (a : Nat → R) (j : Nat) := a j + if j<8 then a (j+9) else 0
def upper {R : Type} [CommRing R] (a : Nat → R) (j : Nat) := a (j+9)
def blind {R : Type} [CommRing R] (c : Nat → R) (j : Nat) := if j<8 then -c j else if j=8 then 0 else c (j-9)

theorem decompose (a : Nat → R) (z : R) :
    ev a z 17 = ev (native a) z 9 + (z^9-1)*ev (upper a) z 8 := by
  simp [ev,tail,native,upper]
  grind

theorem hidden (c : Nat → R) (z : R) :
    ev (blind c) z 17 = (z^9-1)*ev c z 8 := by
  simp [ev,tail,blind]
  grind

theorem invisible (l : List R) (m : Nat) (lo : 1≤m) (hi : m≤8)
    (nz : ∀ x ∈ l, x≠0) (few : l.length<Geometry9.cost m) :
    ∃ a : Nat → R, a (8+m)≠0 ∧ ∀ x, (x^9=1 ∨ x ∈ l) → ev a x 17=0 := by
  obtain ⟨c,target,h⟩ := necessary l m lo hi nz few
  refine ⟨blind c,?_,?_⟩
  · have ne : ¬8+m=8 := by omega
    have lt : ¬8+m<8 := by omega
    have sub : 8+m-9=m-1 := by omega
    simp only [blind,lt,ne,↓reduceIte,sub]
    exact target
  intro x hx
  rw [hidden]
  rcases hx with h0|h1
  · rw [h0]; grind
  · rw [h x h1]; grind

theorem visible (a : Nat → R) (base more : List R) (m : Nat)
    (lo : 1≤m) (hi : m≤8)
    (nine : base.length=9) (tags : base.Nodup) (unity : ∀ z ∈ base, z^9=1)
    (len : more.length=Geometry9.cost m) (unique : more.Nodup)
    (outside : ∀ z ∈ more, z^9≠1) (roots : ∀ z ∈ more, z^more.length= -1)
    (data : ∀ z ∈ base, ev a z 17=0) (probe : ∀ z ∈ more, ev a z 17=0) :
    a (8+m)=0 := by
  have basezero : ∀ z ∈ base, ev (native a) z 9=0 := by
    intro z hz
    have eq := data z hz
    rw [decompose,unity z hz] at eq
    grind
  have folded := uniqueness _ _ _ nine tags basezero
  have residual : ∀ z ∈ more, ev (upper a) z 8=0 := by
    intro z hz
    have eq := probe z hz
    rw [decompose,silent _ z 9 folded] at eq
    have p : (z^9-1)*ev (upper a) z 8=0 := by grind
    rcases Field.of_mul_eq_zero p with h|h
    · exact False.elim (outside z hz (by grind))
    exact h
  have h := sufficient _ _ _ lo hi len unique roots residual
  rw [upper,show m-1+9=8+m by omega] at h
  exact h

theorem difference (a b : Nat → R) (z : R) (n : Nat) :
    ev (fun i => a i-b i) z n=ev a z n-ev b z n := by
  induction n generalizing a b with
  | zero => simp only [ev]; grind
  | succ n ih =>
    rw [expand _ z n,expand a z n,expand b z n]
    have e : tail (fun i => a i-b i)=(fun i => tail a i - tail b i) := rfl
    rw [e,ih]
    grind

theorem recover (a b : Nat → R) (base more : List R) (m : Nat)
    (lo : 1≤m) (hi : m≤8)
    (nine : base.length=9) (tags : base.Nodup) (unity : ∀ z ∈ base, z^9=1)
    (len : more.length=Geometry9.cost m) (unique : more.Nodup)
    (outside : ∀ z ∈ more, z^9≠1) (roots : ∀ z ∈ more, z^more.length= -1)
    (data : ∀ z ∈ base ++ more, ev a z 17=ev b z 17) : a (8+m)=b (8+m) := by
  have h : ∀ z ∈ base ++ more, ev (fun i => a i-b i) z 17=0 := by
    intro z hz
    rw [difference, data z hz]
    grind
  have e := visible _ _ _ _ lo hi nine tags unity len unique outside roots
    (fun z hz => h z (List.mem_append.mpr (.inl hz)))
    (fun z hz => h z (List.mem_append.mpr (.inr hz)))
  grind

-- The middle coefficient (mode zero) is already determined by the base.
theorem dc (a : Nat → R) (base : List R) (nine : base.length=9)
    (tags : base.Nodup) (unity : ∀ z ∈ base, z^9=1)
    (data : ∀ z ∈ base, ev a z 17=0) : a 8=0 := by
  have h : ∀ z ∈ base, ev (native a) z 9=0 := by
    intro z hz
    have e := data z hz
    rw [decompose,unity z hz] at e
    grind
  have e := uniqueness _ _ _ nine tags h 8 (by decide)
  simp [native] at e
  grind

theorem allOrders (a b : Nat → R) (l : List R) (len : l.length=17)
    (tags : l.Nodup) (data : ∀ z ∈ l, ev a z 17=ev b z 17) :
    ∀ j, j<17 → a j=b j := by
  have h : ∀ z ∈ l, ev (fun i => a i-b i) z 17=0 := by
    intro z hz
    rw [difference,data z hz]
    grind
  intro j hj
  have e := uniqueness _ _ _ len tags h j hj
  grind

theorem oneShort (l : List R) (size : l.length<17) :
    ∃ c : Nat → R, c 16=1 ∧ ∀ x ∈ l, ev c x 17=0 := by
  let p := l ++ List.replicate (16-l.length) (0 : R)
  have len : p.length=16 := by simp only [p,List.length_append,List.length_replicate]; omega
  obtain ⟨c,h,_,zero,_⟩ := zeros p
  rw [len] at h zero
  exact ⟨c,h,fun x hx => zero x (List.mem_append.mpr (.inl hx))⟩

end AngularSample

#print axioms AngularSample.expand
#print axioms AngularSample.nextDiv
#print axioms AngularSample.quotient
#print axioms AngularSample.headDiv
#print axioms AngularSample.leading
#print axioms AngularSample.truncate
#print axioms AngularSample.uniqueness
#print axioms AngularSample.tailTimes
#print axioms AngularSample.times
#print axioms AngularSample.zeros
#print axioms AngularSample.atMostSix
#print axioms AngularSample.rootReduction
#print axioms AngularSample.sufficient
#print axioms AngularSample.extend
#print axioms AngularSample.silent
#print axioms AngularSample.shift
#print axioms AngularSample.necessary
#print axioms AngularSample.decompose
#print axioms AngularSample.hidden
#print axioms AngularSample.invisible
#print axioms AngularSample.visible
#print axioms AngularSample.difference
#print axioms AngularSample.recover
#print axioms AngularSample.dc
#print axioms AngularSample.allOrders
#print axioms AngularSample.oneShort
