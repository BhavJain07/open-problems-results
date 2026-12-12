/-
# US Sentencing Guidelines: multiple-count rules, 2025 Manual (§3D1.4) vs 2026 Manual (§3D1.1)

Offense levels are natural numbers. A list `ls` holds the offense levels of the Groups (2025)
or of the counts under one §3D1.1(b)-listed guideline (2026).

2025, §3D1.4: one Unit for the most serious Group and for each Group 0–4 levels less serious,
one-half Unit for each Group 5–8 levels less serious, none for 9 or more. Units are counted in
halves (`hu`). Increase: 1 → 0, 1½ → 1, 2 → 2, 2½–3 → 3, 3½–5 → 4, more than 5 → 5.

2026, §3D1.1(b)(2): 2 counts → +2, 3 → +3, 4 or 5 → +4, 6 or more → +5, added to the highest count.

Results:
* `old_add_drop_le_two`, `old_add_drop_two`: under the 2025 rules, adding a Group can lower the
  combined offense level, by at most 2 levels, and 2 is attained.
* `old_raise_drop_le_four`, `old_raise_drop_four`: raising one Group's offense level can lower the
  combined offense level, by at most 4 levels, and 4 is attained (by raising the top Group by 1).
* `new_add_mono`, `new_raise_mono`: the 2026 rule is monotone in both senses.
* `old_le_new`, `new_le_old_add_five`, `old_eq_new_of_close`: for counts under one listed guideline
  the 2026 level is never lower than the 2025 level, at most 5 higher, and equal when every count
  is within 4 levels of the highest.
* `example1_*`: the Commission's own 2025 example (four bank robberies, levels 22, 22, 22, 28)
  gives 31 under the 2025 rules and 32 under the 2026 rule.
-/
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.BigOperators.Group.List

namespace Sentencing.Grouping

/-- Maximum of a list (0 for the empty list). -/
def lmax : List Nat → Nat
  | [] => 0
  | x :: xs => max x (lmax xs)

theorem le_lmax_of_mem {x : Nat} : ∀ {ls : List Nat}, x ∈ ls → x ≤ lmax ls
  | [], h => by simp at h
  | y :: ys, h => by
      rcases List.mem_cons.mp h with h | h
      · subst h; simp [lmax]
      · have := le_lmax_of_mem h; simp [lmax]; omega

theorem lmax_mem : ∀ {ls : List Nat}, ls ≠ [] → lmax ls ∈ ls
  | [], h => absurd rfl h
  | [y], _ => by simp [lmax]
  | y :: z :: zs, _ => by
      have ih := lmax_mem (ls := z :: zs) (by simp)
      simp only [lmax] at ih ⊢
      rcases le_total y (max z (lmax zs)) with h | h
      · rw [max_eq_right h]; exact List.mem_cons_of_mem _ ih
      · rw [max_eq_left h]; exact List.mem_cons_self

/-- Half-units contributed by a Group at level `L` when the most serious Group is at `top`. -/
def hu (top L : Nat) : Nat := if top - L ≤ 4 then 2 else if top - L ≤ 8 then 1 else 0

/-- Total units × 2. -/
def units (ls : List Nat) : Nat := (ls.map (hu (lmax ls))).sum

/-- §3D1.4 table; argument is units × 2. -/
def incOld (u2 : Nat) : Nat :=
  if u2 ≤ 2 then 0 else if u2 = 3 then 1 else if u2 = 4 then 2 else if u2 ≤ 6 then 3
  else if u2 ≤ 10 then 4 else 5

/-- 2025 combined offense level. -/
def combOld (ls : List Nat) : Nat := lmax ls + incOld (units ls)

/-- §3D1.1(b)(2) (2026). -/
def incNew (n : Nat) : Nat :=
  if n ≤ 1 then 0 else if n = 2 then 2 else if n = 3 then 3 else if n ≤ 5 then 4 else 5

/-- 2026 offense level for counts under one (b)-listed guideline. -/
def combNew (ls : List Nat) : Nat := lmax ls + incNew ls.length

theorem incOld_mono {a b : Nat} (h : a ≤ b) : incOld a ≤ incOld b := by
  unfold incOld; split_ifs <;> omega

theorem incOld_le (a : Nat) : incOld a ≤ 5 := by unfold incOld; split_ifs <;> omega

theorem incNew_mono {a b : Nat} (h : a ≤ b) : incNew a ≤ incNew b := by
  unfold incNew; split_ifs <;> omega

theorem incNew_le (a : Nat) : incNew a ≤ 5 := by unfold incNew; split_ifs <;> omega

theorem incOld_two_mul (n : Nat) : incOld (2 * n) = incNew n := by
  unfold incOld incNew; split_ifs <;> omega

theorem hu_le_two (t L : Nat) : hu t L ≤ 2 := by unfold hu; split_ifs <;> omega

theorem hu_mono {t a b : Nat} (h : a ≤ b) : hu t a ≤ hu t b := by
  unfold hu; split_ifs <;> omega

