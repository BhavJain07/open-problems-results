/-
# COLREGs Rule 14(b): when are two masthead lights "in a line"?

Horizontal plane, metres. Forward masthead light `F = (0,0)`, after masthead light `A = (0,-s)`
(the target heads along +y; `s` is the horizontal separation, Annex I §3(a): International
≥ L/2 but need not exceed 100 m; Inland 33 CFR 84.03(a): ≥ L/4 but need not exceed 50 m).
Observer `O = (x, y)`. The horizontal angle `α` subtended at `O` by `F` and `A` satisfies
`sin α · |OF| · |OA| = |cross (F - O) (A - O)| = |x| · s` (`cross_identity`).

Stated assumption: the lights look "in a line" iff `sin α ≤ σ`, with `σ` the eye's resolution.
`σreg = 1.28/1852` is the regulation's own figure (Inland Annex, Note to 84.15(b)(ii): "Two
unscreened all-round lights that are 1.28 meters apart or less will appear as one light to the
naked eye at a distance of one nautical mile").

* `inline_scale`: the criterion is invariant under scaling, so the in-line cone depends only on
  `R/s`. Inland's minimum separation (L/4) at range `R` behaves exactly like the International
  minimum (L/2) at range `2R`.
* `inland50_inline_37deg`: a 50 m Inland vessel (s = 12.5 m) seen 36.87° off her bow
  (`x/y = 3/4`) at 6.0 nm shows her masthead lights "in a line".
* `intl200_not_inline`: a ≥ 200 m International vessel (s = 100 m) at 1 nm, 1.15° off her bow
  (`x/y = 1/50`), does not.
-/
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.Field.Rat

namespace COLREGs.Masthead

def cross (a b : ℚ × ℚ) : ℚ := a.1 * b.2 - a.2 * b.1

theorem cross_identity (x y s : ℚ) :
    cross ((0, 0) - (x, y)) ((0, -s) - (x, y)) = x * s := by
  simp [cross]; ring

/-- `sin α ≤ σ`, squared and cleared of square roots. -/
def InLine (σ x y s : ℚ) : Prop :=
  (x * s) ^ 2 ≤ σ ^ 2 * (x ^ 2 + y ^ 2) * (x ^ 2 + (y + s) ^ 2)

def σreg : ℚ := 128 / 185200

theorem inline_scale (σ x y s t : ℚ) (ht : 0 < t) :
    InLine σ (t * x) (t * y) (t * s) ↔ InLine σ x y s := by
  unfold InLine
  have e1 : (t * x * (t * s)) ^ 2 = t ^ 4 * (x * s) ^ 2 := by ring
  have e2 : σ ^ 2 * ((t * x) ^ 2 + (t * y) ^ 2) * ((t * x) ^ 2 + (t * y + t * s) ^ 2)
      = t ^ 4 * (σ ^ 2 * (x ^ 2 + y ^ 2) * (x ^ 2 + (y + s) ^ 2)) := by ring
  rw [e1, e2]
  have ht4 : 0 < t ^ 4 := by positivity
  constructor
  · intro h; exact le_of_mul_le_mul_left h ht4
  · intro h; exact mul_le_mul_of_nonneg_left h ht4.le

/-- Inland L = 50 m (s = 12.5 m), observer at (6667.5, 8890): range 11 112.5 m = 6.0 nm, bearing
atan(3/4) = 36.87° off the bow. -/
theorem inland50_inline_37deg : InLine σreg (13335 / 2) 8890 (25 / 2) := by
  norm_num [InLine, σreg]

/-- International L ≥ 200 m (s = 100 m), observer at (37.04, 1852): 1 nm, bearing
atan(1/50) = 1.146° off the bow: not in a line. -/
theorem intl200_not_inline : ¬ InLine σreg (926 / 25) 1852 100 := by
  norm_num [InLine, σreg]

/-- Same bearing and range, Inland L = 50 m (s = 12.5 m): in a line. -/
theorem inland50_inline_same_spot : InLine σreg (926 / 25) 1852 (25 / 2) := by
  norm_num [InLine, σreg]

end COLREGs.Masthead
