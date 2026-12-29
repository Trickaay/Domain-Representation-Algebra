import Std
namespace Trace
set_option maxRecDepth 12000
set_option maxHeartbeats 12000000

/-- A base-4 word in N,X,Y,Z. Least-significant digit is lane 4.
    Availability and tilt flags use the low bit for lane 1. -/
def z (k place : Nat) := k / place % 4 == 3
def weight (k : Nat) :=
  (z k 1).toNat + (z k 4).toNat + (z k 16).toNat + (z k 64).toNat
def mask (k : Nat) :=
  (z k 64).toNat + 2*(z k 16).toNat + 4*(z k 4).toNat + 8*(z k 1).toNat
def eligible (lanes cap k : Nat) : Bool :=
  mask k &&& lanes == mask k && weight k <= cap
def flags (lanes cap : Nat) :=
  (List.range 256).foldl (fun bits k => if eligible lanes cap k then bits ||| (1 <<< k) else bits) 0
def count (lanes cap : Nat) := ((List.range 256).filter (eligible lanes cap)).length
def layers (lanes : Nat) := (List.range 5).map (count lanes)

/-- A tilted lane can replace digit Z by digit Y (index decrement
    64, 16, 4 or 1). Enumerate the support including the leading digit. -/
def add (bits tilts flag step : Nat) :=
  if tilts &&& flag == 0 then bits else bits ||| (bits >>> step)
def support (k m : Nat) :=
  let a := add (1 <<< k) m 1 64
  let b := add a m 2 16
  let c := add b m 4 4
  add c m 8 1

/-- Low byte = target ID, next four bits = tilted lanes, bit 12 =
    refused, so no pivot may be installed. Report none on a bad trace. -/
def replay (lanes cap : Nat) : List Nat → Nat → Option Nat
  | [], seen => some seen
  | id :: more, seen =>
    let k := id % 256
    let tilt := id / 256 % 16
    let newBit := 1 <<< k
    let union := seen ||| newBit
    let needed := support k tilt
    if id < 8192 && eligible lanes cap k && (tilt &&& mask k == tilt) &&
       (seen &&& newBit == 0) && (needed &&& union == needed)
    then replay lanes cap more (if id >= 4096 then seen else union)
    else none

def certified (lanes cap start attempts refused rank : Nat) (events : List Nat) : Bool :=
  events.length == attempts && (events.filter (fun j => j >= 4096)).length == refused &&
  replay lanes cap events start == some (flags lanes cap) &&
  count lanes cap == rank

theorem totals : layers 15 = [81,189,243,255,256] := by decide +kernel
theorem tierSizes : ((List.range 5).map fun d =>
    ((List.range 256).filter fun k => weight k == d).length) = [81,108,54,12,1] := by decide +kernel
theorem finalOnly : flags 15 3 + (1 <<< 255) = flags 15 4 ∧
    flags 15 4 = (1 <<< 256) - 1 := by decide +kernel
theorem dropped : replay 15 4 [4096,0] 0 = some 1 := by decide +kernel
theorem duplicate : replay 15 4 [0,0] 0 = none := by decide +kernel
theorem unready : replay 15 4 [2303] 0 = none := by decide +kernel
theorem limited : replay 15 3 [255] 0 = none := by decide +kernel
theorem badLane : replay 11 4 [12] 0 = none := by decide +kernel

/-- Four stored phase tracks, four separate half checks. Count only
    missing stream channels, regardless of the number of time samples. -/
def bits (n : Nat) := (List.range 4).filter fun i => (n >>> i) &&& 1 == 1
def need (n : Nat) := (List.range 4).filter fun i => (n >>> i) &&& 1 == 0
theorem streamMasks : ((List.range 16).all fun q => (List.range 16).all fun h =>
    (need q).length + (need h).length + (bits q).length + (bits h).length == 8) = true := by
  decide +kernel

