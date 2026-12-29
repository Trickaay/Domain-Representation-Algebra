import Std

/- The label has three constructors. A blank observation has type Option Tag.
   Winding and the temporal phase are separate coordinates. The real-return
   enclosures are supplied by the chart calculation, not assumed physical data. -/
namespace Geometry9
open Lean.Grind Std
set_option maxHeartbeats 2000000

inductive Tag where
 | hyp | flat | sphere
 deriving DecidableEq, Repr
open Tag

def symbol : Tag → String
 | hyp => "−9"
 | flat => "9"
 | sphere => "+9"

def parse (s : String) : Option Tag :=
  if s="−9" then some hyp else if s="9" then some flat
  else if s="+9" then some sphere else none

def slot : Tag → Nat
 | hyp => 0
 | flat => 1
 | sphere => 2

def number : Tag → Int
 | hyp => -9
 | flat => 9
 | sphere => 9

theorem readBack (g : Tag) : parse (symbol g) = some g := by
  cases g <;> decide +kernel

theorem threeLabels (a b : Tag) (h : symbol a = symbol b) : a=b := by
  exact Option.some.inj ((readBack a).symm.trans ((congrArg parse h).trans (readBack b)))

theorem noNumericInverse : ¬ ∃ f : Int → Tag, ∀ g, f (number g) = g := by
  rintro ⟨f,h⟩
  exact (by decide +kernel : flat ≠ sphere) ((h flat).symm.trans (h sphere))

theorem noResidue (g : Tag) : number g % 9 = 0 := by
  cases g <;> decide +kernel

theorem unobserved : parse "" = none ∧ parse "0" = none ∧ parse "9" = some flat := by
  decide +kernel

def pack (g : Tag) (u : Nat) := 36*slot g+u

theorem address (g : Tag) (u : Nat) (hu : u<36) :
    pack g u < 108 ∧ pack g u % 36 = u ∧ pack g u / 36 = slot g := by
  cases g <;> simp only [pack,slot] <;> omega

theorem distinct (g h : Tag) (u v : Nat) (hu : u<36) (hv : v<36)
    (eq : pack g u=pack h v) : g=h ∧ u=v := by
  cases g <;> cases h <;> simp [pack,slot] at * <;> omega

theorem full (v : Nat) (hv : v<108) : ∃ g : Tag, ∃ u : Nat, u<36 ∧ pack g u=v := by
  by_cases h : v<36
  · exact ⟨hyp,v,h,by simp [pack,slot]⟩
  by_cases k : v<72
  · exact ⟨flat,v-36,by omega,by simp only [pack,slot]; omega⟩
  exact ⟨sphere,v-72,by omega,by simp only [pack,slot]; omega⟩

theorem noWindingDecoder (w : Int) : ¬ ∃ f : Int → Tag, ∀ g : Tag, f w = g := by
  rintro ⟨f,h⟩
  exact (by decide +kernel : hyp ≠ flat) ((h hyp).symm.trans (h flat))

theorem noPhaseDecoder (u : Nat) : ¬ ∃ f : Nat → Tag, ∀ g : Tag, f u = g := by
  rintro ⟨f,h⟩
  exact (by decide +kernel : hyp ≠ sphere) ((h hyp).symm.trans (h sphere))

/- Coherent quadratures. The time factor and the static rotation commute.
   Cleared denominators require a nonzero reference for physical division. -/
section
variable {R : Type} [CommRing R]

def rot (x y : R) (v : R × R) := (x*v.1-y*v.2, y*v.1+x*v.2)
def energy (v : R × R) := v.1^2+v.2^2
def difference (v z : R × R) :=
  energy (v.1+z.1,v.2+z.2)-energy (v.1-z.1,v.2-z.2)

theorem timeCommutes (a b x y : R) (v : R × R) :
    rot a b (rot x y v) = rot x y (rot a b v) := by
  simp only [rot, Prod.mk.injEq]
  grind

theorem gain (x y : R) (v : R × R) :
    energy (rot x y v)=(x^2+y^2)*energy v := by
  simp only [energy,rot]
  grind

theorem inversePhase (x y : R) (h : x^2+y^2=1) (v : R × R) :
    rot x (-y) (rot x y v) = v := by
  cases v
  simp only [rot,Prod.mk.injEq]
  grind

theorem coherent (x y : R) (v : R × R) :
    difference v (rot x y v) = 4*x*energy v := by
  simp only [difference,rot,energy]
  grind

theorem reverseSame (x y : R) (v : R × R) :
    difference v (rot x (-y) v) = difference v (rot x y v) := by
  rw [coherent,coherent]

theorem missing (x y : R) :
    difference (0,0) (rot x y (0,0)) = 0 := by
  rw [coherent]
  simp only [energy]
  grind

theorem isolate (h b x : R) :
    (x+h*b)-(x+b)=(h-1)*b ∧ h*(x+b)-(x+h*b)=(h-1)*x := by grind

theorem samePhase (h x b : R) : h*(x+b)=h*x+h*b := by grind

theorem halfAngle (a b : R) :
    (a+b)+(a-b)=2*a ∧ (a+b)-(a-b)=2*b := by grind

-- Bin after a spatial quarter shift and demodulation is A - i B.
theorem offQuarter (a b c d : R) :
    let x := a+c
    let y := b+d
    let u := a+d
    let v := b-c
    u-y+v+x=2*a ∧ v+x-u+y=2*b := by
  dsimp
  grind

