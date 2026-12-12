/-
# Pennsylvania Pa.R.Civ.P. 1910.16-4: shared custody cliff, negative share, worked-example rounding

Schedule values from Rule 1910.16-3 (231 Pa. Code, through 56 Pa.B. 6640): two children at
combined $7,300 = $1,960; at $4,000 = $1,377; one child at $20,000 = $2,748 (looked up by
`src/pa.py`; only the arithmetic is checked here).

Results (`decide +kernel`):
* `pa_cliff`: Rule 1910.16-4(c) Example 1 family (net $5,000 / $2,300, two children). 145 overnights:
  $1,342.47…; 146 overnights: $196 less (10 % of $1,960).
* `pa_negative`: obligor $2,000, obligee $18,000, one child, 164 overnights: line 25d is
  10 % − 14.93 % < 0, so Part D yields a negative obligation, which the rule does not address.
* `pa_example_rounding`: in the Rule 1910.16-2(e)(1)(ii) example the printed $523 equals
  $1,377 × 38 % (the share 37.5 % rounded to a whole percent); the rule's literal line 21–22
  arithmetic gives $516.375.
* `pa_leap`: line 25a divides by 365, so 146 overnights is 40 % on the worksheet in every year,
  but 146/366 < 40 % of the annual overnights in a leap year (Rule 1910.16-4(c)(1)).
-/
import Mathlib.Data.Rat.Defs

namespace ChildSupport.Pennsylvania

/-- Part C/D: B × (share − (t − 30 %)) once t ≥ 40 %, with t = overnights / 365 (line 25a). -/
def obligation (B o e : Rat) (n : Nat) : Rat :=
  let s := o / (o + e)
  let t : Rat := (n : Rat) / 365
  if t ≥ 2/5 then B * (s - (t - 3/10)) else B * s

theorem pa_cliff : obligation 1960 5000 2300 145 - obligation 1960 5000 2300 146 = 196 := by
  decide +kernel

theorem pa_negative : obligation 2748 2000 18000 164 < 0 := by decide +kernel

theorem pa_example_rounding : (1377 : Rat) * 38/100 = 52326/100 ∧
    obligation 1377 1500 2500 0 = 516375/1000 := by decide +kernel

theorem pa_leap : ((146 : Rat)/365 ≥ 2/5) ∧ ¬ ((146 : Rat)/366 ≥ 2/5) := by decide +kernel

end ChildSupport.Pennsylvania