/-- Exact finite structural records, generated from the numerical study. -/
theorem subset0 : layers 0 = [81, 81, 81, 81, 81] := by decide +kernel
theorem subset1 : layers 1 = [81, 108, 108, 108, 108] := by decide +kernel
theorem subset2 : layers 2 = [81, 108, 108, 108, 108] := by decide +kernel
theorem subset3 : layers 3 = [81, 135, 144, 144, 144] := by decide +kernel
theorem subset4 : layers 4 = [81, 108, 108, 108, 108] := by decide +kernel
theorem subset5 : layers 5 = [81, 135, 144, 144, 144] := by decide +kernel
theorem subset6 : layers 6 = [81, 135, 144, 144, 144] := by decide +kernel
theorem subset7 : layers 7 = [81, 162, 189, 192, 192] := by decide +kernel
theorem subset8 : layers 8 = [81, 108, 108, 108, 108] := by decide +kernel
theorem subset9 : layers 9 = [81, 135, 144, 144, 144] := by decide +kernel
theorem subset10 : layers 10 = [81, 135, 144, 144, 144] := by decide +kernel
theorem subset11 : layers 11 = [81, 162, 189, 192, 192] := by decide +kernel
theorem subset12 : layers 12 = [81, 135, 144, 144, 144] := by decide +kernel
theorem subset13 : layers 13 = [81, 162, 189, 192, 192] := by decide +kernel
theorem subset14 : layers 14 = [81, 162, 189, 192, 192] := by decide +kernel
theorem subset15 : layers 15 = [81, 189, 243, 255, 256] := by decide +kernel

-- light/audit, light/even, light/mixed, light/normal, light/odd, light/perturbed, light/product, light/reversed, light/standing, light/travelling, light/weak, light/wide, sound/audit, sound/even, sound/mixed, sound/normal, sound/odd, sound/perturbed, sound/product, sound/reversed, sound/standing, sound/travelling, sound/weak, sound/wide
def events0 : List Nat := [
  3,7,11,12,13,14,19,23,27,28,29,30,35,39,43,44,
  45,46,48,49,50,52,53,54,56,57,58,67,71,75,76,77,
  78,83,87,91,92,93,94,99,103,107,108,109,110,112,113,114,
  116,117,118,120,121,122,131,135,139,140,141,142,147,151,155,156,
  157,158,163,167,171,172,173,174,176,177,178,180,181,182,184,185,
  186,192,193,194,196,197,198,200,201,202,208,209,210,212,213,214,
  216,217,218,224,225,226,228,229,230,232,233,234,15,31,47,51,
  55,59,60,61,62,79,95,111,115,119,123,124,125,126,143,159,
  175,179,183,187,188,189,190,195,199,203,204,205,206,211,215,219,
  220,221,222,227,231,235,236,237,238,240,241,242,244,245,246,248,
  249,250,63,127,191,207,223,239,243,247,251,252,253,254,255]
theorem path0 : certified 15 4 2792972246313709472045385922614196917014116183770999 175 0 256 events0 = true := by decide +kernel

-- light/bad, light/lost, sound/bad, sound/lost
def events1 : List Nat := [
  3,7,11,19,23,27,35,39,43,48,49,50,52,53,54,56,
  57,58,67,71,75,83,87,91,99,103,107,112,113,114,116,117,
  118,120,121,122,131,135,139,147,151,155,163,167,171,176,177,178,
  180,181,182,184,185,186,192,193,194,196,197,198,200,201,202,208,
  209,210,212,213,214,216,217,218,224,225,226,228,229,230,232,233,
  234,51,55,59,115,119,123,179,183,187,195,199,203,211,215,219,
  227,231,235,240,241,242,244,245,246,248,249,250,243,247,251]
theorem path1 : certified 11 4 2792972246313709472045385922614196917014116183770999 111 0 192 events1 = true := by decide +kernel

