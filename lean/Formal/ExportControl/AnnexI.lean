/-
EU dual-use list (Annex I to Regulation (EU) 2021/821 as replaced by Commission Delegated
Regulation (EU) 2026/2288, OJ L of 19.11.2026): language-version divergences.

All 24 language versions are equally authentic. For each divergence confirmed by reading the
texts (see lean-frontiers/export-control/work/readings.md), this file encodes the control
parameter as written in English (EN, which agrees with the other ~20 versions and, for
Wassenaar-derived entries, with the Wassenaar Arrangement 2025 list) and as written in the
divergent version, and proves that a concrete item specification is controlled under one
version and not under the other.

Model.
* A quantity is a rational number in the unit printed in the entry (both versions print the
  same unit unless stated). Unit conversions used in the file are exact rationals.
* `Cmp` is the comparison phrase ("exceeding" = gt, "equal to or exceeding" = ge, ...).
* Each theorem is about the encoded reading of the text, not about how a court or licensing
  authority would decide.  Criteria of an entry other than the divergent one are taken as met
  (they are identical in both versions); this is stated per theorem as a hypothesis-free
  "criterion" statement.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Field.Rat

namespace ExportControl

/-! ## Comparison relations -/

/-- The four comparison phrases used in Annex I. -/
inductive Cmp
  | gt  -- "exceeding", "more than", "greater than", "above"
  | ge  -- "equal to or exceeding", "or more", "at least"
  | lt  -- "less than", "below", "under"
  | le  -- "equal to or less than", "or less", "not exceeding"
  deriving DecidableEq, Repr

/-- `Cmp.holds c x b` : the value `x` satisfies "c b". -/
def Cmp.holds : Cmp → ℚ → ℚ → Prop
  | .gt, x, b => b < x
  | .ge, x, b => b ≤ x
  | .lt, x, b => x < b
  | .le, x, b => x ≤ b

instance (c : Cmp) (x b : ℚ) : Decidable (c.holds x b) := by
  cases c <;> simp only [Cmp.holds] <;> infer_instance

/-- A one-sided numeric threshold. -/
structure Threshold where
  cmp : Cmp
  bound : ℚ

def Threshold.sat (t : Threshold) (x : ℚ) : Prop := t.cmp.holds x t.bound

instance (t : Threshold) (x : ℚ) : Decidable (t.sat x) := by
  unfold Threshold.sat; infer_instance

def Cmp.up : Cmp → Bool
  | .gt => true | .ge => true | .lt => false | .le => false

/-! ## General separation lemmas -/

/-- Opposite directions with the same bound: the value `b + 1` (or `b - 1`) separates them. -/
theorem flip_separates (c d : Cmp) (b : ℚ) (h : c.up ≠ d.up) :
    ∃ x, c.holds x b ∧ ¬ d.holds x b := by
  have hu : b < b + 1 := by linarith
  have hd : b - 1 < b := by linarith
  cases c <;> cases d <;> simp [Cmp.up] at h
  · exact ⟨b + 1, by simp only [Cmp.holds]; exact ⟨hu, not_lt.mpr hu.le⟩⟩
  · exact ⟨b + 1, by simp only [Cmp.holds]; exact ⟨hu, not_le.mpr hu⟩⟩
  · exact ⟨b + 1, by simp only [Cmp.holds]; exact ⟨hu.le, not_lt.mpr hu.le⟩⟩
  · exact ⟨b + 1, by simp only [Cmp.holds]; exact ⟨hu.le, not_le.mpr hu⟩⟩
  · exact ⟨b - 1, by simp only [Cmp.holds]; exact ⟨hd, not_lt.mpr hd.le⟩⟩
  · exact ⟨b - 1, by simp only [Cmp.holds]; exact ⟨hd, not_le.mpr hd⟩⟩
  · exact ⟨b - 1, by simp only [Cmp.holds]; exact ⟨hd.le, not_lt.mpr hd.le⟩⟩
  · exact ⟨b - 1, by simp only [Cmp.holds]; exact ⟨hd.le, not_le.mpr hd⟩⟩

/-- Strict and non-strict versions of the same bound differ exactly at the bound. -/
theorem ge_gt_differ_at_bound (b : ℚ) : Cmp.ge.holds b b ∧ ¬ Cmp.gt.holds b b := by
  simp [Cmp.holds]

theorem le_lt_differ_at_bound (b : ℚ) : Cmp.le.holds b b ∧ ¬ Cmp.lt.holds b b := by
  simp [Cmp.holds]