theorem combOld_ge (ls : List Nat) : lmax ls ≤ combOld ls := by unfold combOld; omega

theorem combOld_le (ls : List Nat) : combOld ls ≤ lmax ls + 5 := by
  unfold combOld; have := incOld_le (units ls); omega

/-! ## 2025: adding a Group -/

/-- Adding a Group no more serious than the current top never lowers the level. -/
theorem old_add_below_mono (ls : List Nat) (x : Nat) (hx : x ≤ lmax ls) :
    combOld ls ≤ combOld (x :: ls) := by
  have hm : lmax (x :: ls) = lmax ls := by simp [lmax]; omega
  unfold combOld units
  rw [hm, List.map_cons, List.sum_cons]
  have := incOld_mono (a := (ls.map (hu (lmax ls))).sum)
    (b := hu (lmax ls) x + (ls.map (hu (lmax ls))).sum) (by omega)
  omega

/-- Adding any Group lowers the 2025 combined offense level by at most 2 levels. -/
theorem old_add_drop_le_two (ls : List Nat) (hne : ls ≠ []) (x : Nat) :
    combOld ls ≤ combOld (x :: ls) + 2 := by
  by_cases hx : x ≤ lmax ls
  · have := old_add_below_mono ls x hx; omega
  · push Not at hx
    set m := lmax ls with hmdef
    have hm' : lmax (x :: ls) = x := by simp [lmax]; omega
    have hmem : m ∈ ls := lmax_mem hne
    have hsum : hu x m ≤ (ls.map (hu x)).sum :=
      List.le_sum_of_mem (List.mem_map_of_mem hmem)
    have hxx : hu x x = 2 := by simp [hu]
    have hu_ge : 2 + hu x m ≤ units (x :: ls) := by
      unfold units; rw [hm', List.map_cons, List.sum_cons, hxx]; omega
    have hc : combOld (x :: ls) = x + incOld (units (x :: ls)) := by
      unfold combOld; rw [hm']
    have hold := combOld_le ls
    rw [← hmdef] at hold
    rw [hc]
    by_cases d1 : x - m ≤ 4
    · have hb : hu x m = 2 := by simp [hu, d1]
      have := incOld_mono (a := 4) (b := units (x :: ls)) (by omega)
      have h4 : incOld 4 = 2 := by decide
      omega
    · by_cases d2 : x - m ≤ 8
      · have hb : hu x m = 1 := by simp [hu, d1, d2]
        have := incOld_mono (a := 3) (b := units (x :: ls)) (by omega)
        have h3 : incOld 3 = 1 := by decide
        omega
      · omega

/-! ## 2025: raising one Group's offense level -/

/-- Raising one Group's offense level by `k` lowers the 2025 combined level by at most 4. -/
theorem old_raise_drop_le_four (a k : Nat) (rest : List Nat) :
    combOld (a :: rest) ≤ combOld ((a + k) :: rest) + 4 := by
  by_cases h : a + k ≤ lmax (a :: rest)
  · -- the raised Group stays at or below the top: the top is unchanged, units do not fall
    have hm : lmax ((a + k) :: rest) = lmax (a :: rest) := by
      simp only [lmax] at h ⊢; omega
    unfold combOld units
    rw [hm, List.map_cons, List.map_cons, List.sum_cons, List.sum_cons]
    have := incOld_mono (a := hu (lmax (a :: rest)) a + (rest.map (hu (lmax (a :: rest)))).sum)
      (b := hu (lmax (a :: rest)) (a + k) + (rest.map (hu (lmax (a :: rest)))).sum)
      (by have := hu_mono (t := lmax (a :: rest)) (Nat.le_add_right a k); omega)
    omega
  · push Not at h
    have h1 := combOld_le (a :: rest)
    have h2 := combOld_ge ((a + k) :: rest)
    have h3 : a + k ≤ lmax ((a + k) :: rest) := by simp [lmax]
    omega

/-! ## Witnesses (tightness) -/

def nineAt (L : Nat) : List Nat := List.replicate 9 L

/-- Ten Groups: one at 30, nine at 22 (8 levels below): 5½ Units, +5, level 35. -/
theorem old_ten_groups : combOld (30 :: nineAt 22) = 35 := by decide
/-- Raising the top Group to 31 puts the others 9 levels below: 1 Unit, level 31. -/
theorem old_ten_groups_raised : combOld (31 :: nineAt 22) = 31 := by decide
theorem old_raise_drop_four : combOld (30 :: nineAt 22) = combOld (31 :: nineAt 22) + 4 := by decide
/-- Adding an eleventh Group at level 31 lowers the combined level from 35 to 33. -/
theorem old_add_drop_two : combOld (31 :: 30 :: nineAt 22) + 2 = combOld (30 :: nineAt 22) := by decide
/-- Smallest add-a-count witness: one Group at 30, five at 22 (34); adding 31 gives 33. -/
theorem old_add_drop_one_min :
    combOld [30, 22, 22, 22, 22, 22] = 34 ∧ combOld [31, 30, 22, 22, 22, 22, 22] = 33 := by decide
/-- Smallest raise witness: Groups 30, 26, 22 (2½ Units, 33); raising 30 to 31 gives 32. -/
theorem old_raise_drop_one_min : combOld [30, 26, 22] = 33 ∧ combOld [31, 26, 22] = 32 := by decide

/-- The 2026 rule on the same facts. -/
theorem new_ten_groups : combNew (30 :: nineAt 22) = 35 ∧ combNew (31 :: nineAt 22) = 36 := by decide

/-! ## 2026: monotonicity -/

theorem new_add_mono (ls : List Nat) (x : Nat) : combNew ls ≤ combNew (x :: ls) := by
  unfold combNew
  have h1 : lmax ls ≤ lmax (x :: ls) := by simp [lmax]
  have h2 : incNew ls.length ≤ incNew (ls.length + 1) := incNew_mono (by omega)
  simp only [List.length_cons]; omega

theorem new_raise_mono (a k : Nat) (rest : List Nat) :
    combNew (a :: rest) ≤ combNew ((a + k) :: rest) := by
  unfold combNew; simp only [lmax, List.length_cons]; omega

/-! ## 2025 vs 2026 for counts under one (b)-listed guideline -/

theorem units_le (ls : List Nat) : units ls ≤ 2 * ls.length := by
  unfold units
  generalize lmax ls = t
  induction ls with
  | nil => simp
  | cons y ys ih =>
      simp only [List.map_cons, List.sum_cons, List.length_cons]
      have := hu_le_two t y; omega

theorem old_le_new (ls : List Nat) : combOld ls ≤ combNew ls := by
  unfold combOld combNew
  have := incOld_mono (units_le ls)
  rw [incOld_two_mul] at this; omega

theorem new_le_old_add_five (ls : List Nat) : combNew ls ≤ combOld ls + 5 := by
  unfold combOld combNew; have := incNew_le ls.length; omega

/-- If every count is within 4 levels of the highest, the 2025 and 2026 levels coincide. -/
theorem old_eq_new_of_close (ls : List Nat) (h : ∀ L ∈ ls, lmax ls ≤ L + 4) :
    combOld ls = combNew ls := by
  have hu2 : units ls = 2 * ls.length := by
    unfold units
    have : ∀ L ∈ ls, hu (lmax ls) L = 2 := by
      intro L hL; have := h L hL; unfold hu; split_ifs <;> omega
    generalize hT : lmax ls = t at this
    clear h hT
    induction ls with
    | nil => simp
    | cons y ys ih =>
        simp only [List.map_cons, List.sum_cons, List.length_cons]
        rw [this y List.mem_cons_self, ih (fun L hL => this L (List.mem_cons_of_mem _ hL))]
        omega
  unfold combOld combNew; rw [hu2, incOld_two_mul]

/-- The gap 0..5 is attained at every value (witness lists). -/
theorem gap_attained :
    combNew [100] - combOld [100] = 0 ∧ combNew [100, 95] - combOld [100, 95] = 1 ∧
    combNew [100, 91] - combOld [100, 91] = 2 ∧ combNew [100, 91, 91] - combOld [100, 91, 91] = 3 ∧
    combNew [100, 91, 91, 91] - combOld [100, 91, 91, 91] = 4 ∧
    combNew [100, 91, 91, 91, 91, 91] - combOld [100, 91, 91, 91, 91, 91] = 5 := by decide

/-- Counts under six different guidelines, each its own 2025 Group at level 22: 2025 gives 27,
the 2026 rule (§3D1.1(c),(d): highest level only) gives 22. -/
theorem distinct_guidelines_six : combOld [22, 22, 22, 22, 22, 22] = 27 ∧
    lmax [22, 22, 22, 22, 22, 22] = 22 := by decide

/-! ## The Commission's worked example (2025 Concluding Commentary, Example 1) -/

theorem example1_2025 : combOld [22, 22, 22, 28] = 31 := by decide
theorem example1_2026 : combNew [22, 22, 22, 28] = 32 := by decide
/-- §3D1.4 Background: Groups at 15, 10, 10 give 17. -/
theorem background_2025 : combOld [15, 10, 10] = 17 := by decide

/-! ## §3D1.1(b)(2): which counts are counted? -/

/-- Reading R1 (only the counts in the same-guideline set) vs R2' (every count to which (b)(1)
applies, across guidelines): two robberies at 22 and two assaults at 14, all different victims. -/
def readR1 (sets : List (List Nat)) : Nat := lmax (sets.map combNew)
def readR2 (sets : List (List Nat)) : Nat :=
  lmax (sets.map (fun s => lmax s + incNew (sets.map List.length).sum))

theorem b2_readings : readR1 [[22, 22], [14, 14]] = 24 ∧ readR2 [[22, 22], [14, 14]] = 26 := by decide

/-- Same-victim same-occasion counts inside a (b) set: counting all three counts (+3) vs
counting distinct victim-occasions (+2). -/
theorem same_occasion_readings : 22 + incNew 3 = 25 ∧ 22 + incNew 2 = 24 := by decide

end Sentencing.Grouping