-- light/cold, sound/cold
def events2 : List Nat := [
  0,1,2,4,5,6,8,9,10,16,17,18,20,21,22,24,
  25,26,32,33,34,36,37,38,40,41,42,64,65,66,68,69,
  70,72,73,74,80,81,82,84,85,86,88,89,90,96,97,98,
  100,101,102,104,105,106,128,129,130,132,133,134,136,137,138,144,
  145,146,148,149,150,152,153,154,160,161,162,164,165,166,168,169,
  170,3,7,11,12,13,14,19,23,27,28,29,30,35,39,43,
  44,45,46,48,49,50,52,53,54,56,57,58,67,71,75,76,
  77,78,83,87,91,92,93,94,99,103,107,108,109,110,112,113,
  114,116,117,118,120,121,122,131,135,139,140,141,142,147,151,155,
  156,157,158,163,167,171,172,173,174,176,177,178,180,181,182,184,
  185,186,192,193,194,196,197,198,200,201,202,208,209,210,212,213,
  214,216,217,218,224,225,226,228,229,230,232,233,234,15,31,47,
  51,55,59,60,61,62,79,95,111,115,119,123,124,125,126,143,
  159,175,179,183,187,188,189,190,195,199,203,204,205,206,211,215,
  219,220,221,222,227,231,235,236,237,238,240,241,242,244,245,246,
  248,249,250,63,127,191,207,223,239,243,247,251,252,253,254,255]
theorem path2 : certified 15 4 0 256 0 256 events2 = true := by decide +kernel

-- light/subset46, sound/subset46
def events3 : List Nat := [
  0,1,8,9,10,21,22,24,34,36,37,64,65,66,73,74,
  80,86,88,89,100,101,102,129,130,132,138,144,145,152,153,154,
  165,166,168,3,7,11,12,13,14,19,23,27,28,29,30,35,
  39,43,44,45,46,48,49,50,52,53,54,56,57,58,67,71,
  75,76,77,78,83,87,91,92,93,94,99,103,107,108,109,110,
  112,113,114,116,117,118,120,121,122,131,135,139,140,141,142,147,
  151,155,156,157,158,163,167,171,172,173,174,176,177,178,180,181,
  182,184,185,186,192,193,194,196,197,198,200,201,202,208,209,210,
  212,213,214,216,217,218,224,225,226,228,229,230,232,233,234,15,
  31,47,51,55,59,60,61,62,79,95,111,115,119,123,124,125,
  126,143,159,175,179,183,187,188,189,190,195,199,203,204,205,206,
  211,215,219,220,221,222,227,231,235,236,237,238,240,241,242,244,
  245,246,248,249,250,63,127,191,207,223,239,243,247,251,252,253,
  254,255]
theorem path3 : certified 15 4 2278483639779664926560973610835807380010158492418164 210 0 256 events3 = true := by decide +kernel

-- light/power, sound/power
def events4 : List Nat := [
  ]
theorem path4 : certified 0 4 2792972246313709472045385922614196917014116183770999 0 0 81 events4 = true := by decide +kernel

-- light/retry, sound/retry
def events5 : List Nat := [
  3,7,11,12,13,14,19,23,27,28,29,30,35,39,43,44,
  45,46,67,71,75,76,77,78,83,87,91,92,93,94,99,103,
  107,108,109,110,131,135,139,140,141,142,147,151,155,156,157,158,
  163,167,171,172,173,174,192,193,194,196,197,198,200,201,202,208,
  209,210,212,213,214,216,217,218,224,225,226,228,229,230,232,233,
  234,4144,560,561,562,564,565,566,568,569,570,624,625,626,628,629,
  630,632,633,634,688,689,690,692,693,694,696,697,698,15,31,47,
  79,95,111,143,159,175,195,199,203,204,205,206,211,215,219,220,
  221,222,227,231,235,236,237,238,563,567,571,572,573,574,627,631,
  635,636,637,638,691,695,699,700,701,702,752,753,754,756,757,758,
  760,761,762,207,223,239,575,639,703,755,759,763,764,765,766,767]
theorem path5 : certified 15 4 2792972246313709472045385922614196917014116183770999 176 1 256 events5 = true := by decide +kernel

