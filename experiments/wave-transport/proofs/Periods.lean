import Std

/- The integer part of an analytic enclosure. The q-series identities,
   Cauchy estimates and Rouche theorem remain arguments in the text. -/
namespace Periods
open Lean.Grind Std
set_option maxHeartbeats 18000000
set_option maxRecDepth 18000
set_option exponentiation.threshold 5000

def unit : Int := 10^30
def delta : Int := 19796399841
def den : Int := 3814697265625
def jr : Int := 748085713262298220398551333869374
def ji : Int := 703660333560731454562959223937480
abbrev C := Int × Int
def q : C := (28437388917395273074811130, -1088388655572274915633073968)
def sq (a : C) := a.1^2+a.2^2
def mul (a b : C) := (a.1*b.1-a.2*b.2, a.1*b.2+a.2*b.1)

def reLo := jr*den+1603994870509858427*unit
def reHi := reLo+den
def reD := delta*(11420414001963*unit)^2
def imHi := 3702461106212723674235*unit^2-ji^2*den
def imLo := imHi-(2*ji+1)*den
def imD := delta*(26301213446520789*unit^2)^2

theorem realBox : 0 < reLo ∧ reLo^2 < reD ∧ reD < reHi^2 := by decide +kernel
theorem imagBox : 0 < imLo ∧ imLo^2 < imD ∧ imD < imHi^2 := by decide +kernel
theorem discs : sq (jr,ji) < (1100*unit)^2 ∧ 100^2 < sq q ∧ 900^2*sq q < unit^2 := by
  decide +kernel

def eisen (k n : Nat) : Int :=
  if n = 0 then 1 else (if k=4 then 240 else -504) *
    ((List.range (n+1)).map fun d =>
      if d ≠ 0 ∧ n%d = 0 then (d : Int)^(k-1) else 0).sum

def conv (f g : Nat → Int) (n : Nat) : Int :=
  ((List.range (n+1)).map fun i => f i*g (n-i)).sum


-- Split the arithmetic into short independent convolutions. The direct
-- tables are checked against sigma_k before the Horner evaluation.
def terms := List.range 34
def e4Entries : List Int :=
  [1, 240, 2160, 6720, 17520, 30240,
   60480, 82560, 140400, 181680, 272160, 319680,
   490560, 527520, 743040, 846720, 1123440, 1179360,
   1635120, 1646400, 2207520, 2311680, 2877120, 2920320,
   3931200, 3780240, 4747680, 4905600, 6026880, 5853600,
   7620480, 7150080, 8987760, 8951040]
def e4 (i : Nat) := e4Entries[i]!

def e6Entries : List Int :=
  [1, -504, -16632, -122976, -532728, -1575504,
   -4058208, -8471232, -17047800, -29883672, -51991632, -81170208,
   -129985632, -187132176, -279550656, -384422976, -545530104, -715608432,
   -986161176, -1247954400, -1665307728, -2066980608, -2678616864, -3243917376,
   -4159663200, -4923450504, -6175361808, -7261732800, -8954092224, -10337619600,
   -12685958208, -14429092608, -17456963832, -19805530752]
def e6 (i : Nat) := e6Entries[i]!

def sq4Entries : List Int :=
  [1, 480, 61920, 1050240, 7926240, 37500480,
   135480960, 395301120, 1014559200, 2296875360, 4837561920, 9353842560,
   17342613120, 30119288640, 50993844480, 82051050240, 129863578080, 196962563520,
   296296921440, 429058435200, 619245426240, 864918850560, 1206645690240, 1634316215040,
   2219855529600, 2929725000480, 3885388234560, 5023266412800, 6527607394560, 8279940628800,
   10584585480960, 13206054773760, 16622537994720, 20466207521280]
def sq4 (i : Nat) := sq4Entries[i]!

