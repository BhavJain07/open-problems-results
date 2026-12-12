/-
# US Sentencing Guidelines: the Sentencing Table (§5A1.1, 2026 Manual) and the pipeline

The table is transcribed from the official PDF (November 1, 2026; identical cells in 2025).
Life imprisonment is encoded as 9999 months. Rows are offense levels 1..43, columns are
Criminal History Categories I..VI.

Results:
* `rule994`: every range satisfies 28 U.S.C. § 994(b)(2): max − min ≤ max(6, min/4), except
  ranges with a minimum of 360 months (30 years), whose maximum may be life.
* `mono_level`, `mono_chc`: minima and maxima are non-decreasing in level and category.
* `overlap_adjacent`: each range overlaps the range one level higher (below 360 months).
* `zones_defined`: every minimum lies in a zone of §5C1.1 (0; 1–9; 10 or 12; ≥ 15).
* `pipeline_mono`: the map (offense level before acceptance, criminal history points) ↦ range,
  through §3E1.1 (−2, −3 at level ≥ 16 with government motion), §4C1.1 (−2 at 0 points when
  eligible), the §5A1.1 note 1 clamping to 1..43 and the category cut points, is monotone.
* `inflation_200`: the rounding rule stated for Amendment 838 maps $200 × 1.36 to $250, not to
  the $300 printed in §§2T3.1 and 5E1.2(c)(3).
-/
import Mathlib.Tactic.Linarith

namespace Sentencing.Table

def life : Nat := 9999

def rows : List (List (Nat × Nat)) := [
  [(0, 6), (0, 6), (0, 6), (0, 6), (0, 6), (0, 6)],
  [(0, 6), (0, 6), (0, 6), (0, 6), (0, 6), (1, 7)],
  [(0, 6), (0, 6), (0, 6), (0, 6), (2, 8), (3, 9)],
  [(0, 6), (0, 6), (0, 6), (2, 8), (4, 10), (6, 12)],
  [(0, 6), (0, 6), (1, 7), (4, 10), (6, 12), (9, 15)],
  [(0, 6), (1, 7), (2, 8), (6, 12), (9, 15), (12, 18)],
  [(0, 6), (2, 8), (4, 10), (8, 14), (12, 18), (15, 21)],
  [(0, 6), (4, 10), (6, 12), (10, 16), (15, 21), (18, 24)],
  [(4, 10), (6, 12), (8, 14), (12, 18), (18, 24), (21, 27)],
  [(6, 12), (8, 14), (10, 16), (15, 21), (21, 27), (24, 30)],
  [(8, 14), (10, 16), (12, 18), (18, 24), (24, 30), (27, 33)],
  [(10, 16), (12, 18), (15, 21), (21, 27), (27, 33), (30, 37)],
  [(12, 18), (15, 21), (18, 24), (24, 30), (30, 37), (33, 41)],
  [(15, 21), (18, 24), (21, 27), (27, 33), (33, 41), (37, 46)],
  [(18, 24), (21, 27), (24, 30), (30, 37), (37, 46), (41, 51)],
  [(21, 27), (24, 30), (27, 33), (33, 41), (41, 51), (46, 57)],
  [(24, 30), (27, 33), (30, 37), (37, 46), (46, 57), (51, 63)],
  [(27, 33), (30, 37), (33, 41), (41, 51), (51, 63), (57, 71)],
  [(30, 37), (33, 41), (37, 46), (46, 57), (57, 71), (63, 78)],
  [(33, 41), (37, 46), (41, 51), (51, 63), (63, 78), (70, 87)],
  [(37, 46), (41, 51), (46, 57), (57, 71), (70, 87), (77, 96)],
  [(41, 51), (46, 57), (51, 63), (63, 78), (77, 96), (84, 105)],
  [(46, 57), (51, 63), (57, 71), (70, 87), (84, 105), (92, 115)],
  [(51, 63), (57, 71), (63, 78), (77, 96), (92, 115), (100, 125)],
  [(57, 71), (63, 78), (70, 87), (84, 105), (100, 125), (110, 137)],
  [(63, 78), (70, 87), (78, 97), (92, 115), (110, 137), (120, 150)],
  [(70, 87), (78, 97), (87, 108), (100, 125), (120, 150), (130, 162)],
  [(78, 97), (87, 108), (97, 121), (110, 137), (130, 162), (140, 175)],
  [(87, 108), (97, 121), (108, 135), (121, 151), (140, 175), (151, 188)],
  [(97, 121), (108, 135), (121, 151), (135, 168), (151, 188), (168, 210)],
  [(108, 135), (121, 151), (135, 168), (151, 188), (168, 210), (188, 235)],
  [(121, 151), (135, 168), (151, 188), (168, 210), (188, 235), (210, 262)],
  [(135, 168), (151, 188), (168, 210), (188, 235), (210, 262), (235, 293)],
  [(151, 188), (168, 210), (188, 235), (210, 262), (235, 293), (262, 327)],
  [(168, 210), (188, 235), (210, 262), (235, 293), (262, 327), (292, 365)],
  [(188, 235), (210, 262), (235, 293), (262, 327), (292, 365), (324, 405)],
  [(210, 262), (235, 293), (262, 327), (292, 365), (324, 405), (360, 9999)],
  [(235, 293), (262, 327), (292, 365), (324, 405), (360, 9999), (360, 9999)],
  [(262, 327), (292, 365), (324, 405), (360, 9999), (360, 9999), (360, 9999)],
  [(292, 365), (324, 405), (360, 9999), (360, 9999), (360, 9999), (360, 9999)],
  [(324, 405), (360, 9999), (360, 9999), (360, 9999), (360, 9999), (360, 9999)],
  [(360, 9999), (360, 9999), (360, 9999), (360, 9999), (360, 9999), (360, 9999)],
  [(9999, 9999), (9999, 9999), (9999, 9999), (9999, 9999), (9999, 9999), (9999, 9999)]
]

