/-
# Illinois 750 ILCS 5/505: minimum-order notch and the P.A. 104-733 shared-care cap

Inputs (HFS 2026 tables, Venohr 2026 addendum, looked up by `src/il.py`):
* gross $975.00–$1,024.99 → net $884 (parent without majority time);
* gross $1,325.00–$1,374.99 → net $1,155;
* schedule, combined net $875.00–$924.99: 207 / 316 / 382 (1/2/3 children);
* schedule, combined net $1,125.00–$1,174.99: 265 / 403 / 488.
FPG 2026 (one person) $15,960/yr.

Results (`decide +kernel`):
* `il_notch_2026`: under §505(a)(3.3) as in force in 2026 (75 % FPG = $997.50/mo gross), one cent of
  extra gross income moves a one-child order from the $40 minimum to $207 (three children:
  $120 → $382).
* `il_notch_2027`: under P.A. 104-733 (eff. 2027-01-01, 100 % FPG = $1,330/mo) the same jump is
  $40 → $265 (three children $120 → $488), on 2026 tables.
* `il_cap_ambiguity`: P.A. 104-733 (3.8)(3) says "the shared care child support obligation after
  adjustment may not be greater than the amount that would have been ordered under the basic
  support guidelines". With B = 1000, equal incomes, 110 overnights, capping each parent's adjusted
  obligation before the offset gives $273.97/month; capping the net transfer gives $350.34/month.
-/
import Mathlib.Data.Rat.Defs

namespace ChildSupport.Illinois

def fpg : Rat := 15960

/-- Monthly order for a sole-income obligor: the $40/child minimum (max $120) applies at or below
`frac` × FPG/12 of gross income; otherwise the schedule amount `sched` (looked up above). -/
def order (frac gross sched : Rat) (k : Nat) : Rat :=
  if gross ≤ frac * fpg / 12 then min (40 * k) 120 else sched

theorem il_notch_2026 :
    order (3/4) (99750/100) 207 1 = 40 ∧ order (3/4) (99751/100) 207 1 = 207 ∧
    order (3/4) (99750/100) 382 3 = 120 ∧ order (3/4) (99751/100) 382 3 = 382 := by decide +kernel

theorem il_notch_2027 :
    order 1 1330 265 1 = 40 ∧ order 1 (133001/100) 265 1 = 265 ∧
    order 1 1330 488 3 = 120 ∧ order 1 (133001/100) 488 3 = 488 := by decide +kernel

/-- Adjustment Table of (3.8)(3), as a fraction (0 from 146 overnights). -/
def adj (n : Nat) : Rat :=
  if n < 110 then 0 else if n < 115 then 10/100 else if n < 120 then 9/100
  else if n < 125 then 8/100 else if n < 130 then 7/100 else if n < 135 then 6/100
  else if n < 140 then 4/100 else if n < 146 then 2/100 else 0

/-- Obligor (fewer than 146 overnights `n`), income share `s`, basic obligation `B`. -/
def own (B s : Rat) (n : Nat) : Rat := 3/2 * B * s * (1 - (n : Rat)/365) * (1 + adj n)
def other (B s : Rat) (n : Nat) : Rat := 3/2 * B * (1 - s) * ((n : Rat)/365)

/-- Reading A: cap the obligor's adjusted shared-care obligation at s·B, then offset. -/
def readingA (B s : Rat) (n : Nat) : Rat := min (own B s n) (s * B) - other B s n
/-- Reading B: offset first, then cap the transfer at s·B. -/
def readingB (B s : Rat) (n : Nat) : Rat := min (own B s n - other B s n) (s * B)

theorem il_cap_ambiguity :
    readingA 1000 (1/2) 110 = 100000/365 ∧ readingB 1000 (1/2) 110 = 127875/365 ∧
    readingA 1000 (1/2) 110 < readingB 1000 (1/2) 110 := by decide +kernel

/-- Below 110 overnights no shared-care formula applies (order s·B = $500); at 110 it drops by $226.03. -/
theorem il_2027_cliff : 500 - readingA 1000 (1/2) 110 = 82500/365 := by decide +kernel

end ChildSupport.Illinois
