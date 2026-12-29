import Std
import Counting

/- All physical triples are scaled by 5. The sign average removes exactly
   words with an odd occurrence of one spatial letter. The common target
   is the average of three pairings with s = 121/361. -/
namespace Seven
open Counting
set_option maxHeartbeats 20000000
set_option maxRecDepth 40000

structure Ray where
  x : Int
  y : Int
  z : Int
structure Shot where
  mass : Int
  a : Ray
  b : Ray
  c : Ray
  d : Ray

def pureRay (r : Ray) : Bool := r.x*r.x+r.y*r.y+r.z*r.z == 25
def pureShot (s : Shot) : Bool := s.mass > 0 && pureRay s.a && pureRay s.b &&
    pureRay s.c && pureRay s.d
def mass (l : List Shot) := (l.map Shot.mass).sum

-- Begin shared launch data
def case0 : List Shot := [
  ⟨29040,⟨0,-5,0⟩,⟨0,5,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨29282,⟨-5,0,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨58564,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨6295,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,5⟩⟩,
  ⟨6898,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨242,⟨0,-5,0⟩,⟨0,-5,0⟩,⟨-5,0,0⟩,⟨-5,0,0⟩⟩]
def case1 : List Shot := [
  ⟨789456,⟨0,-5,0⟩,⟨0,5,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨1540227,⟨-5,0,0⟩,⟨5,0,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨546600,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨198120,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,-5⟩,⟨0,0,5⟩⟩,
  ⟨1405536,⟨-5,0,0⟩,⟨0,-5,0⟩,⟨0,5,0⟩,⟨5,0,0⟩⟩,
  ⟨2672256,⟨-5,0,0⟩,⟨0,0,-5⟩,⟨5,0,0⟩,⟨0,0,-5⟩⟩,
  ⟨173520,⟨0,0,-5⟩,⟨-5,0,0⟩,⟨4,0,-3⟩,⟨0,0,-5⟩⟩,
  ⟨272580,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,5⟩⟩,
  ⟨286320,⟨-5,0,0⟩,⟨5,0,0⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨583452,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨188125,⟨-3,-4,0⟩,⟨3,-4,0⟩,⟨3,4,0⟩,⟨-3,4,0⟩⟩,
  ⟨466640,⟨-5,0,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨260280,⟨0,0,-5⟩,⟨4,0,3⟩,⟨-5,0,0⟩,⟨-5,0,0⟩⟩]
def case2 : List Shot := [
  ⟨292820,⟨0,-5,0⟩,⟨0,5,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨1398612,⟨-5,0,0⟩,⟨5,0,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨524872,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨362132,⟨-5,0,0⟩,⟨5,0,0⟩,⟨0,-5,0⟩,⟨0,5,0⟩⟩,
  ⟨118446,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,-5⟩,⟨0,0,5⟩⟩,
  ⟨1171280,⟨-5,0,0⟩,⟨0,-5,0⟩,⟨0,5,0⟩,⟨5,0,0⟩⟩,
  ⟨2342560,⟨-5,0,0⟩,⟨0,0,-5⟩,⟨5,0,0⟩,⟨0,0,-5⟩⟩,
  ⟨236017,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,5⟩⟩,
  ⟨523997,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨86640,⟨-5,0,0⟩,⟨-5,0,0⟩,⟨0,-5,0⟩,⟨3,4,0⟩⟩,
  ⟨101280,⟨0,0,-5⟩,⟨4,0,3⟩,⟨-5,0,0⟩,⟨-5,0,0⟩⟩,
  ⟨302296,⟨-5,0,0⟩,⟨0,-5,0⟩,⟨5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨358308,⟨-5,0,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩,⟨5,0,0⟩⟩]
