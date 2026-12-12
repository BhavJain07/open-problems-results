/-
# FuelEU Annex I/II tables: language versions, cross-regulation values, wind table gaps

Data come from:
* the Official Journal XHTML (Cellar) of Reg. (EU) 2023/1805, all 24 language versions;
* Delegated Reg. (EU) 2023/2776 (MRV/ETS Annex I);
* IMO resolution MEPC.391(81), 2024 LCA Guidelines, Appendix 2.

See lean-frontiers/fueleu/RESULT.md.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

namespace FuelEU.Tables

/-! Self-contained copy of the Annex II cell model from `Stoichiometry.lean` (so this file can
be checked on its own with `lake env lean`). -/
inductive Cell
  | val (x : ℚ)
  | tbm
  | na
  | dash
  deriving DecidableEq

def Cell.num? : Cell → Option ℚ
  | .val x => some x
  | _ => none

def colMax : List Cell → ℚ
  | [] => 0
  | c :: cs => max ((c.num?).getD 0) (colMax cs)

/-- Annex II fallback: TBM / N/A → highest default of the fuel class in the same column. -/
def resolve (column : List Cell) : Cell → ℚ
  | .val x => x
  | .tbm => colMax column
  | .na => colMax column
  | .dash => 0

/-- Column 7 (Cf CH4) of the Fossil class, English text. -/
def fossilCH4_EN : List Cell :=
  [.val (5 / 100000), .val (5 / 100000), .val (5 / 100000), .val 0, .tbm, .val 0, .val 0,
   .na, .na, .tbm]

theorem nh3_ch4_EN : resolve fossilCH4_EN .na = 5 / 100000 := by
  simp [resolve, fossilCH4_EN, colMax, Cell.num?]; norm_num

theorem nh3_ch4_LT : resolve fossilCH4_EN (.val 0) = 0 := rfl

/-! ## Language versions: the NH3 (natural gas) row of Annex II, columns 4, 7 and 9 -/

/-- WtT [gCO2eq/MJ] of NH3 (natural gas): EN and 22 other versions print 121. The Dutch
version prints only "," (the number is missing). -/
def nh3WtT_EN : Option ℚ := some 121
def nh3WtT_NL : Option ℚ := none

theorem nh3WtT_NL_missing : nh3WtT_EN ≠ nh3WtT_NL := by decide

/-- Column 7 (Cf CH4) of NH3, fuel cells and ICE. EN: N/A; LT: 0. -/
def nh3CH4_EN : Cell := .na
def nh3CH4_LT : Cell := .val 0
/-- Column 9 (Cslip). EN: N/A; LT: TBM. -/
def nh3Slip_EN : Cell := .na
def nh3Slip_LT : Cell := .tbm

/-- The legal CH4 factor differs between the versions: 0.00005 (EN, via the fallback)
against 0 (LT). Only the Lithuanian value respects carbon conservation. -/
theorem nh3_ch4_versions_differ :
    resolve fossilCH4_EN nh3CH4_EN ≠ resolve fossilCH4_EN nh3CH4_LT := by
  rw [nh3CH4_EN, nh3_ch4_EN, nh3CH4_LT, nh3_ch4_LT]; norm_num

theorem nh3_slip_versions_differ : nh3Slip_EN ≠ nh3Slip_LT := by decide

/-! ## Same physical fuel, different numbers across instruments -/

/-- GWP100 of CH4 and N2O:
* FuelEU (RED Annex V C(4), AR4): 25, 298;
* MRV/ETS (Del. Reg. 2020/1044, AR5): 28, 265;
* IMO LCA 2024 (AR5): 28, 265. -/
def gwpCH4_FuelEU : ℚ := 25
def gwpCH4_MRV : ℚ := 28
def gwpN2O_FuelEU : ℚ := 298
def gwpN2O_MRV : ℚ := 265