theorem rows_len : rows.length = 43 ∧ rows.all (fun r => r.length = 6) := by decide

/-- Range at offense level `L` (1..43) and category `c` (1..6). -/
def rng (L c : Nat) : Nat × Nat := (rows.getD (L - 1) []).getD (c - 1) (0, 0)

theorem spot1 : rng 15 3 = (24, 30) := by decide   -- §5A1.1(a) example
theorem spot2 : rng 20 1 = (33, 41) := by decide   -- §5C1.1 comment. (n.1) example

def ok994 (p : Nat × Nat) : Bool :=
  if p.2 = life then decide (360 ≤ p.1) else decide (4 * (p.2 - p.1) ≤ max 24 p.1)

theorem rule994 : rows.all (fun r => r.all ok994) = true := by decide +kernel

def cells : List (Nat × Nat) := (List.range 43).flatMap (fun i => (List.range 6).map (fun j => (i + 1, j + 1)))

theorem mono_level : (cells.all fun (L, c) =>
    decide (L = 43 ∨ ((rng L c).1 ≤ (rng (L + 1) c).1 ∧ (rng L c).2 ≤ (rng (L + 1) c).2))) = true := by
  decide +kernel

theorem mono_chc : (cells.all fun (L, c) =>
    decide (c = 6 ∨ ((rng L c).1 ≤ (rng L (c + 1)).1 ∧ (rng L c).2 ≤ (rng L (c + 1)).2))) = true := by
  decide +kernel

theorem overlap_adjacent : (cells.all fun (L, c) =>
    decide (L = 43 ∨ 360 ≤ (rng L c).1 ∨ (rng (L + 1) c).1 ≤ (rng L c).2)) = true := by
  decide +kernel

def zoneOk (m : Nat) : Bool := m = 0 ∨ (1 ≤ m ∧ m ≤ 9) ∨ m = 10 ∨ m = 12 ∨ 15 ≤ m

theorem zones_defined : (cells.all fun (L, c) => zoneOk (rng L c).1) = true := by decide +kernel

/-! ## Pipeline -/

/-- Sentencing Table column for a point total. -/
def chc (p : Nat) : Nat :=
  if p ≤ 1 then 1 else if p ≤ 3 then 2 else if p ≤ 6 then 3 else if p ≤ 9 then 4
  else if p ≤ 12 then 5 else 6

theorem chc_mono {a b : Nat} (h : a ≤ b) : chc a ≤ chc b := by unfold chc; split_ifs <;> omega

/-- §3E1.1 with the government motion: −2, and −1 more if the level before (a) is ≥ 16. -/
def accept (L : Nat) : Nat := if 16 ≤ L then L - 3 else L - 2

theorem accept_mono {a b : Nat} (h : a ≤ b) : accept a ≤ accept b := by
  unfold accept; split_ifs <;> omega

/-- The plateau: levels 15 and 16 both end at 13. -/
theorem accept_plateau : accept 15 = 13 ∧ accept 16 = 13 := by decide

/-- §4C1.1: −2 levels when the defendant has 0 points (and meets the other criteria). -/
def zeroPoint (elig : Bool) (p L : Nat) : Nat := if elig ∧ p = 0 then L - 2 else L

