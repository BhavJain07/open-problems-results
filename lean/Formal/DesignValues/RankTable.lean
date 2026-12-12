/-
# 40 CFR Part 50: the 98th/99th-percentile rank tables (App. N Table 1, App. S Table 1, App. T Table 1)

* `tableN` is Table 1 of Appendix N (and, identically, of Appendix S), row by row as printed;
  `tableT` is Table 1 of Appendix T.
* R1  Table N = ⌈cn/50⌉ and Table T = ⌈cn/100⌉ for every creditable count 1 ≤ cn ≤ 366.
* R2  The common textbook rank ⌊0.02·n⌋+1 disagrees with Table N exactly at the multiples of 50.
* R3  The App. N definition ("the smallest daily value ... below which no more than 98 percent of
      all daily values fall"), read literally, is satisfied by the minimum of the data, so it
      selects the minimum (`literal_def_selects_min`).
* R4  Rank inflation: one more creditable sample at cn = 50j moves the rank from j to j+1.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

namespace DesignValues.RankTable

/-- App. N / App. S Table 1, transcribed row by row. Returns 0 outside 1..366. -/
def tableN (cn : ℕ) : ℕ :=
  if 1 ≤ cn ∧ cn ≤ 50 then 1 else if 51 ≤ cn ∧ cn ≤ 100 then 2
  else if 101 ≤ cn ∧ cn ≤ 150 then 3 else if 151 ≤ cn ∧ cn ≤ 200 then 4
  else if 201 ≤ cn ∧ cn ≤ 250 then 5 else if 251 ≤ cn ∧ cn ≤ 300 then 6
  else if 301 ≤ cn ∧ cn ≤ 350 then 7 else if 351 ≤ cn ∧ cn ≤ 366 then 8 else 0

/-- App. T Table 1 (99th percentile of daily maximum 1-hour SO2). -/
def tableT (cn : ℕ) : ℕ :=
  if 1 ≤ cn ∧ cn ≤ 100 then 1 else if 101 ≤ cn ∧ cn ≤ 200 then 2
  else if 201 ≤ cn ∧ cn ≤ 300 then 3 else if 301 ≤ cn ∧ cn ≤ 366 then 4 else 0

/-- R1: Table N is exactly the ceiling of cn/50 on its whole domain. -/
theorem tableN_eq_ceil : ∀ cn < 367, 1 ≤ cn → tableN cn = (cn + 49) / 50 := by decide +kernel

/-- R1: Table T is exactly the ceiling of cn/100 on its whole domain. -/
theorem tableT_eq_ceil : ∀ cn < 367, 1 ≤ cn → tableT cn = (cn + 99) / 100 := by decide +kernel

/-- ⌈cn/50⌉ is the rank k with 50(k-1) < cn ≤ 50k, i.e. the k-th largest value is exceeded by
fewer than 2% of the cn values and at least 2% of the values are ≥ it. -/
theorem tableN_bracket : ∀ cn < 367, 1 ≤ cn → 50 * (tableN cn - 1) < cn ∧ cn ≤ 50 * tableN cn := by
  decide +kernel

/-- R2: the textbook rank ⌊cn/50⌋+1 differs from Table N exactly when 50 ∣ cn. -/
theorem textbook_rank_differs : ∀ cn < 367, 1 ≤ cn → (tableN cn ≠ cn / 50 + 1 ↔ cn % 50 = 0) := by
  decide +kernel

/-- R4: one more creditable sample at a multiple of 50 increases the rank by one. -/
theorem rank_jump : ∀ j, 1 ≤ j → j ≤ 7 → tableN (50 * j) = j ∧ tableN (50 * j + 1) = j + 1 := by
  decide +kernel

/-- The literal App. N definition: `v` qualifies if the number of values strictly below `v` is at
most 98% of all values. -/
def litQualifies (l : List ℕ) (v : ℕ) : Prop := 100 * (l.filter (· < v)).length ≤ 98 * l.length

/-- R3: the minimum of the data always qualifies, so "the smallest qualifying daily value" is
the minimum of the data. -/
theorem literal_def_selects_min (l : List ℕ) (m : ℕ) (hm : ∀ x ∈ l, m ≤ x) :
    litQualifies l m := by
  unfold litQualifies
  have : l.filter (· < m) = [] := by
    rw [List.filter_eq_nil_iff]
    intro x hx
    have := hm x hx
    simp only [decide_eq_true_eq]
    omega
  simp [this]

/-- Example with 100 distinct values 1..100: the minimum qualifies under the literal definition
(so "the smallest qualifying value" is 1), while the LARGEST qualifying value is 99, which is the
2nd-highest value, exactly what Table 1 prescribes for cn = 100. -/
theorem literal_vs_table_example :
    litQualifies (List.range' 1 100) 1 ∧ litQualifies (List.range' 1 100) 99 ∧
      ¬ litQualifies (List.range' 1 100) 100 ∧ tableN 100 = 2 := by
  unfold litQualifies; decide +kernel

end DesignValues.RankTable
