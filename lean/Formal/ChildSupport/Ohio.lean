/-
# Ohio R.C. 3119.021(B)(1)(b),(c): two bracket coefficients that break continuity; R.C. 3119.051

Text of R.C. 3119.021 from codes.ohio.gov (fetched 2026-12-12). Each bracket reads
"Income of $X multiplied by p% plus q% of the amount of income in excess of $X", so p% must be the
average rate at $X implied by the previous bracket. We check this in exact arithmetic.

Results (`decide +kernel`):
* `oh3_jump_up`: three children, at $177,417.24 the printed base (16.541 %) exceeds the previous
  bracket's value by $48.43; `oh3_jump_down`: at $193,489.32 the formula then FALLS by $47.42 when
  income rises by one cent. With 16.514 % (digits 4 and 1 swapped) both jumps are below $0.53
  (`oh3_transposed`), the size of the ordinary 3-decimal rounding jumps.
* `oh2_jumps`: two children, the same pattern at $39,044.16 (+$3.81) and $49,984.92 (−$3.97);
  with 25.766 % both jumps are below $0.10.
* `oh_cliff90`: R.C. 3119.051, 89 → 90 overnights cuts an annual obligation of $10,000 by $1,000.
-/
import Mathlib.Data.Rat.Defs

namespace ChildSupport.Ohio

/-- Three children, the four brackets from $145,268.76 to $219,296.76 (annual guideline income). -/
def f3 (p177 : Rat) (x : Rat) : Rat :=
  if x ≤ 16134228/100 then 14526876/100 * 17636/100000 + 10937/100000 * (x - 14526876/100)
  else if x ≤ 17741724/100 then 16134228/100 * 16968/100000 + 11954/100000 * (x - 16134228/100)
  else if x ≤ 19348932/100 then 17741724/100 * p177 + 10010/100000 * (x - 17741724/100)
  else 19348932/100 * 15974/100000 + 5274/100000 * (x - 19348932/100)

def printed3 : Rat := 16541/100000
def swapped3 : Rat := 16514/100000

theorem oh3_jump_up :
    f3 printed3 (17741725/100) - f3 printed3 (17741724/100) > 48 := by decide +kernel
theorem oh3_jump_down :
    f3 printed3 (19348933/100) < f3 printed3 (19348932/100) - 47 := by decide +kernel
theorem oh3_transposed :
    f3 swapped3 (17741725/100) - f3 swapped3 (17741724/100) < 53/100 ∧
    f3 swapped3 (19348932/100) < f3 swapped3 (19348933/100) := by decide +kernel

/-- Two children, brackets around $39,044.16–$49,984.92. -/
def f2 (p39 : Rat) (x : Rat) : Rat :=
  if x ≤ 3904416/100 then 1151040/100 * 29209/100000 + 24327/100000 * (x - 1151040/100)
  else if x ≤ 4998492/100 then 3904416/100 * p39 + 21938/100000 * (x - 3904416/100)
  else 4998492/100 * 24928/100000 + 15953/100000 * (x - 4998492/100)

theorem oh2_jumps :
    f2 (25776/100000) (3904417/100) - f2 (25776/100000) (3904416/100) > 38/10 ∧
    f2 (25776/100000) (4998493/100) < f2 (25776/100000) (4998492/100) - 39/10 ∧
    f2 (25766/100000) (3904417/100) - f2 (25766/100000) (3904416/100) < 1/10 ∧
    f2 (25766/100000) (4998492/100) - 1/10 < f2 (25766/100000) (4998493/100) := by decide +kernel

/-- R.C. 3119.051: 10 % reduction at 90 or more court-ordered overnights. -/
def afterParenting (annual : Rat) (overnights : Nat) : Rat :=
  if overnights ≥ 90 then annual * 9/10 else annual

theorem oh_cliff90 : afterParenting 10000 89 - afterParenting 10000 90 = 1000 := by decide +kernel

end ChildSupport.Ohio
