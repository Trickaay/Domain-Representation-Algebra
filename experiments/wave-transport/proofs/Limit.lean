import Std

namespace Limit
open Lean.Grind
set_option maxHeartbeats 1500000
set_option maxRecDepth 7000

/-- Finite coordinate tables are extended by zero outside the window.
    The law includes all exact linear scalar readouts over the field. -/
abbrev Table (R : Type) := Nat → R

structure Row (R : Type) [Field R] where
  read : Table R → R
  law : ∀ x y t, read (fun i => x i - t * y i) = read x - t * read y

variable {R : Type} [Field R]

def Silent (l : List (Row R)) (x : Table R) := ∀ r ∈ l, r.read x = 0
def Supported (allowed : List Nat) (x : Table R) := ∀ j, j ∉ allowed → x j = 0

/-- Gaussian elimination without any matrix library. The free directions are
    biorthogonal at the remaining slots. One scalar can remove at most one. -/
theorem fewerRows (later : List (Row R)) (allowed free : List Nat)
    (earlier : List (Row R)) (b : Nat → Table R)
    (distinct : free.Nodup) (size : later.length < free.length)
    (support : ∀ i ∈ free, Supported allowed (b i))
    (silent : ∀ i ∈ free, Silent earlier (b i))
    (unit : ∀ i ∈ free, ∀ j ∈ free, b i j = if i = j then 1 else 0) :
    ∃ v, Supported allowed v ∧ (∃ j, v j ≠ 0) ∧ Silent earlier v ∧ Silent later v := by
  induction later generalizing free earlier b with
  | nil =>
    cases free with
    | nil => simp at size
    | cons i is =>
      have hi : i ∈ i :: is := by simp
      refine ⟨b i, support i hi, ⟨i, ?_⟩, silent i hi, ?_⟩
      · rw [unit i hi i hi, ite_eq_left rfl]
        exact Ne.symm Field.zero_ne_one
      · simp [Silent]
  | cons a tail ih =>
    simp only [List.length_cons] at size
    suffices h : ∃ v, Supported allowed v ∧ (∃ j, v j ≠ 0) ∧
        Silent (a :: earlier) v ∧ Silent tail v by
      obtain ⟨v, hv, nv, va, vt⟩ := h
      refine ⟨v, hv, nv, fun r hr => va r (by simp [hr]), ?_⟩
      intro r hr
      rcases List.mem_cons.mp hr with ra | rest
      · subst r
        exact va a (by simp)
      · exact vt r rest
    by_cases hit : ∃ p ∈ free, a.read (b p) ≠ 0
    · obtain ⟨p, hp, nonzero⟩ := hit
      let c := fun i => a.read (b i) / a.read (b p)
      let d : Nat → Table R := fun i j => b i j - c i * b p j
      apply ih (free.erase p) (a :: earlier) d (distinct.erase p)
      · rw [List.length_erase_of_mem hp]
        omega
      · intro i hi j hj
        dsimp only [d]
        rw [support i (List.mem_of_mem_erase hi) j hj, support p hp j hj]
        grind
      · intro i hi r hr
        change r.read (fun j => b i j - c i * b p j) = 0
        rw [r.law]
        rcases List.mem_cons.mp hr with eq | rest
        · subst r
          dsimp only [c]
          rw [Field.div_mul_cancel nonzero]
          grind
        · rw [silent i (List.mem_of_mem_erase hi) r rest, silent p hp r rest]
          grind
      · intro i hi j hj
        obtain ⟨ne, old⟩ := distinct.mem_erase_iff.mp hj
        dsimp only [d]
        rw [unit i (List.mem_of_mem_erase hi) j old, unit p hp j old, ite_eq_right (Ne.symm ne)]
        grind
    · apply ih free (a :: earlier) b distinct (by omega) support _ unit
      intro i hi r hr
      rcases List.mem_cons.mp hr with eq | rest
      · subst r
        apply Classical.byContradiction
        intro bad
        exact hit ⟨i,hi,bad⟩
      · exact silent i hi r rest

theorem nullDirection (l : List (Row R)) (s : List Nat) (distinct : s.Nodup)
    (size : l.length < s.length) :
    ∃ v, Supported s v ∧ (∃ j, v j ≠ 0) ∧ Silent l v := by
  let b : Nat → Table R := fun i j => if i = j then 1 else 0
  have support : ∀ i ∈ s, Supported s (b i) := by
    intro i hi j hj
    exact ite_eq_right (by intro eq; subst j; contradiction)
  obtain ⟨v,h,n,_,a⟩ := fewerRows l s s [] b distinct size support
    (by simp [Silent]) (by intros; rfl)
  exact ⟨v,h,n,a⟩

/-- A deterministic policy can depend on all previously received scalars. -/
abbrev Ask (R : Type) [Field R] := List R → Row R
def listen (ask : Ask R) (x : Table R) : Nat → List R
  | 0 => []
  | k+1 => let h := listen ask x k; (ask h).read x :: h
def route (ask : Ask R) (x : Table R) : Nat → List (Row R)
  | 0 => []
  | k+1 => ask (listen ask x k) :: route ask x k

theorem routeLength (ask : Ask R) (x : Table R) (n : Nat) : (route ask x n).length = n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [route,List.length_cons,ih]

theorem sameHistory (ask : Ask R) (x v : Table R) (n : Nat)
    (h : Silent (route ask x n) v) :
    listen ask (fun i => x i - 1 * v i) n = listen ask x n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    have a := h (ask (listen ask x k)) (by simp [route])
    have tail : Silent (route ask x k) v := fun r hr => h r (by simp [route,hr])
    rw [listen,listen,ih tail]
    rw [Row.law,a]
    congr 1
    grind

theorem adaptiveLowerBound (ask : Ask R) (x : Table R) (s : List Nat) (n : Nat)
    (distinct : s.Nodup) (size : n < s.length) :
    ∃ y, (∃ i ∈ s, y i ≠ x i) ∧ (∀ i, i ∉ s → y i = x i) ∧
         listen ask y n = listen ask x n := by
  obtain ⟨v,h,⟨j,nz⟩,a⟩ := nullDirection (route ask x n) s distinct (by rwa [routeLength])
  refine ⟨fun i => x i - 1 * v i, ⟨j,?_,?_⟩, ?_, sameHistory ask x v n a⟩
  · apply Classical.byContradiction
    intro out
    exact nz (h j out)
  · grind
  · intro i hi
    change x i - 1 * v i = x i
    rw [h i hi]
    grind

def extras := (List.range 256).filter fun i =>
  i%4 == 3 || (i/4)%4 == 3 || (i/16)%4 == 3 || (i/64)%4 == 3

theorem count : extras.length = 175 := by decide +kernel

/-- Holding the power information fixed, strictly fewer than 175 further
    scalars leave two unrestricted tables with the same adaptive transcript. -/
theorem needed175 (ask : Ask R) (x : Table R) (n : Nat) (short : n < 175) :
    ∃ y, (∃ i ∈ extras, y i ≠ x i) ∧ (∀ i, i ∉ extras → y i = x i) ∧
        listen ask y n = listen ask x n := by
  exact adaptiveLowerBound ask x extras n (List.Nodup.sublist List.filter_sublist List.nodup_range)
    (by rwa [count])

end Limit

#print axioms Limit.fewerRows
#print axioms Limit.nullDirection
#print axioms Limit.routeLength
#print axioms Limit.sameHistory
#print axioms Limit.adaptiveLowerBound
#print axioms Limit.count
#print axioms Limit.needed175
