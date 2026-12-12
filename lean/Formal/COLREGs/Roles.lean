/-
# COLREGs: the side lemma for a constant-bearing encounter

Plane vectors as pairs `(east, north)`. A heading is a vector `u`; a point `r` lies on the
starboard side of a vessel heading `u` iff `cross u r < 0`, where `cross a b = a.1*b.2 - a.2*b.1`
(e.g. `u = (0,1)` north, `r = (1,0)` east: `cross = -1`).

`T` has velocity `vT • uT`, `O` has velocity `vO • uO`, and `r` is the position of `O` relative
to `T`. A constant-bearing (collision) course means that the relative velocity is parallel to the
line of sight: `vO • uO - vT • uT = -k • r` (closing iff `k > 0`).

`side_lemma`: `cross uO (-r) = -(vT/vO) · cross uT r`. Hence, for positive speeds:
O is on T's starboard side ⇔ T is on O's port side (`side_opposite`). In a crossing, exactly one
vessel "has the other on her own starboard side" (Rule 15), and the observer's crossing role is
fixed by the colour of the sidelight it sees ("see red, give way"). This is folklore; it is proved
here because `COLREGs.Sectors.never_both_stand_by_lights` relies on it.
-/
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Basic.Real.Basic

namespace COLREGs.Roles

def cross (a b : ℝ × ℝ) : ℝ := a.1 * b.2 - a.2 * b.1

theorem side_lemma (uT uO r : ℝ × ℝ) (vT vO k : ℝ) (hvO : vO ≠ 0)
    (h1 : vO * uO.1 - vT * uT.1 = -k * r.1) (h2 : vO * uO.2 - vT * uT.2 = -k * r.2) :
    cross uO (-r) = -(vT / vO) * cross uT r := by
  have hx : uO.1 = (vT * uT.1 - k * r.1) / vO := by field_simp; linarith
  have hy : uO.2 = (vT * uT.2 - k * r.2) / vO := by field_simp; linarith
  simp only [cross, Prod.fst_neg, Prod.snd_neg, hx, hy]
  field_simp
  ring

/-- With positive speeds the two "sides" have opposite signs (or both vanish). -/
theorem side_opposite (uT uO r : ℝ × ℝ) (vT vO k : ℝ) (hvO : 0 < vO) (hvT : 0 < vT)
    (h1 : vO * uO.1 - vT * uT.1 = -k * r.1) (h2 : vO * uO.2 - vT * uT.2 = -k * r.2) :
    (cross uT r < 0 ↔ 0 < cross uO (-r)) ∧ (0 < cross uT r ↔ cross uO (-r) < 0) := by
  have e := side_lemma uT uO r vT vO k hvO.ne' h1 h2
  have hq : 0 < vT / vO := div_pos hvT hvO
  rw [e]
  constructor
  · constructor
    · intro h; nlinarith
    · intro h; by_contra hc; push Not at hc; nlinarith
  · constructor
    · intro h; nlinarith
    · intro h; by_contra hc; push Not at hc; nlinarith

/-- Consequently both vessels cannot each have the other on her own starboard side. -/
theorem not_both_starboard (uT uO r : ℝ × ℝ) (vT vO k : ℝ) (hvO : 0 < vO) (hvT : 0 < vT)
    (h1 : vO * uO.1 - vT * uT.1 = -k * r.1) (h2 : vO * uO.2 - vT * uT.2 = -k * r.2) :
    ¬ (cross uT r < 0 ∧ cross uO (-r) < 0) := by
  rintro ⟨ha, hb⟩
  have := ((side_opposite uT uO r vT vO k hvO hvT h1 h2).1).1 ha
  linarith

end COLREGs.Roles