/-- §5A1.1 comment. (n.1): clamp to 1..43. -/
def clamp (L : Nat) : Nat := max 1 (min 43 L)

def final (elig : Bool) (L p : Nat) : Nat × Nat := rng (clamp (zeroPoint elig p (accept L))) (chc p)

/-- Table monotonicity, as a statement about all levels 1..43 and categories 1..6. -/
theorem rng_mono_level_succ : ∀ i < 42, ∀ c < 6, (rng (i + 1) (c + 1)).1 ≤ (rng (i + 2) (c + 1)).1 := by
  decide +kernel

theorem rng_mono_chc_succ : ∀ i < 43, ∀ c < 5, (rng (i + 1) (c + 1)).1 ≤ (rng (i + 1) (c + 2)).1 := by
  decide +kernel

theorem rng_mono_level_le (L : Nat) (h1 : 1 ≤ L) (c : Nat) (hc1 : 1 ≤ c) (hc2 : c ≤ 6) :
    ∀ k, L + k ≤ 43 → (rng L c).1 ≤ (rng (L + k) c).1 := by
  intro k
  induction k with
  | zero => intro _; exact le_refl _
  | succ k ih =>
      intro hk
      have := rng_mono_level_succ (L + k - 1) (by omega) (c - 1) (by omega)
      have e1 : L + k - 1 + 1 = L + k := by omega
      have e2 : L + k - 1 + 2 = L + (k + 1) := by omega
      have e3 : c - 1 + 1 = c := by omega
      rw [e1, e2, e3] at this
      exact le_trans (ih (by omega)) this

theorem rng_mono_chc_le (L : Nat) (h1 : 1 ≤ L) (h2 : L ≤ 43) (c : Nat) (hc1 : 1 ≤ c) :
    ∀ k, c + k ≤ 6 → (rng L c).1 ≤ (rng L (c + k)).1 := by
  intro k
  induction k with
  | zero => intro _; exact le_refl _
  | succ k ih =>
      intro hk
      have := rng_mono_chc_succ (L - 1) (by omega) (c + k - 1) (by omega)
      have e1 : L - 1 + 1 = L := by omega
      have e2 : c + k - 1 + 1 = c + k := by omega
      have e3 : c + k - 1 + 2 = c + (k + 1) := by omega
      rw [e1, e2, e3] at this
      exact le_trans (ih (by omega)) this

/-- One more criminal-history point, or one more offense level, never lowers the guideline
minimum (all inputs; eligibility for §4C1.1 is lost once p ≥ 1). -/
theorem pipeline_mono (elig : Bool) (L p L' p' : Nat) (hL : L ≤ L') (hp : p ≤ p') :
    (final elig L p).1 ≤ (final elig L' p').1 := by
  unfold final
  have h1 : clamp (zeroPoint elig p (accept L)) ≤ clamp (zeroPoint elig p' (accept L')) := by
    have := accept_mono hL
    unfold clamp zeroPoint
    cases elig <;> simp <;> (try split_ifs) <;> omega
  have h2 := chc_mono hp
  have a1 : 1 ≤ clamp (zeroPoint elig p (accept L)) := by unfold clamp; omega
  have a2 : clamp (zeroPoint elig p' (accept L')) ≤ 43 := by unfold clamp; omega
  have c1 : 1 ≤ chc p := by unfold chc; split_ifs <;> omega
  have c2 : chc p' ≤ 6 := by unfold chc; split_ifs <;> omega
  obtain ⟨k, hk⟩ := Nat.exists_eq_add_of_le h1
  obtain ⟨j, hj⟩ := Nat.exists_eq_add_of_le h2
  have s1 := rng_mono_level_le _ a1 (chc p) c1 (by omega) k (by omega)
  have s2 := rng_mono_chc_le (clamp (zeroPoint elig p' (accept L'))) (by omega) a2 (chc p) c1
    j (by omega)
  rw [hk, hj]; rw [hk] at s2; omega

/-! ## Amendment 838 rounding rule (amounts ≤ $1,000 → nearest $50) -/

/-- Nearest multiple of `m` of `x / 100` for an amount in cents (ties up). -/
def roundTo (m x100 : Nat) : Nat := ((x100 + 50 * m) / (100 * m)) * m

theorem inflation_200 : roundTo 50 (200 * 136) = 250 := by decide
theorem inflation_500 : roundTo 50 (500 * 136) = 700 := by decide
/-- A nearest-$100 rule would give $300. -/
theorem inflation_200_by100 : roundTo 100 (200 * 136) = 300 := by decide

end Sentencing.Table
