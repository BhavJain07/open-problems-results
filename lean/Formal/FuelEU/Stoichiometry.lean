/-
# FuelEU Annex II (and MRV Annex I, IMO LCA Appendix 2): CO2 factors against stoichiometry

For a compound CₐHₕOₒNₙ burnt completely, the CO2 yield per gram of fuel is
  Cf = a · M(CO2) / M(compound),  with M(CO2) = M(C) + 2·M(O).

Atomic weights are the IUPAC/CIAAW conventional values C 12.011, H 1.008, O 15.999, N 14.007.
The CIAAW intervals are H ∈ [1.00784, 1.00811] and C ∈ [12.0096, 12.0116]. The table prints Cf
to 3 decimals, so a table value `t` is "stoichiometric at the stated precision" iff
|t − Cf| ≤ 0.0005.

Results:
* methanol 1.375, ethanol 1.913, propane 3.000, butane 3.030: each differs from the
  pure-compound value by more than half a unit in the last place. 1.375 = 44/32,
  1.913 ≈ 88/46 and 3.000 = 132/44 are integer-atomic-mass values.
* convention-free: no choice of atomic weights with H/C inside the CIAAW interval makes the
  propane and butane rows stoichiometric together. Integer masses (H/C = 1/12) do not either.
* methane mixed with any non-hydrocarbon diluent (CO2, N2, O2, H2, H2O) has Cf ≤ 2.7432,
  below the 2.750 used for bio-LNG and e-LNG.
* ammonia: the Annex II fallback "N/A → highest default value of the fuel class in the same
  column" gives Cf_CH4 = 0.00005 g/g, which violates carbon conservation for a carbon-free fuel.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Field.Rat

namespace FuelEU.Stoich

/-- Conventional atomic weights. -/
def mC : ℚ := 12011 / 1000
def mH : ℚ := 1008 / 1000
def mO : ℚ := 15999 / 1000
def mN : ℚ := 14007 / 1000
def mCO2 : ℚ := mC + 2 * mO

/-- CO2 yield [gCO2/g] of CₐHₕOₒNₙ. -/
def cf (a h o n : ℕ) : ℚ := a * mCO2 / (a * mC + h * mH + o * mO + n * mN)

def halfUlp : ℚ := 1 / 2000

theorem cf_methanol : cf 1 4 1 0 = 44009 / 32042 := by norm_num [cf, mCO2, mC, mH, mO, mN]
theorem cf_ethanol : cf 2 6 1 0 = 88018 / 46069 := by norm_num [cf, mCO2, mC, mH, mO, mN]
theorem cf_propane : cf 3 8 0 0 = 44009 / 14699 := by norm_num [cf, mCO2, mC, mH, mO, mN]
theorem cf_butane : cf 4 10 0 0 = 44009 / 14531 := by norm_num [cf, mCO2, mC, mH, mO, mN]
theorem cf_methane : cf 1 4 0 0 = 44009 / 16043 := by norm_num [cf, mCO2, mC, mH, mO, mN]
theorem cf_ethane : cf 2 6 0 0 = 44009 / 15035 := by norm_num [cf, mCO2, mC, mH, mO, mN]

/-- Annex II methanol rows (fossil, bio-, e-methanol): 1.375 ≠ CH3OH beyond rounding. -/
theorem methanol_off : halfUlp < 1375 / 1000 - cf 1 4 1 0 := by
  rw [cf_methanol]; norm_num [halfUlp]
/-- Ethanol row: 1.913 ≠ C2H5OH beyond rounding. -/
theorem ethanol_off : halfUlp < 1913 / 1000 - cf 2 6 1 0 := by
  rw [cf_ethanol]; norm_num [halfUlp]
/-- LPG propane: 3.000 ≠ C3H8 beyond rounding. -/
theorem propane_off : halfUlp < 3 - cf 3 8 0 0 := by
  rw [cf_propane]; norm_num [halfUlp]
/-- LPG butane: 3.030 ≠ C4H10 beyond rounding. -/
theorem butane_off : halfUlp < 3030 / 1000 - cf 4 10 0 0 := by
  rw [cf_butane]; norm_num [halfUlp]
/-- Bio-LNG / e-LNG: 2.750 ≠ CH4 beyond rounding. -/
theorem methane_off : halfUlp < 2750 / 1000 - cf 1 4 0 0 := by
  rw [cf_methane]; norm_num [halfUlp]
/-- COM(2026) 620's new ethane row, 2.927, *is* stoichiometric with IUPAC masses: the proposed
table mixes conventions (methane/methanol rows match integer masses instead). -/
theorem ethane_ok : |2927 / 1000 - cf 2 6 0 0| ≤ halfUlp := by
  rw [cf_ethane, abs_le]; constructor <;> norm_num [halfUlp]

/-- The integer-mass convention (C=12, H=1, O=16) explains 1.375, 3.000 and 2.750 exactly but
not butane: 4·44/58 = 3.0345 is more than half an ulp from 3.030. -/
theorem butane_integer_off : halfUlp < 4 * 44 / 58 - 3030 / 1000 := by norm_num [halfUlp]