/-- Same comparison, different bounds: any value strictly between them separates. -/
theorem bound_separates_lt (b₁ b₂ x : ℚ) (h₁ : b₁ ≤ x) (h₂ : x < b₂) :
    Cmp.lt.holds x b₂ ∧ ¬ Cmp.lt.holds x b₁ := by
  simp only [Cmp.holds]; constructor <;> [exact h₂; exact not_lt.mpr h₁]

/-! ## Per-finding witnesses

Naming: `<entry>_<lang>`; `EN` is the reference reading. -/

/-! ### C1-C3. 2B510.b.2 (additive manufacturing), NL/EL/SL, text in force since 20.11.2026.
EN "b. A process environment of any of the following: 1. Inert gas; or 2. Vacuum (equal to or
less than 100 Pa)". NL "gelijk aan of groter dan 100 Pa", EL "ίσου με μεγαλύτερου από 100 Pa",
SL "100 Pa ali več": equal to or greater than 100 Pa. The 2026/1405 correction of exactly this
error (in force 21.9.2026) was undone by 2026/2288. -/

def env2B510 (cmp : Cmp) (inertGas : Bool) (pressurePa : ℚ) : Prop :=
  inertGas = true ∨ cmp.holds pressurePa 100

instance (c : Cmp) (g : Bool) (p : ℚ) : Decidable (env2B510 c g p) := by
  unfold env2B510; infer_instance

def env2B510_EN := env2B510 .le
def env2B510_NL := env2B510 .ge   -- also EL, SL

/-- A vacuum chamber at 10 Pa (no inert gas): criterion b met in EN, not in NL/EL/SL. -/
theorem «2B510_vacuum_10Pa» : env2B510_EN false 10 ∧ ¬ env2B510_NL false 10 := by
  simp [env2B510_EN, env2B510_NL, env2B510, Cmp.holds]; norm_num

/-- An open-air process at atmospheric pressure (101 325 Pa, no inert gas): criterion b met in
NL/EL/SL, not in EN. -/
theorem «2B510_atmosphere» : env2B510_NL false 101325 ∧ ¬ env2B510_EN false 101325 := by
  simp [env2B510_EN, env2B510_NL, env2B510, Cmp.holds]; norm_num

/-- Apart from inert-gas processes, the two readings agree only at exactly 100 Pa. -/
theorem «2B510_agree_iff» (p : ℚ) : (env2B510_EN false p ↔ env2B510_NL false p) ↔ p = 100 := by
  simp only [env2B510_EN, env2B510_NL, env2B510, Cmp.holds]
  constructor
  · intro h
    by_cases hp : p ≤ 100
    · have := h.1 (Or.inr hp); simp at this; linarith
    · push Not at hp
      have := h.2 (Or.inr hp.le); simp at this; linarith
  · intro h; subst h; simp

/-! ### Number substitutions -/

/-- N1. 0B001.c.4 (BG, new in 2026/2288): rotary shaft seals "designed for a buffer gas
in-leakage rate of less than 1 000 cm³/min" (BG "по-малък от 1 сm³/min"). -/
def seal0B001c4 (bound rate : ℚ) : Prop := rate < bound
theorem «0B001c4_BG» : seal0B001c4 1000 500 ∧ ¬ seal0B001c4 1 500 := by
  unfold seal0B001c4; norm_num

/-- N2. 1C001.b (BG, new in 2026/2288): "wavelength exceeding 810 nm but less than 2 000 nm"
(BG "... по-малка от 2 nm"). The BG wavelength range is empty. -/
def band1C001b (upper lam : ℚ) : Prop := 810 < lam ∧ lam < upper
theorem «1C001b_BG_witness» : band1C001b 2000 1064 ∧ ¬ band1C001b 2 1064 := by
  unfold band1C001b; norm_num
theorem «1C001b_BG_empty» (lam : ℚ) : ¬ band1C001b 2 lam := by
  unfold band1C001b; intro ⟨h1, h2⟩; linarith

/-- N3. 8E002.c.4.b (BG, new in 2026/2288): "full load displacement exceeding 1 500 tonnes"
(BG "над 500 t"). A 1 000 t fast vessel design. -/
def hull8E002 (bound disp : ℚ) : Prop := bound < disp
theorem «8E002c4b_BG» : hull8E002 500 1000 ∧ ¬ hull8E002 1500 1000 := by
  unfold hull8E002; norm_num

/-- N4. 2B201.b.1 (CS, new in 2026/2288): grinding machines, positioning accuracy "equal to or
less (better) than 4 μm" (CS "6 μm"). A 5 μm machine. -/
def acc2B201b1 (bound acc : ℚ) : Prop := acc ≤ bound
theorem «2B201b1_CS» : acc2B201b1 6 5 ∧ ¬ acc2B201b1 4 5 := by
  unfold acc2B201b1; norm_num

