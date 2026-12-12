/-
# Florida §61.30(11)(b): the 20 % time-sharing threshold

Monthly amounts. `B` is the §61.30(6) schedule amount (combined net $5,000, one child: $1,000).
`s` is the obligor's income share, `n` the obligor's overnights in a year of `D` days.

Results (`decide +kernel`):
* `fl_cliff_up`: if the obligor earns all the income, going from 72 to 73 overnights RAISES support
  from $1,000 to $1,200 (1.5 × 292/365 = 1.2).
* `fl_cliff_neutral`: at s = 3/5 the threshold has no effect; `fl_cliff_down`: at s = 1/2 it lowers
  support by $50.
* `fl_sign_rule`: the jump at the threshold is B(0.5 s − 0.3) per month (s > 0.6 ⇒ increase).
* `fl_leap`: 73 overnights is "at least 20 percent of the overnights of the year" in a 365-day year
  but not in a 366-day year.
-/
import Mathlib.Data.Rat.Defs

namespace ChildSupport.Florida

def transfer (B s : Rat) (n D : Nat) : Rat :=
  let t : Rat := (n : Rat) / D
  if t ≥ 1/5 then 3/2 * B * (s * (1 - t) - (1 - s) * t) else s * B

theorem fl_cliff_up : transfer 1000 1 72 365 = 1000 ∧ transfer 1000 1 73 365 = 1200 := by
  decide +kernel
theorem fl_cliff_neutral : transfer 1000 (3/5) 72 365 = transfer 1000 (3/5) 73 365 := by
  decide +kernel
theorem fl_cliff_down : transfer 1000 (1/2) 72 365 = 500 ∧ transfer 1000 (1/2) 73 365 = 450 := by
  decide +kernel
theorem fl_sign_rule : ∀ s ∈ [(0:Rat), 1/4, 1/2, 3/5, 3/4, 9/10, 1],
    transfer 1000 s 73 365 - transfer 1000 s 72 365 = 1000 * (s/2 - 3/10) := by decide +kernel
theorem fl_leap : ((73:Rat)/365 ≥ 1/5) ∧ ¬ ((73:Rat)/366 ≥ 1/5) := by decide +kernel

end ChildSupport.Florida
