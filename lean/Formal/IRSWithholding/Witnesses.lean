/-
# Publication 15-T: machine-checked witnesses

Every number below is copied from the official IRS PDFs (Publication 15-T, 2020, 2023, 2026 and
2027 editions; SHA-256 hashes in lean-frontiers/irs-withholding/data/SHA256SUMS.txt) and from the
inflation-adjustment Revenue Procedures (Rev. Proc. 2025-32 for 2026). Money is in dollars, as
exact rationals.

Findings certified here:
1. 2026 Section 1, "Form W-4, Step 2, Checkbox" schedule, Single: the design thresholds are the
   half-dollar amounts $108,937.50 and $136,162.50; the table prints $108,938 and $136,163.
   The base amount $20,512.00 of the 32% row is 12 cents *below* the amount the 24% row reaches
   at $108,938, so withholding *falls* when wages cross $108,938; the base $96,489.63 of the 37%
   row is 18 cents *above* the amount the 35% row reaches at $328,350, so *net pay falls* when
   wages cross $328,350. Cent-level payroll witnesses: a monthly raise from $9,078.16 to
   $9,078.17 lowers withholding from $1,709.34 to $1,709.33; a monthly raise from $27,362.49 to
   $27,362.50 lowers net pay by one cent.
2. 2027 Section 2 wage-bracket table, MONTHLY, Head of Household, checkbox, row $5,385-$5,455:
   the table prints $659, but the Section 1 percentage method at the row midpoint gives
   $658.495, which rounds to $658. (The unrounded design schedule gives $658.504..., i.e. $659.)
3. 2023 Section 2, MONTHLY, Single, checkbox, row $4,640-$4,710: table $709; Section 1 at the
   midpoint gives $708.49, i.e. $708. (The design schedule gives exactly $708.50.)
4. 2020 Section 3 (pre-2020 Forms W-4), DAILY, Married, 4 allowances, row $190-$200: table $9;
   the percentage method at the midpoint gives exactly $8.45, which rounds to $8. The table
   value is reproduced only by double rounding (to $8.50 first, then to $9).

The general theory (cumulative bases are exactly what monotone withholding and monotone net pay
require) is in `Schedule.lean`; this file is self-contained so it checks on its own.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Data.Rat.Floor

namespace IRSWithholding.Witnesses

structure Row where
  A : ℚ
  C : ℚ
  D : ℚ

def Row.val (r : Row) (x : ℚ) : ℚ := r.C + r.D * (x - r.A)

/-- Use the last row with `A ≤ x`. -/
def eval : List Row → ℚ → ℚ
  | [], _ => 0
  | [r], x => r.val x
  | r :: s :: rest, x => if x < s.A then r.val x else eval (s :: rest) x

/-- Round half up to a multiple of `u`. -/
def rhu (x u : ℚ) : ℚ := (⌊x / u + 1 / 2⌋ : ℚ) * u

theorem rhu_eq {x u : ℚ} (n : ℤ) (h1 : (n : ℚ) ≤ x / u + 1 / 2) (h2 : x / u + 1 / 2 < n + 1) :
    rhu x u = n * u := by
  unfold rhu
  rw [Int.floor_eq_iff.mpr ⟨h1, h2⟩]

/-! ## 1. 2026, Section 1, Step 2 checkbox schedule, Single or Married filing separately -/

/-- Rev. Proc. 2025-32: basic standard deduction (single) and the single-filer bracket ends
`$201,775` (24% → 32%) and `$256,225` (32% → 35%). The checkbox schedule halves
`standard deduction + bracket end`. -/
theorem design_thresholds_2026 :
    (16100 + 201775) / 2 = (108937.5 : ℚ) ∧ (16100 + 256225) / 2 = (136162.5 : ℚ) := by
  norm_num

/-- The published 2026 checkbox schedule, Single (Pub. 15-T (2026), p. 12). -/
def s26 : List Row :=
  [⟨0, 0, 0⟩, ⟨8050, 0, 10 / 100⟩, ⟨14250, 620, 12 / 100⟩, ⟨33250, 2900, 22 / 100⟩,
   ⟨60900, 8983, 24 / 100⟩, ⟨108938, 20512, 32 / 100⟩, ⟨136163, 29224, 35 / 100⟩,
   ⟨328350, 96489.63, 37 / 100⟩]