def cubeEntries : List Int :=
  [1, 720, 179280, 16954560, 396974160, 4632858720,
   34413301440, 187477879680, 814940600400, 2975469665040, 9486467837280, 27053330840640,
   70485969919680, 169930679355360, 384163875688320, 820167497170560, 1668890801059920, 3249626139960480,
   6096884624994960, 11045508493118400, 19428434736248160, 33213183182000640, 55431582035319360, 90344577991916160,
   144355754667499200, 226066346180748720, 348188710747580640, 527108064779721600, 786767305782407040, 1156841469349797600,
   1680521624263117440, 2409208948515479040, 3417886973693900880, 4792384327947390720]
def cube (i : Nat) := cubeEntries[i]!

def discEntries : List Int :=
  [0, 1, -24, 252, -1472, 4830,
   -6048, -16744, 84480, -113643, -115920, 534612,
   -370944, -577738, 401856, 1217160, 987136, -6905934,
   2727432, 10661420, -7109760, -4219488, -12830688, 18643272,
   21288960, -25499225, 13865712, -73279080, 24647168, 128406630,
   -29211840, -52843168, -196706304, 134722224]
def disc (i : Nat) := discEntries[i]!

theorem seriesCheck :
    terms.map (eisen 4) = e4Entries ∧ terms.map (eisen 6) = e6Entries := by decide +kernel
theorem cubicCheck :
    terms.map (conv e4 e4) = sq4Entries ∧ terms.map (conv e4 sq4) = cubeEntries := by
  decide +kernel
theorem integral :
    (terms.all fun i => 1728*disc i == cube i - conv e6 e6 i) = true ∧
    (List.range 5).map disc = [0,1,-24,252,-1472] := by decide +kernel

def coef (i : Nat) : C := (cube i*unit-jr*disc i, -ji*disc i)
def horner : List C → C × Int
  | [] => ((0,0),1)
  | a :: t =>
    let (v,d) := horner t
    let (b,c) := mul v q
    ((b+a.1*d,c+a.2*d),unit*d)
def value := horner (terms.map coef)
def slope := horner (terms.tail.map fun (i : Nat) => ((i : Int)*(coef i).1,(i : Int)*(coef i).2))
theorem residual : sq value.1*10^54 < 4*value.2^2 := by decide +kernel
theorem derivative : sq slope.1 > 1000^2*slope.2^2 := by decide +kernel

theorem cauchy : 300*8*10^28 < 7*8^34 ∧
    1000*200^2*10^48 < 10^28*(10^28-200) ∧ 3*10^28 < 1000*10^27 := by decide +kernel

section
variable {R : Type} [CommRing R]
def frame (u v d : R) (x : R × R) : R × R := (d*x.1, d*(u*x.1+v*x.2))
def area (x y : R × R) := x.1*y.2-x.2*y.1
def spin (a b : R) (x : R × R) := (a*x.1-b*x.2, b*x.1+a*x.2)
def back (u v d : R) (x : R × R) := (v*d*x.1,d*(x.2-u*x.1))

theorem oriented (u v d : R) (det : d*d*v=1) (x y : R × R) :
    area (frame u v d x) (frame u v d y) = area x y := by
  have := congrArg (fun t => t*area x y) det
  simp only [area,frame] at *
  grind

theorem inverse (u v d : R) (det : d*d*v=1) (x : R × R) :
    back u v d (frame u v d x) = x ∧ frame u v d (back u v d x) = x := by
  have := congrArg (fun t => t*x.1) det
  have := congrArg (fun t => t*x.2) det
  simp only [back,frame,Prod.ext_iff]
  grind

theorem transport (u v d a b : R) (det : d*d*v=1) (x : R × R) :
    frame u v d (spin a b (back u v d (frame u v d x))) = frame u v d (spin a b x) := by
  rw [(inverse u v d det x).1]
end
end Periods

#print axioms Periods.realBox
#print axioms Periods.imagBox
#print axioms Periods.discs
#print axioms Periods.seriesCheck
#print axioms Periods.cubicCheck
#print axioms Periods.integral
#print axioms Periods.residual
#print axioms Periods.derivative
#print axioms Periods.cauchy
#print axioms Periods.oriented
#print axioms Periods.inverse
#print axioms Periods.transport