/-- N5. 5A002 Note 2.g (CS; the US CCL also says 16): RAN equipment "supporting 32 or fewer
concurrent users" is excluded. Equipment for 24 users: excluded (not controlled) in EN,
not excluded in CS. -/
def excl5A002g (maxUsers users : ℕ) : Prop := users ≤ maxUsers
theorem «5A002_note2g_CS» : excl5A002g 32 24 ∧ ¬ excl5A002g 16 24 := by
  unfold excl5A002g; decide

/-- N6. 3C507.b / 3C508.b / 3C509.b (ES): germanium "having an isotopic impurity less than
0,08 % of germanium isotopes other than germanium-70, -72, -74, or -76"; ES lists
"germanio-70, germanio-72, germanio72 o germanio-76" (Ge-74 missing).
Composition in mole fractions of (70, 72, 73, 74, 76). -/
structure GeComp where
  g70 : ℚ
  g72 : ℚ
  g73 : ℚ
  g74 : ℚ
  g76 : ℚ

def impurityEN (c : GeComp) : ℚ := c.g73
def impurityES (c : GeComp) : ℚ := c.g73 + c.g74
def ge3C507b (imp : GeComp → ℚ) (c : GeComp) : Prop := imp c < 8 / 10000

/-- 50 % Ge-72, 49,99 % Ge-74, 0,01 % Ge-73 (a Ge-73-depleted spin-free layer). -/
def mixGe : GeComp := ⟨0, 1 / 2, 1 / 10000, 4999 / 10000, 0⟩
theorem «3C507b_ES» : ge3C507b impurityEN mixGe ∧ ¬ ge3C507b impurityES mixGe := by
  simp only [ge3C507b, impurityEN, impurityES, mixGe]; norm_num

/-- N7. 1C350 Note 3 (LV, new in 2026/2288): mixtures of the listed chemicals at ≤ 30 % are
excluded. LV omits .9 (thionyl chloride) and .51 (sulphur monochloride). -/
def note3EN : List ℕ := [2, 6, 7, 8, 9, 10, 14, 15, 16, 19, 20, 24, 25, 30, 37, 38, 39, 40, 41,
  42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 58, 59, 60, 61, 62, 64, 66, 67, 68, 69, 70, 71,
  72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90]
def note3LV : List ℕ := note3EN.filter (fun k => k ≠ 9 ∧ k ≠ 51)
/-- Excluded by Note 3: chemical `k` at weight percentage `w`. -/
def excl1C350 (list : List ℕ) (k : ℕ) (w : ℕ) : Prop := k ∈ list ∧ w ≤ 30
instance (l : List ℕ) (k w : ℕ) : Decidable (excl1C350 l k w) := by
  unfold excl1C350; infer_instance
/-- A 20 % thionyl-chloride mixture: excluded in EN, controlled in LV. -/
theorem «1C350_note3_LV» : excl1C350 note3EN 9 20 ∧ ¬ excl1C350 note3LV 9 20 := by decide
theorem «1C350_note3_LV_count» : note3EN.length = 62 ∧ note3LV.length = 60 := by decide

/-- N8. 1C107.a.1 (BG, new in 2026/2288) drops "Cylinders having a diameter of 120 mm or
greater and a length of 50 mm or greater". Under the containment reading of "can be machined
to", the omission is inert: any stock that yields such a cylinder also yields the tube of
1C107.a.2 (inner diameter 65 mm, wall 25 mm, so outer diameter 115 mm, length 50 mm). -/
def cylFits (D L : ℚ) : Prop := 120 ≤ D ∧ 50 ≤ L
def tubeFits (D L : ℚ) : Prop := 65 + 2 * 25 ≤ D ∧ 50 ≤ L
theorem «1C107a1_BG_inert» (D L : ℚ) (h : cylFits D L) : tubeFits D L := by
  unfold cylFits tubeFits at *; constructor <;> linarith [h.1, h.2]

/-! ### Comparator-direction flips (pre-existing unless stated)
Each line: entry, language, EN threshold, divergent threshold, witness value. -/

structure Flip where
  en : Threshold
  other : Threshold
  witness : ℚ

def Flip.separates (f : Flip) : Prop := (f.en.sat f.witness ∧ ¬ f.other.sat f.witness) ∨
  (f.other.sat f.witness ∧ ¬ f.en.sat f.witness)

instance (f : Flip) : Decidable f.separates := by unfold Flip.separates; infer_instance