-- light/tilted, sound/tilted
def events6 : List Nat := [
  1036,1037,1038,1052,1053,1054,1068,1069,1070,1100,1101,1102,1116,1117,1118,1132,
  1133,1134,1164,1165,1166,1180,1181,1182,1196,1197,1198,448,449,450,452,453,
  454,456,457,458,464,465,466,468,469,470,472,473,474,480,481,482,
  484,485,486,488,489,490,2051,2055,2059,2067,2071,2075,2083,2087,2091,560,
  561,562,564,565,566,568,569,570,2115,2119,2123,2131,2135,2139,2147,2151,
  2155,624,625,626,628,629,630,632,633,634,2179,2183,2187,2195,2199,2203,
  2211,2215,2219,688,689,690,692,693,694,696,697,698,1484,1485,1486,1500,
  1501,1502,1516,1517,1518,3087,3103,3119,1596,1597,1598,3151,3167,3183,1660,1661,
  1662,3215,3231,3247,1724,1725,1726,2499,2503,2507,2515,2519,2523,2531,2535,2539,
  1008,1009,1010,1012,1013,1014,1016,1017,1018,2611,2615,2619,2675,2679,2683,2739,
  2743,2747,3535,3551,3567,2044,2045,2046,3647,3711,3775,3059,3063,3067,4095]
theorem path6 : certified 15 4 2792972246313709472045385922614196917014116183770999 175 0 256 events6 = true := by decide +kernel

-- light/triple, sound/triple
def events7 : List Nat := [
  3,7,11,12,13,14,19,23,27,28,29,30,35,39,43,44,
  45,46,48,49,50,52,53,54,56,57,58,67,71,75,76,77,
  78,83,87,91,92,93,94,99,103,107,108,109,110,112,113,114,
  116,117,118,120,121,122,131,135,139,140,141,142,147,151,155,156,
  157,158,163,167,171,172,173,174,176,177,178,180,181,182,184,185,
  186,192,193,194,196,197,198,200,201,202,208,209,210,212,213,214,
  216,217,218,224,225,226,228,229,230,232,233,234,15,31,47,51,
  55,59,60,61,62,79,95,111,115,119,123,124,125,126,143,159,
  175,179,183,187,188,189,190,195,199,203,204,205,206,211,215,219,
  220,221,222,227,231,235,236,237,238,240,241,242,244,245,246,248,
  249,250,63,127,191,207,223,239,243,247,251,252,253,254]
theorem path7 : certified 15 3 2792972246313709472045385922614196917014116183770999 174 0 255 events7 = true := by decide +kernel

def vote : Option Int → Option Int → Option Int → Option Int
  | some a,some b,some c => if a=b ∧ b=c then some a.sign else none
  | _,_,_ => none
def saved : List (Option Int × Option Int × Option Int × Option Int) :=
  [(none,none,none,none),
   (none,none,none,none),
   (none,none,none,none),
   (some (0),some (0),some (0),some (0)),
   (some (0),some (0),some (0),some (0)),
   (some (0),some (0),some (0),some (0)),
   (some (1),some (1),some (1),some (1)),
   (some (1),some (1),some (1),some (1)),
   (some (1),some (1),some (1),some (1)),
   (some (0),none,some (1),none),
   (none,some (1),some (1),none),
   (some (1),some (1),some (1),some (1))]
theorem marks : (saved.all fun (a,b,c,d) => vote a b c == d) = true := by decide +kernel
end Trace

#print axioms Trace.totals
#print axioms Trace.tierSizes
#print axioms Trace.finalOnly
#print axioms Trace.dropped
#print axioms Trace.duplicate
#print axioms Trace.unready
#print axioms Trace.limited
#print axioms Trace.badLane
#print axioms Trace.streamMasks
#print axioms Trace.subset0
#print axioms Trace.subset1
#print axioms Trace.subset2
#print axioms Trace.subset3
#print axioms Trace.subset4
#print axioms Trace.subset5
#print axioms Trace.subset6
#print axioms Trace.subset7
#print axioms Trace.subset8
#print axioms Trace.subset9
#print axioms Trace.subset10
#print axioms Trace.subset11
#print axioms Trace.subset12
#print axioms Trace.subset13
#print axioms Trace.subset14
#print axioms Trace.subset15
#print axioms Trace.path0
#print axioms Trace.path1
#print axioms Trace.path2
#print axioms Trace.path3
#print axioms Trace.path4
#print axioms Trace.path5
#print axioms Trace.path6
#print axioms Trace.path7
#print axioms Trace.marks
