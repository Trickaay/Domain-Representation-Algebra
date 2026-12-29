import Std
set_option maxRecDepth 10000
set_option maxHeartbeats 4000000
namespace Reconstruction

open Lean.Grind
structure Col (F : Type) where
  x : F
  y : F
  w : F
  z : F

variable {F : Type} [Field F] [IsCharP F 0]

def minus (a b : Col F) : Col F :=
  ⟨a.x-b.x, a.y-b.y, a.w-b.w, a.z-b.z⟩

-- D, ordinary real, C and S are the four measured signed totals.
def fits (a : Col F) (D E C S : F) : Prop :=
  a.x=D ∧ a.x+a.w=2*E ∧
  -72*a.x+48*a.z=144*C ∧ 72*a.x+12*a.y-48*a.z=144*S

theorem unique (a b : Col F) (D E C S : F)
    (ha : fits a D E C S) (hb : fits b D E C S) : a=b := by
  unfold fits at *
  cases a
  cases b
  simp only [Col.mk.injEq]
  grind

-- The unknowns are the four columns themselves.
def compatible (ac ad bc bd : Col F) : Prop :=
  fits ad              (-16)   12    0    0 ∧
  fits bc                16    12    0    0 ∧
  fits (minus ac bc)    (-8) (-12) (-4)   4 ∧
  fits (minus ad bd)   (-16)   12    0  (-4)

def A : Col F := ⟨8,0,-8,0⟩
def B : Col F := ⟨-16,0,40,-24⟩
def C : Col F := ⟨16,0,8,24⟩
def D : Col F := ⟨0,48,0,0⟩

omit [IsCharP F 0] in
theorem existsTable : compatible (A : Col F) B C D := by
  unfold compatible fits minus A B C D
  refine ⟨⟨?_,?_,?_,?_⟩,⟨?_,?_,?_,?_⟩,⟨?_,?_,?_,?_⟩,⟨?_,?_,?_,?_⟩⟩ <;> grind

omit [IsCharP F 0] in
theorem cancelRight (a b c : Col F) (h : minus a c = minus b c) : a=b := by
  cases a
  cases b
  unfold minus at h
  simp only [Col.mk.injEq] at *
  grind

omit [IsCharP F 0] in
theorem cancelLeft (a b c : Col F) (h : minus c a = minus c b) : a=b := by
  cases a
  cases b
  unfold minus at h
  simp only [Col.mk.injEq] at *
  grind

-- No prescribed norm, old column, or alternative matrix is assumed here.
theorem recovered (ac ad bc bd : Col F) :
    compatible ac ad bc bd ↔ ac=A ∧ ad=B ∧ bc=C ∧ bd=D := by
  constructor
  · rintro ⟨had,hbc,hlc,hld⟩
    have h := existsTable (F:=F)
    obtain ⟨u,v,w,z⟩ := h
    have h1 := unique _ _ _ _ _ _ had u
    have h2 := unique _ _ _ _ _ _ hbc v
    rw [h2] at hlc
    rw [h1] at hld
    exact ⟨cancelRight _ _ _ (unique _ _ _ _ _ _ hlc w), h1, h2,
      cancelLeft _ _ _ (unique _ _ _ _ _ _ hld z)⟩
  · rintro ⟨rfl,rfl,rfl,rfl⟩
    exact existsTable

-- On an arbitrary input (a,b,c,d) in product order.
def image (a b c d : F) : Col F :=
    ⟨8*a-16*b+16*c,48*d,-8*a+40*b+8*c,-24*b+24*c⟩

omit [IsCharP F 0] in
theorem readings (a b c d : F) :
    fits (image a b c d) (8*a-16*b+16*c) (12*(b+c)) (-4*a) (4*(a+d)) := by
  unfold fits image
  refine ⟨?_,?_,?_,?_⟩ <;> grind

theorem recoverInput (a b c d u v j k : F)
    (h : fits (image a b c d) u v j k) :
    4*a= -j ∧ 4*d=j+k ∧ 12*(b+c)=v ∧ 16*(c-b)=u+2*j := by
  unfold fits image at h
  grind

-- Integral error tests apply AFTER learning the table, under fixed labels.
def measured (a b c d U V J K : Int) : Prop :=
  U=8*a-16*b+16*c ∧ V=12*(b+c) ∧ J= -4*a ∧ K=4*(a+d)
def accepts (U V J K : Int) : Prop := ∃ a b c d : Int, measured a b c d U V J K