def case3 : List Shot := [
  ⟨65552,⟨0,-5,0⟩,⟨0,5,0⟩,⟨0,5,0⟩,⟨0,-5,0⟩⟩,
  ⟨58564,⟨0,-5,0⟩,⟨0,5,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨52597,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨-5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨59048,⟨0,-5,0⟩,⟨0,-5,0⟩,⟨0,5,0⟩,⟨0,5,0⟩⟩,
  ⟨67594,⟨0,-5,0⟩,⟨-5,0,0⟩,⟨0,5,0⟩,⟨5,0,0⟩⟩,
  ⟨49351,⟨0,0,-5⟩,⟨-5,0,0⟩,⟨0,0,-5⟩,⟨5,0,0⟩⟩,
  ⟨4210,⟨0,-5,0⟩,⟨-5,0,0⟩,⟨3,4,0⟩,⟨0,-5,0⟩⟩,
  ⟨9030,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,4,3⟩,⟨0,-5,0⟩⟩,
  ⟨1754,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,5⟩,⟨0,0,-5⟩⟩,
  ⟨61090,⟨-5,0,0⟩,⟨0,-5,0⟩,⟨0,5,0⟩,⟨5,0,0⟩⟩,
  ⟨58564,⟨0,0,-5⟩,⟨0,-5,0⟩,⟨0,5,0⟩,⟨0,0,-5⟩⟩,
  ⟨29524,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,5⟩,⟨0,0,5⟩⟩,
  ⟨36892,⟨0,-5,0⟩,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,5,0⟩⟩,
  ⟨27090,⟨4,0,3⟩,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨-5,0,0⟩⟩,
  ⟨58564,⟨0,-5,0⟩,⟨0,5,0⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨6532,⟨-5,0,0⟩,⟨5,0,0⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨56568,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩,⟨0,0,-5⟩⟩,
  ⟨15050,⟨4,3,0⟩,⟨-5,0,0⟩,⟨0,-5,0⟩,⟨-5,0,0⟩⟩,
  ⟨3315,⟨4,0,3⟩,⟨-5,0,0⟩,⟨0,0,-5⟩,⟨-5,0,0⟩⟩,
  ⟨51092,⟨-5,0,0⟩,⟨-5,0,0⟩,⟨5,0,0⟩,⟨5,0,0⟩⟩,
  ⟨9945,⟨0,0,-5⟩,⟨0,-5,0⟩,⟨0,4,3⟩,⟨0,-5,0⟩⟩]
-- End shared launch data

theorem positive :
    case0.all pureShot = true ∧ case1.all pureShot = true ∧
    case2.all pureShot = true ∧ case3.all pureShot = true ∧
    mass case0 = 130321 ∧ mass case1 = 9383112 ∧
    mass case2 = 7819260 ∧ mass case3 = 781926 := by decide +kernel

def val (r : Ray) : Nat → Int
  | 0 => 5
  | 1 => r.x
  | 2 => r.y
  | _ => r.z

def shot (q : Shot) (a b c d : Nat) : Int :=
    q.mass * val q.a a * val q.b b * val q.c c * val q.d d
def moment (l : List Shot) (a b c d : Nat) : Int :=
  (l.map fun q => shot q a b c d).sum

def small (f : Nat → Nat → Nat → Nat → Int) (a b c d : Nat) : Int :=
  f a b c d + f a b d c + f b a c d + f b a d c
def wide (f : Nat → Nat → Nat → Nat → Int) (a b c d : Nat) : Int :=
  small f a b c d + small f a c b d + small f a d b c +
  small f b c a d + small f b d a c + small f c d a b
def sw (a : Nat) := if a=1 then 2 else if a=2 then 1 else a
def avg (f : Nat → Nat → Nat → Nat → Int) (a b c d : Nat) : Int :=
  f a b c d + f (sw a) (sw b) (sw c) (sw d)

def letters (w : Nat) : List Nat := [digit w 64,digit w 16,digit w 4,digit w 1]
def evenWord (w : Nat) : Bool :=
  [1,2,3].all fun a => ((letters w).count a)%2 == 0
def fold (f : Nat → Nat → Nat → Nat → Int) (w : Nat) : Int :=
  if evenWord w then f (digit w 64) (digit w 16) (digit w 4) (digit w 1) else 0
def weight (a b : Nat) : Int :=
  if a≠b then 0 else if a=0 then 361 else if a=3 then 121 else -121
