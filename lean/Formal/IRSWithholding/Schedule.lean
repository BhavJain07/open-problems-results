/-
# Percentage-method withholding schedules: base amounts must be the cumulative tax

A Publication 15-T percentage-method schedule is a list of rows `(A, C, D)`: on the interval
starting at `A` (column A, "at least") the tentative withholding is `C + D * (x - A)`, where `C` is
column C (the base amount) and `D` the marginal rate. Column E repeats column A.

We call a schedule *cumulative* if every base amount equals the amount the previous row gives at
the bracket start: `C_{i+1} = C_i + D_i * (A_{i+1} - A_i)`. Equivalently, the base amount of each
row is the tax at that row's bracket start.

Main results:
* `eval_mono`: a cumulative schedule with non-negative rates gives withholding that is
  non-decreasing in the wage;
* `net_mono`: if in addition every rate is at most 1, net pay `x - eval x` is non-decreasing too;
* `not_mono_of_drop`, `net_not_mono_of_rise`: conversely, at a single threshold, a base amount
  *below* the cumulative value makes withholding fall for some raise, and a base amount *above* it
  (with a non-negative rate) makes net pay fall for some raise.

So the mechanical identity "base = cumulative tax at the bracket start" is exactly what is needed
for both monotonicity properties. See `Witnesses.lean` for the IRS rows that violate it.

See lean-frontiers/irs-withholding/RESULT.md.
-/
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Order.Basic
import Mathlib.Algebra.Order.Field.Basic

namespace IRSWithholding

/-- One row of a percentage-method schedule. -/
structure Row where
  A : ℚ
  C : ℚ
  D : ℚ

/-- The amount row `r` gives at wage `x`. -/
def Row.val (r : Row) (x : ℚ) : ℚ := r.C + r.D * (x - r.A)

@[simp] theorem Row.val_A (r : Row) : r.val r.A = r.C := by simp [Row.val]

theorem Row.val_mono {r : Row} (h : 0 ≤ r.D) {x y : ℚ} (hxy : x ≤ y) : r.val x ≤ r.val y := by
  unfold Row.val; nlinarith

theorem Row.net_mono {r : Row} (h : r.D ≤ 1) {x y : ℚ} (hxy : x ≤ y) :
    x - r.val x ≤ y - r.val y := by
  unfold Row.val; nlinarith

/-- Evaluate a schedule (rows listed by increasing `A`): use the last row with `A ≤ x`. -/
def eval : List Row → ℚ → ℚ
  | [], _ => 0
  | [r], x => r.val x
  | r :: s :: rest, x => if x < s.A then r.val x else eval (s :: rest) x

/-- Thresholds strictly increase. -/
def Sorted : List Row → Prop
  | [] => True
  | [_] => True
  | r :: s :: rest => r.A < s.A ∧ Sorted (s :: rest)

/-- Each base amount is the amount the previous row reaches at the bracket start. -/
def Cumulative : List Row → Prop
  | [] => True
  | [_] => True
  | r :: s :: rest => s.C = r.val s.A ∧ Cumulative (s :: rest)

/-- At its own threshold a sorted schedule uses its first row. -/
theorem eval_head (s : Row) (rest : List Row) (hs : Sorted (s :: rest)) :
    eval (s :: rest) s.A = s.C := by
  cases rest with
  | nil => simp [eval]
  | cons t rest =>
    simp only [eval]
    have : s.A < t.A := hs.1
    simp [this]

