/-
# Air-quality indices outside the US: coverage gaps, overlaps, rounding, and one
# cross-system disagreement

* C1  China HJ 633-2026: clause 4.1.1 gives the AQI range as 1~500 and Table 1 starts at "1~50",
      but Table 3 maps concentration 0 to IAQI 0 and the IAQI is rounded *up*; all-zero
      (rounded) concentrations give AQI 0, which has no category. HJ 633-2012 said 0~50.
* I1  India NAQI table: 250 µg/m³ PM2.5 lies in both 121–250 (Very poor) and 250+ (Severe);
      30.5 µg/m³ lies in no row (0–30, 31–60).
* I2  CPCB "AQI -Calculator.xls": the Severe ozone branch is 400 + (C − 400)·100/539, so the
      sub-index jumps from 400.19 at 748 µg/m³ to 464.75 at 749 µg/m³; the Very-poor branch
      already exceeds 400 at 748.
* E1  EEA index (ETC HE 2024/17, Table 5.2): PM2.5 5.5 µg/m³ lies in no band (0–5, 6–15).
* U1  UK DAQI: rounding to integers with an unstated tie rule; 70.5 µg/m³ PM2.5 is band 10
      (Very high) under half-up and band 9 (High) under half-even or half-down.
* S1  Singapore PSI (NEA 2014): the worked example interpolates from (12, 50) to (55, 100),
      while the printed row is 13–55 → 51–100; at 40 µg/m³ the two give 82.56 and exactly 82.5.
* A1  Canada AQHI vs US AQI: the vector (NO2 53 ppb, O3 54 ppb, PM2.5 9 µg/m³), every
      component at the top of the US "Good" row, has AQHI ≥ 7.5, i.e. "High risk" (7–10).
* A2  PM2.5 56 µg/m³ alone (US "Unhealthy", AQI 151) has AQHI < 3.5, i.e. "Low risk".
* A3  O3 9 ppb alone has AQHI < 0.5: it rounds to 0, below the published 1–10+ scale.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Data.Rat.Floor
import Mathlib.Analysis.Complex.Exponential

namespace AQI.International

/-! ## C1: China -/

/-- HJ 633 formula (1) on the segment [0, 35] → [0, 50] for PM2.5 (both editions). -/
def cnPM25first (c : ℚ) : ℚ := (50 - 0) / (35 - 0) * (c - 0) + 0

theorem c1_zero_iaqi : ⌈cnPM25first 0⌉ = 0 := by norm_num [cnPM25first]

/-- the published range is 1~500 and the first category is 1~50: 0 is in neither -/
theorem c1_zero_outside : ¬ ((1 : ℤ) ≤ ⌈cnPM25first 0⌉) := by rw [c1_zero_iaqi]; norm_num

/-- any positive concentration has IAQI ≥ 1 after rounding up -/
theorem c1_positive (c : ℚ) (hc : 0 < c) : 1 ≤ ⌈cnPM25first c⌉ := by
  rw [Int.one_le_ceil_iff]; unfold cnPM25first; positivity

/-! ## I1, I2: India -/

def inRow (lo hi c : ℚ) : Prop := lo ≤ c ∧ c ≤ hi

theorem i1_overlap_250 : inRow 121 250 250 ∧ (250 : ℚ) ≤ 250 := by norm_num [inRow]

theorem i1_gap_30_5 : ¬ inRow 0 30 (61 / 2) ∧ ¬ inRow 31 60 (61 / 2) := by norm_num [inRow]

/-- the two ozone branches of cell D18 of the CPCB calculator -/
def xlsO3VeryPoor (c : ℚ) : ℚ := 300 + (c - 208) * 100 / 539
def xlsO3Severe (c : ℚ) : ℚ := 400 + (c - 400) * 100 / 539

theorem i2_at_748 : xlsO3VeryPoor 748 = 215700 / 539 ∧ 400 < xlsO3VeryPoor 748 := by
  norm_num [xlsO3VeryPoor]