def sym (a b c d : Nat) : Int :=
  weight a b*weight c d+weight a c*weight b d+weight a d*weight b c

def reference (w : Nat) := sym (digit w 64) (digit w 16) (digit w 4) (digit w 1)
def deviation (f : Nat → Nat → Nat → Nat → Int) (n : Int) (w : Nat) : Int :=
  3*361*361 * fold (avg f) w - 625*n*reference w
def crossed (a b c d : Nat) : Int :=
  small (moment case2) a b c d + small (moment case2) (sw c) (sw d) (sw a) (sw b)
def adjacent (a b c d : Nat) : Int :=
  moment case3 a b c d + moment case3 (sw a) (sw c) (sw b) (sw d)
def third (w : Nat) := 3*361*361*fold crossed w - 625*8*mass case2*reference w
def fourth (w : Nat) := 3*361*361*fold adjacent w - 625*2*mass case3*reference w

def first := deviation (wide (moment case0)) (48*mass case0)
def second := deviation (small (moment case1)) (8*mass case1)

theorem noOdd : (words.filter evenWord).length = 40 ∧
    words.all (fun w => evenWord w || reference w == 0) = true := by decide +kernel
theorem differ0 : (words.filter fun w => first w != 0) = [255] := by decide +kernel
theorem differ1 : (words.filter fun w => second w != 0) = [95,175] := by decide +kernel

theorem differ2 : (words.filter fun w => third w != 0) = [95,250] := by decide +kernel
theorem differ3 : (words.filter fun w => fourth w != 0) = [95,187] := by decide +kernel

/-- A schedule intersects every cross pair precisely when it includes
    the whole X family or the whole Y family. -/
theorem cover (xs ys seen : List Nat) :
    (∀ x ∈ xs, ∀ y ∈ ys, x ∈ seen ∨ y ∈ seen) ↔ xs ⊆ seen ∨ ys ⊆ seen := by
  constructor
  · intro h
    by_cases p : xs ⊆ seen
    · exact Or.inl p
    · right
      intro y hy
      apply Classical.byContradiction
      intro miss
      exact p (fun x hx => (h x hx y hy).resolve_right miss)
  · intro h x hx y hy
    exact h.elim (fun p => Or.inl (p hx)) (fun q => Or.inr (q hy))

/-- Replace both Y's by X's to name a possible differing block.
    The six nonconstant blocks are the six placements of ZZ. -/
def coarsen (w : Nat) : Nat :=
  if evenWord w then
    ([64,16,4,1].map fun b => b * (if digit w b = 2 then 1 else digit w b)).sum
  else 0
def tags : List Nat := [95,119,125,215,221,245,255]
def extra (w : Nat) : Bool :=
  w == 255 || ((letters w).count 1 == 2 && (letters w).count 3 == 2)

theorem addresses : (words.filter extra) = tags ∧ tags.length = 7 ∧ tags.Nodup ∧
    (words.filter (fun w => coarsen w == 95)) = [95,175] ∧
    (words.filter (fun w => coarsen w == 255)) = [255] := by decide +kernel

theorem omitted (seen : List Nat) (smallSet : seen.length ≤ 6) :
    ∃ t ∈ tags, ∀ w ∈ seen, coarsen w ≠ t := by
  apply Classical.byContradiction
  intro h
  have sub : tags ⊆ seen.map coarsen := by
    intro t ht
    apply Classical.byContradiction
    intro miss
    exact h ⟨t,ht,fun w hw he => miss (List.mem_map.mpr ⟨w,hw,he⟩)⟩
  have q := addresses.2.2.1.length_le_of_subset sub
  rw [addresses.2.1, List.length_map] at q
  omega

theorem targetNegative : ((361:Int)+121)*(361-3*121) = -964 ∧
    (361:Int)-2*121 = 119 := by decide

end Seven

#print axioms Seven.positive
#print axioms Seven.noOdd
#print axioms Seven.differ0
#print axioms Seven.differ1
#print axioms Seven.differ2
#print axioms Seven.differ3
#print axioms Seven.cover
#print axioms Seven.addresses
#print axioms Seven.omitted
#print axioms Seven.targetNegative
