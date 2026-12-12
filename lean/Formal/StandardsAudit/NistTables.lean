/-
# Certified discrepancies in NIST conversion tables

* NIST SP 811 (2008 ed.), *Guide for the Use of the International System of Units*,
  Appendix B.8/B.9 (the same entries appear on NIST's web edition, updated 2025-08-18).
* NIST Handbook 44 (2026 ed.), Appendix C, *General Tables of Units of Measurement*
  (the same tables appear in NIST Handbook 133 (2027 ed.), Appendix E).

Each conversion factor is computed from the exact unit definitions in `Units.lean`.
The typed `factor` only accepts two units of the same dimension; where the two sides are
written differently, a proof of dimensional equality (`by decide`) is required, which is
the machine-checked dimensional-consistency statement for that row.

"Rounding interval" of a printed decimal `v` with last place `u`: `[v - u/2, v + u/2]`.
-/
import Formal.StandardsAudit.Units

namespace StandardsAudit

/-! ## SP 811, B.8 / B.9: thermal resistivity, Btu_th basis -/

/-- °F·h·ft²/(Btu_th·in) -/
def thermResTh := (((foot ⬝ foot) ⬝ hour) ⬝ degF) ⧸ (BtuTh ⬝ inch)
/-- m·K/W -/
def meterKelvinPerWatt := (meter ⬝ kelvin) ⧸ watt

/-- Dimensional consistency of the row: both sides are L⁻¹ M⁻¹ T³ Θ. -/
theorem thermRes_dim :
    Dim.div (Dim.mul (Dim.mul (Dim.mul Dim.length Dim.length) Dim.time) Dim.temp)
        (Dim.mul ⟨2, 1, -2, 0, 0⟩ Dim.length) =
      Dim.div (Dim.mul Dim.length Dim.temp) ⟨2, 1, -3, 0, 0⟩ := by decide

def thermResTh_factor : ℚ := factor thermResTh (Qty.cast thermRes_dim.symm meterKelvinPerWatt)

theorem thermResTh_factor_eq : thermResTh_factor = 164592000000 / 23722880951 := by
  simp only [thermResTh_factor, factor, thermResTh, meterKelvinPerWatt, Qty.cast, Qty.mul, Qty.div,
    foot, hour, degF, BtuTh, inch, meter, kelvin, watt]
  norm_num

/-- B.8 prints 6.938 112 E+00: correct to the printed precision. -/
theorem sp811_B8_thermRes_ok :
    6938112 / 1000000 - 1 / 2000000 ≤ thermResTh_factor ∧
      thermResTh_factor ≤ 6938112 / 1000000 + 1 / 2000000 := by
  rw [thermResTh_factor_eq]; constructor <;> norm_num

/-- B.9 ("Thermal Resistivity") prints 6.938 112 E+04: off by a factor 10⁴. -/
theorem sp811_B9_thermRes_wrong :
    ¬ (69381.12 - 1 / 200 ≤ thermResTh_factor ∧ thermResTh_factor ≤ 69381.12 + 1 / 200) := by
  rw [thermResTh_factor_eq]; norm_num

/-- SP 811 B.8/B.9: calorie (15 °C) printed 4.185 80 J; the CIPM (1950) / ISO 80000-5 /
IUPAC value is 4.1855 J. The printed value is not a rounding of the conventional one. -/
theorem sp811_cal15_not_conventional :
    ¬ ((418580 : ℚ) / 100000 - 1 / 200000 ≤ 41855 / 10000 ∧
        (41855 : ℚ) / 10000 ≤ 418580 / 100000 + 1 / 200000) := by norm_num

/-! ## Handbook 44 (2026), Appendix C -/

/-- avoirdupois dram = lb/256; apothecaries (troy) ounce = 480 grains = 480 lb/7000. -/
def avDram : Qty Dim.mass := ⟨(45359237 / 100000000) / 256⟩
def troyOunce : Qty Dim.mass := ⟨480 * (45359237 / 100000000) / 7000⟩

theorem hb44_dram_troy_factor : factor avDram troyOunce = 875 / 15360 := by
  simp only [factor, avDram, troyOunce]; norm_num

/-- HB 44 §4 (Units of Mass Not Greater Than Pounds and Kilograms) prints
"1 avoirdupois dram = 0.569 661 5 apothecaries or troy ounces"; the exact value is
0.056 966 145 8…, so the printed entry is ten times too large. -/
theorem hb44_dram_troy_wrong :
    ¬ ((5696615 : ℚ) / 10000000 - 1 / 20000000 ≤ factor avDram troyOunce ∧
        factor avDram troyOunce ≤ 5696615 / 10000000 + 1 / 20000000) := by
  rw [hb44_dram_troy_factor]; norm_num

theorem hb44_dram_troy_corrected :
    (5696615 : ℚ) / 100000000 - 1 / 200000000 ≤ factor avDram troyOunce ∧
      factor avDram troyOunce ≤ 5696615 / 100000000 + 1 / 200000000 := by
  rw [hb44_dram_troy_factor]; constructor <;> norm_num

def centimeter : Qty Dim.length := ⟨1 / 100⟩

/-- HB 44 §5 (Units of Area) prints "1 square inch = 6 451 6 square centimeters (exactly)";
the exact value is 6.4516 (the decimal point is missing: 6 451 6 reads as 64 516). -/
theorem hb44_square_inch : factor (inch ⬝ inch) (centimeter ⬝ centimeter) = 64516 / 10000 := by
  simp only [factor, inch, centimeter, Qty.mul]; norm_num

theorem hb44_square_inch_printed_wrong :
    factor (inch ⬝ inch) (centimeter ⬝ centimeter) ≠ 64516 := by
  rw [hb44_square_inch]; norm_num

def volume : Dim := ⟨3, 0, 0, 0, 0⟩
def usGallon : Qty volume := ⟨231 * (254 / 10000) ^ 3⟩
def imperialGallon : Qty volume := ⟨454609 / 100000000⟩

/-- HB 44 §5 (Units of Capacity or Volume): "1 water ton (English) = 270.91 U.S. gallons;
224 British Imperial gallons (exactly)". The two equivalents in the same cell disagree:
224 imperial gallons is 269.012 78… U.S. gallons. -/
theorem hb44_water_ton_wrong :
    ¬ ((27091 : ℚ) / 100 - 1 / 200 ≤ factor (Qty.smul 224 imperialGallon) usGallon ∧
        factor (Qty.smul 224 imperialGallon) usGallon ≤ 27091 / 100 + 1 / 200) := by
  simp only [factor, Qty.smul, imperialGallon, usGallon]; norm_num

theorem hb44_water_ton_corrected :
    (26901 : ℚ) / 100 - 1 / 200 ≤ factor (Qty.smul 224 imperialGallon) usGallon ∧
      factor (Qty.smul 224 imperialGallon) usGallon ≤ 26901 / 100 + 1 / 200 := by
  simp only [factor, Qty.smul, imperialGallon, usGallon]; constructor <;> norm_num

def millimeter : Qty Dim.length := ⟨1 / 1000⟩

/-- HB 44 §5 (Units of Length): "1 millimeter = 0.039 370 1 inch (exactly)" — not exact. -/
theorem hb44_mm_inch_not_exact : factor millimeter inch ≠ 393701 / 10000000 := by
  simp only [factor, millimeter, inch]; norm_num

/-- 1 km² in acres (43 560 ft²) is 247.105 38…; HB 44 prints 247.104 (outside its rounding interval). -/
theorem hb44_km2_acres_wrong :
    ¬ ((247104 : ℚ) / 1000 - 1 / 2000 ≤ (1000000 : ℚ) / (43560 * (3048 / 10000) ^ 2) ∧
        (1000000 : ℚ) / (43560 * (3048 / 10000) ^ 2) ≤ 247104 / 1000 + 1 / 2000) := by norm_num

/-- 1 U.S. bushel (2150.42 in³) is 35.239 07… L; HB 44 prints 35.238. -/
theorem hb44_bushel_liters_wrong :
    ¬ ((35238 : ℚ) / 1000 - 1 / 2000 ≤ 215042 / 100 * (254 / 100) ^ 3 / 1000 ∧
        (215042 : ℚ) / 100 * (254 / 100) ^ 3 / 1000 ≤ 35238 / 1000 + 1 / 2000) := by norm_num

/-- 1 British fluid ounce (imperial gallon / 160) is 28.413 062 5 mL; HB 44 prints 28.412. -/
theorem hb44_brit_floz_wrong :
    ¬ ((28412 : ℚ) / 1000 - 1 / 2000 ≤ 454609 / 100 / 160 ∧
        (454609 : ℚ) / 100 / 160 ≤ 28412 / 1000 + 1 / 2000) := by norm_num

/-- HB 44 §4 (Units of Pressure): 1 kPa printed as 0.145 037 744 psi. With
psi = lbf/in² = 0.453 592 37 × 9.806 65 / 0.0254² Pa (exact), 1 kPa = 0.145 037 737 7… psi. -/
def psiInPa : ℚ := (45359237 / 100000000) * (980665 / 100000) / (254 / 10000) ^ 2

theorem hb44_kPa_psi_wrong :
    ¬ ((145037744 : ℚ) / 1000000000 - 1 / 2000000000 ≤ 1000 / psiInPa ∧
        1000 / psiInPa ≤ 145037744 / 1000000000 + 1 / 2000000000) := by
  simp only [psiInPa]; norm_num

/-- 1 psi printed as 51.714 918 1 mmHg (0 °C). With the conventional millimetre of mercury
13.5951 g/cm³ × g_n × 1 mm = 133.322 387 415 Pa, 1 psi = 51.714 925 2… mmHg. -/
def mmHgInPa : ℚ := (135951 / 10) * (980665 / 100000) / 1000

theorem hb44_psi_mmHg_wrong :
    ¬ ((517149181 : ℚ) / 10000000 - 1 / 20000000 ≤ psiInPa / mmHgInPa ∧
        psiInPa / mmHgInPa ≤ 517149181 / 10000000 + 1 / 20000000) := by
  simp only [psiInPa, mmHgInPa]; norm_num

end StandardsAudit