/-- Published thresholds differ from the design thresholds by 50 cents. -/
theorem threshold_rounded_2026 : (108938 : ℚ) ≠ 108937.5 ∧ (136163 : ℚ) ≠ 136162.5 := by
  norm_num

/-- Base-amount identity fails at $108,938: the 24% row reaches $20,512.12 there, the 32% row
starts at $20,512.00. -/
theorem base_identity_fails_108938 :
    (⟨60900, 8983, 24 / 100⟩ : Row).val 108938 = 20512.12 ∧ (20512.12 : ℚ) ≠ 20512 := by
  norm_num [Row.val]

/-- Base-amount identity fails at $328,350: the 35% row reaches $96,489.45 there, the 37% row
starts at $96,489.63. -/
theorem base_identity_fails_328350 :
    (⟨136163, 29224, 35 / 100⟩ : Row).val 328350 = 96489.45 ∧ (96489.45 : ℚ) ≠ 96489.63 := by
  norm_num [Row.val]

/-- Annual tentative withholding *decreases*: $108,937.99 → $20,512.1176; $108,938 → $20,512. -/
theorem s26_withholding_falls :
    eval s26 108937.99 = 20512.1176 ∧ eval s26 108938 = 20512 ∧
      eval s26 108938 < eval s26 108937.99 := by
  norm_num [eval, s26, Row.val]

/-- Annual net pay *decreases*: one more cent of wages at $328,349.99 costs 18 cents of tax. -/
theorem s26_net_pay_falls :
    eval s26 328349.99 = 96489.4465 ∧ eval s26 328350 = 96489.63 ∧
      328350 - eval s26 328350 < 328349.99 - eval s26 328349.99 := by
  norm_num [eval, s26, Row.val]

/-- Worksheet 1A for a MONTHLY payroll (12 periods), withholding rounded to the cent. -/
def monthly (w : ℚ) : ℚ := rhu (eval s26 (12 * w) / 12) (1 / 100)

theorem monthly_withholding_falls :
    monthly 9078.16 = 1709.34 ∧ monthly 9078.17 = 1709.33 := by
  constructor
  · unfold monthly
    rw [rhu_eq 170934 (by norm_num [eval, s26, Row.val]) (by norm_num [eval, s26, Row.val])]
    norm_num
  · unfold monthly
    rw [rhu_eq 170933 (by norm_num [eval, s26, Row.val]) (by norm_num [eval, s26, Row.val])]
    norm_num

theorem monthly_net_pay_falls :
    monthly 27362.49 = 8040.78 ∧ monthly 27362.50 = 8040.80 ∧
      27362.50 - monthly 27362.50 < 27362.49 - monthly 27362.49 := by
  have h1 : monthly 27362.49 = 8040.78 := by
    unfold monthly
    rw [rhu_eq 804078 (by norm_num [eval, s26, Row.val]) (by norm_num [eval, s26, Row.val])]
    norm_num
  have h2 : monthly 27362.50 = 8040.80 := by
    unfold monthly
    rw [rhu_eq 804080 (by norm_num [eval, s26, Row.val]) (by norm_num [eval, s26, Row.val])]
    norm_num
  refine ⟨h1, h2, ?_⟩
  rw [h1, h2]; norm_num

/-! ## 2. 2027, wage bracket MONTHLY, Head of household, checkbox, row $5,385-$5,455 -/

/-- Published 2027 Section 1 checkbox schedule, Head of household (Pub. 15-T (2027), p. 12). -/
def h27 : List Row :=
  [⟨0, 0, 0⟩, ⟨12463, 0, 10 / 100⟩, ⟨21588, 912.5, 12 / 100⟩, ⟨47288, 3996.5, 22 / 100⟩,
   ⟨67013, 8336, 24 / 100⟩, ⟨116613, 20240, 32 / 100⟩, ⟨144738, 29240, 35 / 100⟩,
   ⟨343138, 98680, 37 / 100⟩]

/-- Rev. Proc. 2026-35: HoH standard deduction $24,925 and first bracket ends $18,250 and
$69,650; halved: $12,462.50, $21,587.50, $47,287.50. -/
theorem design_thresholds_2027_hoh :
    24925 / 2 = (12462.5 : ℚ) ∧ (24925 + 18250) / 2 = (21587.5 : ℚ) ∧
      (24925 + 69650) / 2 = (47287.5 : ℚ) := by norm_num