/-- **Cumulative bases give monotone withholding.** -/
theorem eval_mono : ∀ (L : List Row) (r : Row), L.head? = some r →
    Sorted L → Cumulative L → (∀ q ∈ L, 0 ≤ q.D) →
    ∀ x y, r.A ≤ x → x ≤ y → eval L x ≤ eval L y
  | [], _, h, _, _, _, _, _, _, _ => by simp at h
  | [q], r, h, _, _, hD, x, y, _, hxy => by
    simp only [List.head?_cons, Option.some.injEq] at h
    subst h
    simp only [eval]
    exact Row.val_mono (hD _ (by simp)) hxy
  | q :: s :: rest, r, h, hS, hC, hD, x, y, hx, hxy => by
    simp only [List.head?_cons, Option.some.injEq] at h
    subst h
    have hS' : Sorted (s :: rest) := hS.2
    have hC' : Cumulative (s :: rest) := hC.2
    have hD' : ∀ q ∈ s :: rest, 0 ≤ q.D := fun q hq => hD q (List.mem_cons_of_mem _ hq)
    have hq0 : 0 ≤ q.D := hD q (by simp)
    have IH := eval_mono (s :: rest) s (by simp) hS' hC' hD'
    simp only [eval]
    by_cases hy : y < s.A
    · have hx' : x < s.A := lt_of_le_of_lt hxy hy
      simp [hx', hy]
      exact Row.val_mono hq0 hxy
    · by_cases hx' : x < s.A
      · simp only [hx', hy, ite_true, ite_false]
        have h1 : q.val x ≤ q.val s.A := Row.val_mono hq0 (le_of_lt hx')
        have h2 : eval (s :: rest) s.A ≤ eval (s :: rest) y :=
          IH s.A y le_rfl (le_of_not_gt hy)
        rw [eval_head s rest hS'] at h2
        rw [hC.1] at h2
        linarith
      · simp only [hx', hy, ite_false]
        exact IH x y (le_of_not_gt hx') hxy

/-- **Cumulative bases and rates at most 100% give monotone net pay.** -/
theorem net_mono : ∀ (L : List Row) (r : Row), L.head? = some r →
    Sorted L → Cumulative L → (∀ q ∈ L, q.D ≤ 1) →
    ∀ x y, r.A ≤ x → x ≤ y → x - eval L x ≤ y - eval L y
  | [], _, h, _, _, _, _, _, _, _ => by simp at h
  | [q], r, h, _, _, hD, x, y, _, hxy => by
    simp only [List.head?_cons, Option.some.injEq] at h
    subst h
    simp only [eval]
    exact Row.net_mono (hD _ (by simp)) hxy
  | q :: s :: rest, r, h, hS, hC, hD, x, y, hx, hxy => by
    simp only [List.head?_cons, Option.some.injEq] at h
    subst h
    have hS' : Sorted (s :: rest) := hS.2
    have hC' : Cumulative (s :: rest) := hC.2
    have hD' : ∀ q ∈ s :: rest, q.D ≤ 1 := fun q hq => hD q (List.mem_cons_of_mem _ hq)
    have hq1 : q.D ≤ 1 := hD q (by simp)
    have IH := net_mono (s :: rest) s (by simp) hS' hC' hD'
    simp only [eval]
    by_cases hy : y < s.A
    · have hx' : x < s.A := lt_of_le_of_lt hxy hy
      simp only [hx', hy, ite_true]
      exact Row.net_mono hq1 hxy
    · by_cases hx' : x < s.A
      · simp only [hx', hy, ite_true, ite_false]
        have h1 : x - q.val x ≤ s.A - q.val s.A := Row.net_mono hq1 (le_of_lt hx')
        have h2 : s.A - eval (s :: rest) s.A ≤ y - eval (s :: rest) y :=
          IH s.A y le_rfl (le_of_not_gt hy)
        rw [eval_head s rest hS'] at h2
        rw [hC.1] at h2
        linarith
      · simp only [hx', hy, ite_false]
        exact IH x y (le_of_not_gt hx') hxy

/-- **A base amount below the cumulative value makes withholding fall.** If the next row starts
with a base `s.C` smaller than what row `q` reaches at `s.A`, then some wage `x < s.A` in row `q`
has strictly more withholding than the wage `s.A`. -/
theorem not_mono_of_drop (q s : Row) (rest : List Row) (hS : Sorted (q :: s :: rest))
    (hq : 0 ≤ q.D) (hdrop : s.C < q.val s.A) :
    ∃ x, q.A ≤ x ∧ x < s.A ∧ eval (q :: s :: rest) s.A < eval (q :: s :: rest) x := by
  have hlt : q.A < s.A := hS.1
  set J := q.val s.A - s.C with hJ
  have hJpos : 0 < J := by linarith
  set e := min (s.A - q.A) (J / (q.D + 1)) with he
  have he1 : e ≤ s.A - q.A := min_le_left _ _
  have he2 : e ≤ J / (q.D + 1) := min_le_right _ _
  have hepos : 0 < e := lt_min (by linarith) (div_pos hJpos (by linarith))
  refine ⟨s.A - e, by linarith, by linarith, ?_⟩
  have hx : s.A - e < s.A := by linarith
  simp only [eval, hx, ite_true, lt_irrefl, ite_false]
  rw [eval_head s rest hS.2]
  -- q.val (s.A - e) = q.val s.A - q.D * e  and  q.D * e < J
  have hDe : q.D * e < J := by
    have h3 : q.D * e ≤ q.D * (J / (q.D + 1)) := mul_le_mul_of_nonneg_left he2 hq
    have h4 : q.D * (J / (q.D + 1)) < J := by
      rw [mul_div_assoc', div_lt_iff₀ (by linarith)]
      nlinarith
    linarith
  unfold Row.val at *
  linarith

/-- **A base amount above the cumulative value makes net pay fall** (for any non-negative rate):
some wage `x < s.A` has strictly higher net pay than the wage `s.A`. -/
theorem net_not_mono_of_rise (q s : Row) (rest : List Row) (hS : Sorted (q :: s :: rest))
    (hq0 : 0 ≤ q.D) (hrise : q.val s.A < s.C) :
    ∃ x, q.A ≤ x ∧ x < s.A ∧
      s.A - eval (q :: s :: rest) s.A < x - eval (q :: s :: rest) x := by
  have hlt : q.A < s.A := hS.1
  set J := s.C - q.val s.A with hJ
  have hJpos : 0 < J := by linarith
  set e := min (s.A - q.A) (J / 2) with he
  have he1 : e ≤ s.A - q.A := min_le_left _ _
  have he2 : e ≤ J / 2 := min_le_right _ _
  have hepos : 0 < e := lt_min (by linarith) (by linarith)
  refine ⟨s.A - e, by linarith, by linarith, ?_⟩
  have hx : s.A - e < s.A := by linarith
  simp only [eval, hx, ite_true, lt_irrefl, ite_false]
  rw [eval_head s rest hS.2]
  have : (1 - q.D) * e < J := by nlinarith
  unfold Row.val at *
  nlinarith

end IRSWithholding