/-- C4. 1C001.c (DA): sheet resistivity "less than 100 ohms/square"; DA "på mere end". -/
def f1C001c_DA : Flip := ⟨⟨.lt, 100⟩, ⟨.gt, 100⟩, 50⟩
/-- C5. 1C003.a (EL): thickness "0,05 mm or less"; EL "0,05 mm και άνω" (and above). -/
def f1C003a_EL : Flip := ⟨⟨.le, 5 / 100⟩, ⟨.ge, 5 / 100⟩, 2 / 100⟩
/-- C6. 2B230.b (ET): seals of nickel alloy "with more than 60 % nickel"; ET "kuni 60 %". -/
def f2B230b_ET : Flip := ⟨⟨.gt, 60⟩, ⟨.le, 60⟩, 70⟩
/-- C7. 5A001.a.4 (GA): "designed to operate above 397 K"; GA "faoi bhun 397 K" (below). -/
def f5A001a4_GA : Flip := ⟨⟨.gt, 397⟩, ⟨.lt, 397⟩, 423⟩
/-- C8. 6A004.c.1 (SK): mirrors "lightweighted to less than 20 % equivalent density";
SK "viac ako 20 %". -/
def f6A004c1_SK : Flip := ⟨⟨.lt, 20⟩, ⟨.gt, 20⟩, 15⟩
/-- C9. 6A005.d.1.a.1 (DA): "wavelength equal to or less than 1 570 nm"; DA "mindst". -/
def f6A005_1570_DA : Flip := ⟨⟨.le, 1570⟩, ⟨.ge, 1570⟩, 1064⟩
/-- C10. 1B001.b Technical Note (NL): tape-laying machines lay bands "greater than 25,4 mm"
wide; NL "ten hoogste 25,4 mm" (at most). Witness: a 100 mm band. -/
def f1B001b_NL : Flip := ⟨⟨.gt, 254 / 10⟩, ⟨.le, 254 / 10⟩, 100⟩
/-- C11. 6A005.a.10 (MT): "output wavelength exceeding 2 100 nm"; MT "inqas minn" (less). -/
def f6A005a10_MT : Flip := ⟨⟨.gt, 2100⟩, ⟨.lt, 2100⟩, 1064⟩
/-- C12. 1C010.c Note d (SK): decontrol of ceramic fibres with melting point "lower than
2 043 K"; SK "nad 2 043 K" (above). -/
def f1C010c_SK : Flip := ⟨⟨.lt, 2043⟩, ⟨.gt, 2043⟩, 1900⟩
/-- C13. 6A001.a.1.a.2.b.3.a (SK): "operating frequency below 350 kHz"; SK "nad" (above). -/
def f6A001_350_SK : Flip := ⟨⟨.lt, 350⟩, ⟨.gt, 350⟩, 100⟩
/-- C14. 6A001.a.2.g.4 (SK): "operating frequency below 20 kHz"; SK "nad 20 kHz". -/
def f6A001_20_SK : Flip := ⟨⟨.lt, 20⟩, ⟨.gt, 20⟩, 5⟩
/-- C15. 6A001.a.1.c.1 (FI): "operating at frequencies below 10 kHz"; FI "yli 10 kHz". -/
def f6A001_10_FI : Flip := ⟨⟨.lt, 10⟩, ⟨.gt, 10⟩, 5⟩
/-- C16-C17. 6A004.f.1 (HR, MT): "frame rates equal to or more than 1 kHz"; HR/MT "or less". -/
def f6A004f1_HR : Flip := ⟨⟨.ge, 1⟩, ⟨.le, 1⟩, 5⟩
/-- C18. 6A005.a.1 (GA): "output power exceeding 1 W"; GA "ar lú í ná 1 W" (less). -/
def f6A005a1_GA : Flip := ⟨⟨.gt, 1⟩, ⟨.lt, 1⟩, 5⟩
/-- C19-C20. 6A005.d.1.d.3.b (DA, MT): "average or CW output power greater than 10 W";
DA "mindre end", MT "inqas minn". -/
def f6A005_10W_DA : Flip := ⟨⟨.gt, 10⟩, ⟨.lt, 10⟩, 20⟩
/-- C21. 6A008.k.2 Note b (GA): "compressed pulse width of greater than 30 ns"; GA "less". -/
def f6A008k_GA : Flip := ⟨⟨.gt, 30⟩, ⟨.lt, 30⟩, 50⟩
/-- C22. 6A005.c.1 Note 1 (ET): '"peak power" less than 20 W'; ET "üle 20 W" (above). -/
def f6A005c_ET : Flip := ⟨⟨.lt, 20⟩, ⟨.gt, 20⟩, 10⟩