/-- One gram of LNG burnt in an LNG Otto medium-speed engine: slipped CH4 in gCO2eq.
* FuelEU: 3.1 % × 25 = 0.775.
* MRV/ETS: 3.1 % × 28 = 0.868.
* IMO LCA: 3.5 % × 28 = 0.98.
These are three different numbers for the same gram. -/
def slipFuelEU : ℚ := 31 / 1000 * gwpCH4_FuelEU
def slipMRV : ℚ := 31 / 1000 * gwpCH4_MRV
def slipIMO : ℚ := 35 / 1000 * 28

theorem slip_three_values :
    slipFuelEU = 775 / 1000 ∧ slipMRV = 868 / 1000 ∧ slipIMO = 98 / 100 ∧
    slipFuelEU < slipMRV ∧ slipMRV < slipIMO := by
  norm_num [slipFuelEU, slipMRV, slipIMO, gwpCH4_FuelEU, gwpCH4_MRV]

/-- Energy of one tonne of VLSFO [MJ]:
* FuelEU Annex IV (penalty): 41 000;
* FuelEU Annex II, HFO row RME–RMK, which covers RMG VLSFO: 40 500;
* IMO LCA, HFO(VLSFO): 40 200. -/
def vlsfo_AnnexIV : ℚ := 41000
def vlsfo_AnnexII : ℚ := 405 / 10000 * 1000000
def vlsfo_IMO : ℚ := 402 / 10000 * 1000000

theorem vlsfo_three_values :
    vlsfo_AnnexII = 40500 ∧ vlsfo_IMO = 40200 ∧
    vlsfo_IMO < vlsfo_AnnexII ∧ vlsfo_AnnexII < vlsfo_AnnexIV := by
  norm_num [vlsfo_AnnexII, vlsfo_IMO, vlsfo_AnnexIV]

/-- Same molecule, two LCVs [MJ/g] inside Annex II:
* CH4: LNG and e-LNG 0.0491; bio-LNG 0.050 (RED Annex III, "biogas ... 50 MJ/kg").
* CH3OH: fossil and e-methanol 0.0199; bio-methanol 0.020 (RED Annex III). -/
theorem same_molecule_two_lcv :
    (491 / 10000 : ℚ) ≠ 50 / 1000 ∧ (199 / 10000 : ℚ) ≠ 20 / 1000 := by norm_num

/-! ## The wind reward table (Annex I) -/

/-- The Annex I table lists only three points: (0.05, 0.99), (0.1, 0.97), (≥ 0.15, 0.95).
Read literally, it is a partial function. -/
def fwindLiteral (r : ℚ) : Option ℚ :=
  if r = 5 / 100 then some (99 / 100)
  else if r = 1 / 10 then some (97 / 100)
  else if 15 / 100 ≤ r then some (95 / 100)
  else none

/-- ESSF working-draft reading: a step function, 1 below 0.05. -/
def fwindStep (r : ℚ) : ℚ :=
  if r < 5 / 100 then 1 else if r < 1 / 10 then 99 / 100 else if r < 15 / 100 then 97 / 100
  else 95 / 100

/-- Piecewise-linear interpolation, a natural alternative reading. -/
def fwindLinear (r : ℚ) : ℚ :=
  if r < 5 / 100 then 1
  else if r < 1 / 10 then 99 / 100 - (r - 5 / 100) * (2 / 100) / (5 / 100)
  else if r < 15 / 100 then 97 / 100 - (r - 1 / 10) * (2 / 100) / (5 / 100)
  else 95 / 100

theorem fwind_gap_literal : fwindLiteral (7 / 100) = none := by norm_num [fwindLiteral]
theorem fwind_gap_below : fwindLiteral (3 / 100) = none := by norm_num [fwindLiteral]

/-- At Pwind/Pprop = 0.07 the two readings give 0.99 and 0.982. -/
theorem fwind_readings_differ :
    fwindStep (7 / 100) = 99 / 100 ∧ fwindLinear (7 / 100) = 491 / 500 := by
  norm_num [fwindStep, fwindLinear]

end FuelEU.Tables