/-- The 2027 wage-bracket cell (published value $659) disagrees with the Section 1 percentage
method at the midpoint $5,420 of the row, which rounds to $658. -/
theorem wb2027_cell :
    eval h27 (12 * 5420) / 12 = 658.495 ∧ rhu (eval h27 (12 * 5420) / 12) 1 = 658 ∧
      (658 : ℚ) ≠ 659 := by
  have h : eval h27 (12 * 5420) / 12 = 658.495 := by norm_num [eval, h27, Row.val]
  refine ⟨h, ?_, by norm_num⟩
  rw [h, rhu_eq 658 (by norm_num) (by norm_num)]; norm_num

/-- With the unrounded threshold $47,287.50 (the design value) the same cell is $659. -/
theorem wb2027_cell_design :
    rhu ((3996.5 + 22 / 100 * (12 * 5420 - 47287.5)) / 12) 1 = 659 := by
  rw [rhu_eq 659 (by norm_num) (by norm_num)]; norm_num

/-! ## 3. 2023, wage bracket MONTHLY, Single, checkbox, row $4,640-$4,710 -/

/-- Published 2023 Section 1 checkbox schedule, Single (Pub. 15-T (2023)). -/
def s23 : List Row :=
  [⟨0, 0, 0⟩, ⟨6925, 0, 10 / 100⟩, ⟨12425, 550, 12 / 100⟩, ⟨29288, 2573.5, 22 / 100⟩,
   ⟨54613, 8145, 24 / 100⟩, ⟨97975, 18552, 32 / 100⟩, ⟨122550, 26416, 35 / 100⟩,
   ⟨295988, 87119.13, 37 / 100⟩]

theorem wb2023_cell :
    eval s23 (12 * 4675) / 12 = 708.49 ∧ rhu (eval s23 (12 * 4675) / 12) 1 = 708 ∧
      (708 : ℚ) ≠ 709 := by
  have h : eval s23 (12 * 4675) / 12 = 708.49 := by norm_num [eval, s23, Row.val]
  refine ⟨h, ?_, by norm_num⟩
  rw [h, rhu_eq 708 (by norm_num) (by norm_num)]; norm_num

/-- The design threshold $54,612.50 gives an exact tie $708.50, which rounds (half up) to $709. -/
theorem wb2023_cell_design :
    (8145 + 24 / 100 * (12 * 4675 - 54612.5)) / 12 = (708.5 : ℚ) ∧
      rhu ((8145 + 24 / 100 * (12 * 4675 - 54612.5)) / 12) 1 = 709 := by
  refine ⟨by norm_num, ?_⟩
  rw [rhu_eq 709 (by norm_num) (by norm_num)]; norm_num

/-! ## 4. 2020, Section 3 DAILY, Married, 4 allowances, row $190-$200: double rounding -/

/-- Published 2020 Section 1 STANDARD schedule, Married filing jointly (used for "Married" on a
2019-or-earlier Form W-4). -/
def m20 : List Row :=
  [⟨0, 0, 0⟩, ⟨11900, 0, 10 / 100⟩, ⟨31650, 1975, 12 / 100⟩, ⟨92150, 9235, 22 / 100⟩,
   ⟨182950, 29211, 24 / 100⟩, ⟨338500, 66543, 32 / 100⟩, ⟨426600, 94735, 35 / 100⟩,
   ⟨633950, 167307.5, 37 / 100⟩]

/-- Midpoint $195 a day, 260 days, minus 4 allowances of $4,300. -/
theorem wb2020_daily_cell :
    eval m20 (260 * 195 - 4 * 4300) / 260 = 8.45 ∧
      rhu (eval m20 (260 * 195 - 4 * 4300) / 260) 1 = 8 ∧
      rhu (rhu (eval m20 (260 * 195 - 4 * 4300) / 260) (1 / 10)) 1 = 9 := by
  have h : eval m20 (260 * 195 - 4 * 4300) / 260 = 8.45 := by norm_num [eval, m20, Row.val]
  refine ⟨h, ?_, ?_⟩
  · rw [h, rhu_eq 8 (by norm_num) (by norm_num)]; norm_num
  · have h2 : rhu (8.45 : ℚ) (1 / 10) = 8.5 := by
      rw [rhu_eq 85 (by norm_num) (by norm_num)]; norm_num
    rw [h, h2, rhu_eq 9 (by norm_num) (by norm_num)]; norm_num

end IRSWithholding.Witnesses