def allFlips : List Flip := [f1C001c_DA, f1C003a_EL, f2B230b_ET, f5A001a4_GA, f6A004c1_SK,
  f6A005_1570_DA, f1B001b_NL, f6A005a10_MT, f1C010c_SK, f6A001_350_SK, f6A001_20_SK,
  f6A001_10_FI, f6A004f1_HR, f6A005a1_GA, f6A005_10W_DA, f6A008k_GA, f6A005c_ET]

/-- Every listed comparator flip is witnessed by its concrete value. -/
theorem all_flips_separate : ∀ f ∈ allFlips, f.separates := by
  intro f hf
  simp only [allFlips, List.mem_cons, List.not_mem_nil, or_false] at hf
  rcases hf with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl |
    rfl | rfl | rfl | rfl <;>
  · simp only [Flip.separates, Threshold.sat, Cmp.holds, f1C001c_DA, f1C003a_EL, f2B230b_ET,
      f5A001a4_GA, f6A004c1_SK, f6A005_1570_DA, f1B001b_NL, f6A005a10_MT, f1C010c_SK,
      f6A001_350_SK, f6A001_20_SK, f6A001_10_FI, f6A004f1_HR, f6A005a1_GA, f6A005_10W_DA,
      f6A008k_GA, f6A005c_ET]
    norm_num

theorem all_flips_count : allFlips.length = 17 := rfl

/-- C23. 9B106.a.1.b (CS): environmental chambers covering a "temperature range from below
223 K to above 398 K"; CS "od 223 K do 398 K". A chamber whose range is exactly 223-398 K. -/
def range9B106_EN (lo hi : ℚ) : Prop := lo < 223 ∧ 398 < hi
def range9B106_CS (lo hi : ℚ) : Prop := lo ≤ 223 ∧ 398 ≤ hi
theorem «9B106_CS» : range9B106_CS 223 398 ∧ ¬ range9B106_EN 223 398 := by
  unfold range9B106_CS range9B106_EN; norm_num

/-! ### Misattached exclusion notes (cross-references)
A note "X does not control Y" attached in one version to the wrong entry Z leaves Y
controlled under X in that version (the note has no effect on Z if Z cannot cover Y). -/

/-- Generic model: item caught by entry X; note excludes it from the entry it names. -/
def controlledUnderX (noteNamesX : Bool) (meetsX meetsNote : Bool) : Bool :=
  meetsX && !(noteNamesX && meetsNote)

/-- R1 (PL 4D004 note names 4A004), R2 (GA 6A005 Note 5 names 6A001), R3-R4 (IT, LT 7D004
note names 7E004), R5-R6 (ET, GA 7E004.b note names 7D004.b), R15 (GA 6A005.b.2.b note names
6A005.a.2), R16-R17 (FR, SL 2B201.a note names 2B201.b): an item meeting X and the note is
not controlled in EN and controlled in the divergent version. -/
theorem misattached_note :
    controlledUnderX true true true = false ∧ controlledUnderX false true true = true := by
  decide

/-- R16-R17 concretely: 5-axis contouring milling machine, X travel 3 m, overall x-axis
positioning accuracy 40 μm (worse than 30 μm). -/
def note2B201a (xTravel_m accuracy_um : ℚ) : Prop := 2 < xTravel_m ∧ 30 < accuracy_um
theorem «2B201a_note_FR_SL» : note2B201a 3 40 := by unfold note2B201a; norm_num

/-! ### Strictness (boundary) divergences: examples -/

/-- "Space-qualified" (Part I): EN "altitudes greater than 100 km"; ES "100 km o más",
HU "100 km-es vagy nagyobb". A design qualified for exactly 100 km. -/
theorem space_qualified_ES_HU : Cmp.ge.holds 100 100 ∧ ¬ Cmp.gt.holds 100 100 :=
  ge_gt_differ_at_bound 100

/-- 1C111.a.2.b: boron powder "85 % or more" (EN) vs NL "meer dan 85". Exactly 85 %. -/
theorem «1C111_NL» : Cmp.ge.holds 85 85 ∧ ¬ Cmp.gt.holds 85 85 := ge_gt_differ_at_bound 85

/-- 1C118.a.2: titanium "greater than 0,10 %" (EN) vs DA "mindst 0,10" (at least). -/
theorem «1C118_DA» : Cmp.ge.holds (1 / 10) (1 / 10) ∧ ¬ Cmp.gt.holds (1 / 10) (1 / 10) :=
  ge_gt_differ_at_bound _

end ExportControl