theorem i2_at_749 : xlsO3Severe 749 = 250500 / 539 ∧ 464 < xlsO3Severe 749 := by
  norm_num [xlsO3Severe]

theorem i2_jump : xlsO3Severe 749 - xlsO3VeryPoor 748 > 64 := by
  norm_num [xlsO3Severe, xlsO3VeryPoor]

/-- with the intended anchor 748 the branch would be continuous at 748 (value 400) -/
theorem i2_intended : (400 : ℚ) + (748 - 748) * 100 / 539 = 400 := by norm_num

/-! ## E1: EEA bands -/

theorem e1_gap : ¬ inRow 0 5 (11 / 2) ∧ ¬ inRow 6 15 (11 / 2) := by norm_num [inRow]

/-! ## U1: UK DAQI tie rule -/

/-- index for PM2.5 integer value n (upper limits 11, 23, 35, 41, 47, 53, 58, 64, 70) -/
def ukPM25 (n : ℤ) : ℕ :=
  if n ≤ 11 then 1 else if n ≤ 23 then 2 else if n ≤ 35 then 3 else if n ≤ 41 then 4 else
  if n ≤ 47 then 5 else if n ≤ 53 then 6 else if n ≤ 58 then 7 else if n ≤ 64 then 8 else
  if n ≤ 70 then 9 else 10

theorem u1_half_up : ⌊(141 / 2 : ℚ) + 1 / 2⌋ = 71 ∧ ukPM25 71 = 10 := by
  constructor
  · rw [Int.floor_eq_iff]; norm_num
  · decide
theorem u1_half_even_or_down : ⌊(141 / 2 : ℚ)⌋ = 70 ∧ (70 : ℤ) % 2 = 0 ∧ ukPM25 70 = 9 := by
  refine ⟨?_, by norm_num, by decide⟩
  rw [Int.floor_eq_iff]; norm_num

/-! ## S1: Singapore -/

theorem s1_example : (100 - 50 : ℚ) / (55 - 12) * (40 - 12) + 50 = 3550 / 43 := by norm_num
theorem s1_rows : (100 - 51 : ℚ) / (55 - 13) * (40 - 13) + 51 = 165 / 2 := by norm_num

/-! ## A1–A3: Canada AQHI (Stieb et al. 2008), concentrations in ppb and µg/m³ -/

noncomputable def aqhi (no2 o3 pm : ℝ) : ℝ :=
  (1000 / 10.4) * ((Real.exp (0.000871 * no2) - 1) + (Real.exp (0.000537 * o3) - 1) +
    (Real.exp (0.000487 * pm) - 1))

theorem a1_us_good_is_high : 7.5 ≤ aqhi 53 54 9 := by
  unfold aqhi
  have h1 := Real.add_one_le_exp (0.000871 * 53)
  have h2 := Real.add_one_le_exp (0.000537 * 54)
  have h3 := Real.add_one_le_exp (0.000487 * 9)
  nlinarith

lemma exp_le_quad (x : ℝ) (h0 : 0 ≤ x) (h1 : x ≤ 1) : Real.exp x - 1 ≤ x + x ^ 2 := by
  have := Real.abs_exp_sub_one_sub_id_le (x := x) (by rw [abs_le]; constructor <;> linarith)
  have := (abs_le.mp this).2
  linarith

theorem a2_us_unhealthy_is_low : aqhi 0 0 56 < 3.5 := by
  unfold aqhi
  have h := exp_le_quad (0.000487 * 56) (by norm_num) (by norm_num)
  simp only [mul_zero, Real.exp_zero, sub_self, zero_add]
  nlinarith

theorem a3_rounds_to_zero : 0 < aqhi 0 9 0 ∧ aqhi 0 9 0 < 0.5 := by
  unfold aqhi
  have h := exp_le_quad (0.000537 * 9) (by norm_num) (by norm_num)
  have h' := Real.add_one_le_exp (0.000537 * 9)
  simp only [mul_zero, Real.exp_zero, sub_self, zero_add, add_zero]
  constructor <;> nlinarith

end AQI.International
