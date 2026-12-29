import Std
namespace Schedule
open Lean.Grind
set_option maxHeartbeats 1500000

variable {R : Type} [Field R]
abbrev Table (R : Type) := Nat → R
abbrev Ledger (R : Type) := Nat → Option R
abbrev Tail (R : Type) := List (Nat × R)

structure Row (R : Type) where
  pivot : Nat
  gain : R
  tail : Tail R

def sum (l : Tail R) (x : Table R) : R :=
  match l with
  | [] => 0
  | (j,t) :: rest => t*x j + sum rest x
def filled (b : Ledger R) : Table R := fun i => (b i).getD 0
def Sound (b : Ledger R) (x : Table R) := ∀ i v, b i = some v → v = x i
def Ready (b : Ledger R) (r : Row R) : Prop :=
  b r.pivot = none ∧ r.gain ≠ 0 ∧ ∀ c ∈ r.tail, b c.1 ≠ none
def response (r : Row R) (x : Table R) := r.gain * (x r.pivot + sum r.tail x)
def update (b : Ledger R) (r : Row R) (y : R) : Ledger R := fun i =>
  if i = r.pivot then some (y / r.gain - sum r.tail (filled b)) else b i

theorem sumEq (l : Tail R) (x y : Table R) (h : ∀ c ∈ l, x c.1 = y c.1) :
    sum l x = sum l y := by
  induction l with
  | nil => rfl
  | cons p rest ih =>
    rcases p with ⟨j,k⟩
    have e : x j = y j := h (j,k) (by simp)
    rw [sum,sum,e,ih (fun c hc => h c (by simp [hc]))]

theorem readKnown (b : Ledger R) (x : Table R) (s : Sound b x)
    (i : Nat) (p : b i ≠ none) : filled b i = x i := by
  unfold filled
  cases h : b i with
  | some v => exact s i v h
  | none => contradiction

theorem step (b : Ledger R) (r : Row R) (x : Table R) (s : Sound b x) (h : Ready b r) :
    Sound (update b r (response r x)) x ∧
    update b r (response r x) r.pivot = some (x r.pivot) ∧
    ∀ j, j ≠ r.pivot → update b r (response r x) j = b j := by
  obtain ⟨_,nz,ready⟩ := h
  have t : sum r.tail (filled b) = sum r.tail x :=
    sumEq _ _ _ fun a h => readKnown b x s _ (ready a h)
  have e : response r x / r.gain - sum r.tail (filled b) = x r.pivot := by
    rw [t,response]
    have c : r.gain*(x r.pivot + sum r.tail x) = (x r.pivot + sum r.tail x)*r.gain := by grind
    rw [c,← Field.div_mul,Field.div_mul_cancel nz]
    grind
  have self : update b r (response r x) r.pivot = some (x r.pivot) := by
    simp only [update,ite_true,e]
  have other : ∀ j, j ≠ r.pivot → update b r (response r x) j = b j := by
    intro j hj
    simp only [update,ite_eq_right hj]
  refine ⟨?_,self,other⟩
  intro i v hv
  by_cases h : i=r.pivot
  · subst i
    rw [self] at hv
    exact (Option.some.inj hv).symm
  · rw [other i h] at hv
    exact s i v hv

/-- A transcript may contain arbitrary losses. The planner is free to change
    ports and prices at each step. Every accepted row must pass Ready. -/
inductive Run (x : Table R) : Ledger R → Ledger R → Prop
  | start (b) : Run x b b
  | refuse {initial current} (prev : Run x initial current) : Run x initial current
  | accept {initial current} (prev : Run x initial current)
      (r : Row R) (good : Ready current r) :
      Run x initial (update current r (response r x))

theorem invariant (x : Table R) (a b : Ledger R) (h : Run x a b) (k : Sound a x) :
    Sound b x := by
  induction h with
  | start => exact k
  | refuse _ ih => exact ih
  | accept _ r good ih => exact (step _ r x ih good).1

theorem complete (x y : Table R) (a b : Ledger R) (p : Run x a b) (q : Run y a b)
    (sx : Sound a x) (sy : Sound a y) (i : Nat) (recorded : b i ≠ none) : x i = y i := by
  exact (readKnown b x (invariant x a b p sx) i recorded).symm.trans
    (readKnown b y (invariant y a b q sy) i recorded)

theorem zeroIsData (r : Row R) (b : Ledger R) (h : b r.pivot = some 0) : ¬ Ready b r := by
  simp [Ready,h]

/-- Two possible inputs differ at this pivot only. -/
theorem independent (r : Row R) (b : Ledger R) (p : Ready b r) (x y : Table R)
    (agree : ∀ i, b i ≠ none → x i = y i) (diff : x r.pivot ≠ y r.pivot) :
    response r x ≠ response r y := by
  have e := sumEq r.tail x y fun c hc => agree _ (p.2.2 c hc)
  unfold response
  rw [e]
  intro h
  have a := congrArg (fun z => z / r.gain) h
  have hg := p.2.1
  have c (u : R) : r.gain*u / r.gain = u := by
    rw [show r.gain*u = u*r.gain by grind, ← Field.div_mul, Field.div_mul_cancel hg]
  rw [c,c] at a
  grind

/-- If all surviving rows omit a coordinate, it can be changed without
    affecting any answer in that library. -/
theorem saturated (rows : List (Row R)) (j : Nat)
    (absent : ∀ r ∈ rows, r.pivot ≠ j ∧ ∀ c ∈ r.tail, c.1 ≠ j)
    (x y : Table R) (same : ∀ i, i ≠ j → x i = y i) :
    ∀ r ∈ rows, response r x = response r y := by
  intro r h
  obtain ⟨a,t⟩ := absent r h
  rw [response,response,same _ a,sumEq _ x y (fun c hc => same _ (t c hc))]

/-- The first pending query in the priority order must be admissible if
    every unknown dependency is attainable at strictly smaller priority. -/
theorem firstReady (price : Nat → Nat) (pool : List (Row R)) (b : Ledger R) (r : Row R)
    (fresh : b r.pivot = none) (gain : r.gain ≠ 0)
    (least : ∀ q ∈ pool, b q.pivot = none → price r.pivot ≤ price q.pivot)
    (lower : ∀ c ∈ r.tail, price c.1 < price r.pivot)
    (cover : ∀ c ∈ r.tail, b c.1 = none → ∃ q ∈ pool, q.pivot = c.1) :
    Ready b r := by
  refine ⟨fresh,gain,?_⟩
  intro c hc h
  obtain ⟨q,mem,eq⟩ := cover c hc h
  have m := least q mem (by rwa [eq])
  rw [eq] at m
  have t := lower c hc
  omega

end Schedule

#print axioms Schedule.sumEq
#print axioms Schedule.readKnown
#print axioms Schedule.step
#print axioms Schedule.invariant
#print axioms Schedule.complete
#print axioms Schedule.zeroIsData
#print axioms Schedule.independent
#print axioms Schedule.saturated
#print axioms Schedule.firstReady