theorem integerCriterion (U V J K : Int) :
    accepts U V J K ↔
      J%4=0 ∧ (J+K)%4=0 ∧ V%12=0 ∧ (U+2*J)%16=0 ∧
      (V/12-(U+2*J)/16)%2=0 := by
  constructor
  · rintro ⟨a,b,c,d,h⟩
    unfold measured at h
    omega
  · intro h
    refine ⟨-J/4,(V/12-(U+2*J)/16)/2,(V/12+(U+2*J)/16)/2,(J+K)/4,?_⟩
    unfold measured
    omega

theorem singleErrors (U V J K : Int) (h : accepts U V J K) :
    (V=0 → J=0 → K=0 → U%32=0) ∧
    (U=0 → J=0 → K=0 → V%24=0) ∧
    (U=0 → V=0 → K=0 → J%16=0) ∧
    (U=0 → V=0 → J=0 → K%4=0) := by
  obtain ⟨a,b,c,d,e⟩ := h
  unfold measured at e
  omega

theorem difference (U V J K u v j k : Int)
    (h : accepts U V J K) (g : accepts u v j k) :
    accepts (U-u) (V-v) (J-j) (K-k) := by
  obtain ⟨a,b,c,d,e⟩ := h
  obtain ⟨l,m,n,o,p⟩ := g
  refine ⟨a-l,b-m,c-n,d-o,?_⟩
  unfold measured at *
  omega

theorem sharp :
    accepts 32 0 0 0 ∧ accepts 0 24 0 0 ∧ accepts 0 0 16 0 ∧ accepts 0 0 0 4 := by
  refine ⟨⟨0,-1,1,0,?_⟩,⟨0,1,1,0,?_⟩,⟨-4,-1,1,4,?_⟩,⟨0,0,0,1,?_⟩⟩ <;>
    unfold measured <;> decide +kernel

theorem caught :
    ¬accepts (-16) 12 (-1) 0 ∧ ¬accepts 14 12 0 0 := by
  simp only [integerCriterion]
  decide +kernel

theorem ambiguous :
    accepts (-16) 12 0 0 ∧ accepts 16 12 0 0 ∧ accepts (-16) (-12) 0 0 := by
  simp only [integerCriterion]
  decide +kernel

theorem facts0 : (((22)+(-38) : Int) = (-16)) ∧
   (((12)+(0) : Int) = (12)) ∧
   (((2)+(-2) : Int) = (0)) ∧
   (((2)+(-2) : Int) = (0)) ∧
   (((36)+(-20) : Int) = (16)) ∧
   (((12)+(0) : Int) = (12)) ∧
   (((0)+(0) : Int) = (0)) ∧
   (((2)+(-2) : Int) = (0)) ∧
   (((38)+(-46) : Int) = (-8)) := by decide +kernel
theorem facts1 : (((2)+(-14) : Int) = (-12)) ∧
   (((0)+(-4) : Int) = (-4)) ∧
   (((7)+(-3) : Int) = (4)) ∧
   (((16)+(-32) : Int) = (-16)) ∧
   (((12)+(0) : Int) = (12)) ∧
   (((1)+(-1) : Int) = (0)) ∧
   (((1)+(-5) : Int) = (-4)) ∧
   (((-8)+(16) : Int) = (8)) ∧
   (((-16) : Int) = (-16)) := by decide +kernel
theorem facts2 : (((16) : Int) = (16)) ∧
   (((-16)+(16) : Int) = (0)) ∧
   (((-12)+(12) : Int) = (0)) ∧
   (((12) : Int) = (12)) ∧
   (((12) : Int) = (12)) ∧
   (((12)+(-12) : Int) = (0)) ∧
   (((-4)+(0) : Int) = (-4)) ∧
   (((0) : Int) = (0)) ∧
   (((0) : Int) = (0)) := by decide +kernel
theorem facts3 : (((0)+(0) : Int) = (0)) ∧
   (((4)+(0) : Int) = (4)) ∧
   (((0) : Int) = (0)) ∧
   (((0) : Int) = (0)) ∧
   (((0)+(4) : Int) = (4)) ∧
   (((1)*(8)+(0)*(0)+(0)*(-8)+(0)*(0)+(-8)*(1) : Int) = (0)) ∧
   (((1)*(-16)+(0)*(0)+(0)*(40)+(0)*(-24)+(16)*(1) : Int) = (0)) ∧
   (((1)*(16)+(0)*(0)+(0)*(8)+(0)*(24)+(-16)*(1) : Int) = (0)) ∧
   (((1)*(0)+(0)*(48)+(0)*(0)+(0)*(0)+(0)*(1) : Int) = (0)) := by decide +kernel
