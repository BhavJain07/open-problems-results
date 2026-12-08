/-
Income Tax Act (R.S.C. 1985, c. 1 (5th Supp.)), s. 122.51(2) — refundable medical expense
supplement. English and French consolidated texts (Justice Laws XML, consolidation of 2026-10/11).

  EN: "B is 5% of the amount, if any, by which (a) the total of all amounts each of which is the
       individual's adjusted income for a taxation year that ends in the calendar year
       exceeds (b) $21,663."
  FR: "B 5 % de l'excédent éventuel, sur 17 419 $ [devrait être 21 663 $, voir 2006, ch. 4,
       art. 70(2)], du total des montants représentant chacun le revenu modifié ..."

The supplement is A - B (A is the lesser of $1,000 and the medical-expense component).
Both versions are equally authoritative (Official Languages Act, s. 13).

Modelling choices (stated, not hidden):
* amounts are the statutory base amounts as written; s. 117.1 indexation multiplies both
  thresholds by the same factor and does not remove the divergence;
* the supplement is floored at 0 (the formula is applied only when A - B is positive).
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Field.Rat

namespace CanadaBilingual.ITA_122_51

/-- Statutory threshold in description of B, English version. -/
def thresholdEN : ℚ := 21663
/-- Statutory threshold in description of B, French version. -/
def thresholdFR : ℚ := 17419

/-- Description of B, parameterised by the threshold. -/
def B (threshold income : ℚ) : ℚ := (5 / 100) * max 0 (income - threshold)

/-- The supplement A - B (floored at zero). -/
def supplement (threshold A income : ℚ) : ℚ := max 0 (A - B threshold income)

def supplementEN (A income : ℚ) : ℚ := supplement thresholdEN A income
def supplementFR (A income : ℚ) : ℚ := supplement thresholdFR A income

/-! ### Concrete case: adjusted family income $20,000, A at the $1,000 cap. -/

theorem B_EN_20000 : B thresholdEN 20000 = 0 := by
  norm_num [B, thresholdEN]

theorem B_FR_20000 : B thresholdFR 20000 = 12905 / 100 := by
  norm_num [B, thresholdFR]

theorem supplementEN_20000 : supplementEN 1000 20000 = 1000 := by
  norm_num [supplementEN, supplement, B, thresholdEN]

theorem supplementFR_20000 : supplementFR 1000 20000 = 87095 / 100 := by
  norm_num [supplementFR, supplement, B, thresholdFR]

/-- Same facts, different legal outcome: the English text pays $1,000.00, the French text
pays $870.95. -/
theorem versions_disagree : supplementEN 1000 20000 ≠ supplementFR 1000 20000 := by
  rw [supplementEN_20000, supplementFR_20000]; norm_num

/-! ### The divergence is not an isolated point: it holds on a whole income band. -/

/-- For every adjusted income strictly between $17,419 and $21,663, the English B is zero
while the French B is strictly positive. -/
theorem B_differs_on_band (income : ℚ) (h1 : 17419 < income) (h2 : income < 21663) :
    B thresholdEN income = 0 ∧ 0 < B thresholdFR income := by
  constructor
  · simp only [B, thresholdEN]
    rw [max_eq_left (by linarith)]
    norm_num
  · simp only [B, thresholdFR]
    rw [max_eq_right (by linarith)]
    nlinarith

/-- For every income above $17,419 the French reduction B exceeds the English one, so the
French supplement is never larger (and is strictly smaller whenever the supplement is
not already zero in both). -/
theorem B_FR_ge_B_EN (income : ℚ) : B thresholdEN income ≤ B thresholdFR income := by
  simp only [B, thresholdEN, thresholdFR]
  have : max 0 (income - 21663) ≤ max 0 (income - 17419) :=
    max_le_max (le_refl 0) (by linarith)
  linarith

end CanadaBilingual.ITA_122_51