-- No division by z^9-1 is allowed on the original clock.
theorem residual (z a b : R) : (a*z^9+b)-(a+b)=(z^9-1)*a := by grind

theorem sameStation (z a b : R) (h : z^9=1) : a*z^9+b=a+b := by rw [h]; grind

theorem alternate (x y z : R) : (x-y)+z=0 → y=x+z := by grind

end

def cost (m : Nat) := max m (9-m)

theorem costs : (List.range 8).map (fun j => cost (j+1))=[8,7,6,5,5,6,7,8] := by
  decide +kernel

-- These inequalities locate the nonzero coefficient of z^s times a
-- monic polynomial of degree t with nonzero constant term.
theorem lower (m t : Nat) (hm : 1≤m) (hi : m≤8) (ht : t<cost m) :
    (∃ s : Nat, s+t=m-1 ∧ s+t≤7) ∨ m-1+t≤7 := by
  unfold cost at ht
  by_cases h : t≤m-1
  · left; exact ⟨m-1-t,by omega,by omega⟩
  right; omega

theorem isolatedIndex : ∀ a r : Fin 8,
    r.val % cost (a.val+1) = a.val % cost (a.val+1) → r.val=a.val := by
  decide +kernel

theorem extraSamples (b j : Nat) : (9*(2*j+1))%2=1 ∧ (2*b)%2=0 := by omega

theorem binSeven : (7 : Int)%9=(-2 : Int)%9 ∧ (7 : Int)%18≠(-2 : Int)%18 := by
  decide +kernel

theorem coherentQuarterSlots :
    (7 : Int)%4=3 ∧ (-2 : Int)%4=2 ∧ ((-2 : Int)-7)%4=3 := by decide +kernel

theorem gridFull (a b : Int) (ha : -8≤a) (ha' : a≤8) (hb : -8≤b) (hb' : b≤8)
    (h : a%18=b%18) : a=b := by omega

theorem spare (a : Int) (ha : -8≤a) (ha' : a≤8) : a%18≠9 := by omega

theorem twoMissing : ∀ a b : Fin 9, a≠b →
    (9*(2*a.val+1))%18=(9*(2*b.val+1))%18 ∧
    (7*(2*a.val+1))%18≠(7*(2*b.val+1))%18 := by decide +kernel

theorem outsideBand :
    (133 : Int)%9=7 ∧ (133 : Int)%14=7 ∧ (133 : Int)≠7 := by decide +kernel

-- Integer scores in thousandths, externally justified input bands.
def valid (g : Tag) (q : Int) : Prop :=
  match g with
  | hyp => -1000≤q ∧ q≤ -856
  | sphere => 33≤q ∧ q≤34
  | flat => q=1000

def classify (r : Int) : Option Tag :=
  if -1440≤r ∧ r≤ -416 then some hyp
  else if -407≤r ∧ r≤474 then some sphere
  else if 560≤r ∧ r≤1440 then some flat
  else none

theorem margin (g : Tag) (q r : Int) (hq : valid g q)
    (hr : -440≤r-q ∧ r-q≤440) : classify r=some g := by
  cases g <;> simp only [valid] at hq <;> unfold classify <;> split <;> first | omega | rfl | (split <;> first | omega | rfl | (split <;> first | omega | rfl))

theorem gap : classify (-411)=none ∧ classify 510=none ∧ classify 1000=some flat := by
  decide +kernel

theorem overlap : (-411 : Int)-(-856)=445 ∧ 33-(-411 : Int)=444 := by decide +kernel

theorem mesh : 42*319<57*238 ∧
    (-171409131485897 : Int)*400*319*4096 + 57*81*81*200000000000000 <
       (-856 : Int)*200000000000*400*319*4096 := by decide +kernel

theorem endpoints :
    178037992455934*1000>890*200000000000000 ∧
    149954479491008*1000<750*200000000000000 ∧
    108966172231275*1000>544*200000000000000 := by decide +kernel

end Geometry9

#print axioms Geometry9.readBack
#print axioms Geometry9.threeLabels
#print axioms Geometry9.noNumericInverse
#print axioms Geometry9.noResidue
#print axioms Geometry9.unobserved
#print axioms Geometry9.address
#print axioms Geometry9.distinct
#print axioms Geometry9.full
#print axioms Geometry9.noWindingDecoder
#print axioms Geometry9.noPhaseDecoder
#print axioms Geometry9.timeCommutes
#print axioms Geometry9.gain
#print axioms Geometry9.inversePhase
#print axioms Geometry9.coherent
#print axioms Geometry9.reverseSame
#print axioms Geometry9.missing
#print axioms Geometry9.isolate
#print axioms Geometry9.samePhase
#print axioms Geometry9.halfAngle
#print axioms Geometry9.offQuarter
#print axioms Geometry9.residual
#print axioms Geometry9.sameStation
#print axioms Geometry9.alternate
#print axioms Geometry9.costs
#print axioms Geometry9.lower
#print axioms Geometry9.isolatedIndex
#print axioms Geometry9.extraSamples
#print axioms Geometry9.binSeven
#print axioms Geometry9.coherentQuarterSlots
#print axioms Geometry9.gridFull
#print axioms Geometry9.spare
#print axioms Geometry9.twoMissing
#print axioms Geometry9.outsideBand
#print axioms Geometry9.margin
#print axioms Geometry9.gap
#print axioms Geometry9.overlap
#print axioms Geometry9.mesh
#print axioms Geometry9.endpoints