theorem facts4 : (((1)*(8)+(0)*(0)+(1)*(-8)+(0)*(0)+(0)*(2) : Int) = (0)) ∧
   (((1)*(-16)+(0)*(0)+(1)*(40)+(0)*(-24)+(-12)*(2) : Int) = (0)) ∧
   (((1)*(16)+(0)*(0)+(1)*(8)+(0)*(24)+(-12)*(2) : Int) = (0)) ∧
   (((1)*(0)+(0)*(48)+(1)*(0)+(0)*(0)+(0)*(2) : Int) = (0)) ∧
   (((-72)*(8)+(0)*(0)+(0)*(-8)+(48)*(0)+(4)*(144) : Int) = (0)) ∧
   (((-72)*(-16)+(0)*(0)+(0)*(40)+(48)*(-24)+(0)*(144) : Int) = (0)) ∧
   (((-72)*(16)+(0)*(0)+(0)*(8)+(48)*(24)+(0)*(144) : Int) = (0)) ∧
   (((-72)*(0)+(0)*(48)+(0)*(0)+(48)*(0)+(0)*(144) : Int) = (0)) ∧
   (((72)*(8)+(12)*(0)+(0)*(-8)+(-48)*(0)+(-4)*(144) : Int) = (0)) := by decide +kernel
theorem facts5 : (((72)*(-16)+(12)*(0)+(0)*(40)+(-48)*(-24)+(0)*(144) : Int) = (0)) ∧
   (((72)*(16)+(12)*(0)+(0)*(8)+(-48)*(24)+(0)*(144) : Int) = (0)) ∧
   (((72)*(0)+(12)*(48)+(0)*(0)+(-48)*(0)+(-4)*(144) : Int) = (0)) ∧
   (((8)*(0)+(-16)*(-1)+(16)*(1)+(0)*(0) : Int) = (32)) ∧
   (((0)*(0)+(12)*(-1)+(12)*(1)+(0)*(0) : Int) = (0)) ∧
   (((-4)*(0)+(0)*(-1)+(0)*(1)+(0)*(0) : Int) = (0)) ∧
   (((4)*(0)+(0)*(-1)+(0)*(1)+(4)*(0) : Int) = (0)) ∧
   (((8)*(0)+(-16)*(1)+(16)*(1)+(0)*(0) : Int) = (0)) ∧
   (((0)*(0)+(12)*(1)+(12)*(1)+(0)*(0) : Int) = (24)) := by decide +kernel
theorem facts6 : (((-4)*(0)+(0)*(1)+(0)*(1)+(0)*(0) : Int) = (0)) ∧
   (((4)*(0)+(0)*(1)+(0)*(1)+(4)*(0) : Int) = (0)) ∧
   (((8)*(-4)+(-16)*(-1)+(16)*(1)+(0)*(4) : Int) = (0)) ∧
   (((0)*(-4)+(12)*(-1)+(12)*(1)+(0)*(4) : Int) = (0)) ∧
   (((-4)*(-4)+(0)*(-1)+(0)*(1)+(0)*(4) : Int) = (16)) ∧
   (((4)*(-4)+(0)*(-1)+(0)*(1)+(4)*(4) : Int) = (0)) ∧
   (((8)*(0)+(-16)*(0)+(16)*(0)+(0)*(1) : Int) = (0)) ∧
   (((0)*(0)+(12)*(0)+(12)*(0)+(0)*(1) : Int) = (0)) ∧
   (((-4)*(0)+(0)*(0)+(0)*(0)+(0)*(1) : Int) = (0)) := by decide +kernel
theorem facts7 : (((4)*(0)+(0)*(0)+(0)*(0)+(4)*(1) : Int) = (4)) := by decide +kernel
end Reconstruction
#print axioms Reconstruction.unique
#print axioms Reconstruction.existsTable
#print axioms Reconstruction.cancelRight
#print axioms Reconstruction.cancelLeft
#print axioms Reconstruction.recovered
#print axioms Reconstruction.readings
#print axioms Reconstruction.recoverInput
#print axioms Reconstruction.integerCriterion
#print axioms Reconstruction.singleErrors
#print axioms Reconstruction.difference
#print axioms Reconstruction.sharp
#print axioms Reconstruction.caught
#print axioms Reconstruction.ambiguous
#print axioms Reconstruction.facts0
#print axioms Reconstruction.facts1
#print axioms Reconstruction.facts2
#print axioms Reconstruction.facts3
#print axioms Reconstruction.facts4
#print axioms Reconstruction.facts5
#print axioms Reconstruction.facts6
#print axioms Reconstruction.facts7