/-- **Convention-free inconsistency.** Let r = M(H)/M(C) and q = M(CO2)/M(C) (any positive
reals). Propane's Cf is 3q/(3+8r), butane's 4q/(4+10r). If both round to the printed values
3.000 and 3.030, then r ≤ 372/5069 < 0.0734. The CIAAW interval gives r ≥ 1.00784/12.0116 >
0.0839, and integer masses give r = 1/12. So the two LPG rows cannot both be stoichiometric
for any admissible atomic weights. -/
theorem lpg_rows_inconsistent (q r : ℚ) (_hr : 0 < r)
    (hp1 : (29995 / 10000) * (3 + 8 * r) ≤ 3 * q)
    (hb2 : 4 * q ≤ (30305 / 10000) * (4 + 10 * r)) :
    r ≤ 372 / 5069 := by
  nlinarith

theorem ciaaw_ratio_lower : (372 : ℚ) / 5069 < (100784 / 100000) / (120116 / 10000) := by
  norm_num

theorem lpg_rows_no_admissible_weights (q r : ℚ)
    (hr : (100784 / 100000) / (120116 / 10000) ≤ r)
    (hp1 : (29995 / 10000) * (3 + 8 * r) ≤ 3 * q)
    (hb2 : 4 * q ≤ (30305 / 10000) * (4 + 10 * r)) : False := by
  have h0 : 0 < r := lt_of_lt_of_le (by norm_num) hr
  have := lpg_rows_inconsistent q r h0 hp1 hb2
  linarith [ciaaw_ratio_lower]

theorem lpg_rows_not_integer_masses :
    ¬ ((29995 / 10000 : ℚ) * (3 + 8 * (1 / 12)) ≤ 3 * (44 / 12) ∧
       4 * (44 / 12 : ℚ) ≤ (30305 / 10000) * (4 + 10 * (1 / 12))) := by
  norm_num

/-- **Methane with non-hydrocarbon diluents.** Mass fractions w (CH4), c (CO2, counted
1 gCO2/g), and d (N2, O2, H2, H2O: no carbon), summing to 1. The mixture's Cf is
w·Cf(CH4) + c·1 ≤ Cf(CH4) < 2.7495. So 2.750 cannot be a bio-methane or e-methane value
unless heavier hydrocarbons are present. -/
theorem methane_mixture_bound (w c d : ℚ) (_hw : 0 ≤ w) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (hs : w + c + d = 1) :
    w * cf 1 4 0 0 + c * 1 < 27495 / 10000 := by
  rw [cf_methane]
  nlinarith

/-! ### Ammonia and the Annex II "TBM/N/A" fallback -/

/-- A cell of the Annex II table. -/
inductive Cell
  | val (x : ℚ)
  | tbm
  | na
  | dash
  deriving DecidableEq

def Cell.num? : Cell → Option ℚ
  | .val x => some x
  | _ => none

/-- Highest numeric default in a column (for one fuel class). -/
def colMax : List Cell → ℚ
  | [] => 0
  | c :: cs => max ((c.num?).getD 0) (colMax cs)

/-- Annex II: "Where a cell indicates either TBM or N/A ... the highest default value of the
fuel class in the same column shall be used." -/
def resolve (column : List Cell) : Cell → ℚ
  | .val x => x
  | .tbm => colMax column
  | .na => colMax column
  | .dash => 0

/-- Column 7 (Cf CH4) of the *Fossil* class, English text: HFO, LFO, MDO/MGO, LNG, LPG, H2 (FC),
H2 (ICE), NH3 (FC), NH3 (ICE), methanol. -/
def fossilCH4_EN : List Cell :=
  [.val (5 / 100000), .val (5 / 100000), .val (5 / 100000), .val 0, .tbm, .val 0, .val 0,
   .na, .na, .tbm]

/-- The English (and MRV) text: ammonia's CH4 factor resolves to 0.00005 gCH4/g. -/
theorem nh3_ch4_EN : resolve fossilCH4_EN .na = 5 / 100000 := by
  simp [resolve, fossilCH4_EN, colMax, Cell.num?]; norm_num

/-- The Lithuanian text prints 0 in the same cells. -/
theorem nh3_ch4_LT : resolve fossilCH4_EN (.val 0) = 0 := rfl

/-- Carbon conservation: emitted CH4 carries M(C)/M(CH4) g carbon per g CH4. Ammonia (NH3)
contains no carbon, so any positive CH4 factor emits more carbon than the fuel holds. -/
def carbonPerGramFuel (a h o n : ℕ) : ℚ := a * mC / (a * mC + h * mH + o * mO + n * mN)

theorem nh3_carbon_free : carbonPerGramFuel 0 3 0 1 = 0 := by simp [carbonPerGramFuel]

theorem nh3_fallback_violates_carbon_balance :
    carbonPerGramFuel 0 3 0 1 < (mC / (mC + 4 * mH)) * resolve fossilCH4_EN .na := by
  rw [nh3_ch4_EN, nh3_carbon_free]; norm_num [mC, mH]

end FuelEU.Stoich
