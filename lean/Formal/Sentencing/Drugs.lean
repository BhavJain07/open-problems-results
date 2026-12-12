/-
# US Sentencing Guidelines §2D1.1 (2026 Manual): Drug Quantity Table vs Drug Conversion Tables

Thresholds are the lower bounds ("at least") of each base offense level, transcribed from the
official PDF; a quantity q has level L iff q ≥ lower(L) and q < lower(next level up).

Results:
* `crack_short`: at every one of the 13 crack thresholds, threshold × 3,571 g/g lies strictly
  below the converted-drug-weight (CDW) threshold of the same level, which equals
  threshold × 100,000/28 exactly (`crack_exact_ratio`).
* `crack_combination_lowers`: crack at a threshold alone gets level L; adding a second drug whose
  CDW is below the slack gives L − 2 (for every threshold from level 14 to 38).
  Concrete case `crack_25kg`: 25.2 kg crack → 38; plus 1 g heroin → 36.
* `hashish_mismatch`: hashish and hashish oil × their factors (5, 50) match the CDW thresholds at
  every level except level 16 (5 kg / 500 g instead of 4 kg / 400 g).
* `fluni_mismatch`: flunitrazepam units × 16 g match except at levels 10 and 12 (156, 312 units).
* `caps_readings`: the Schedule IV/V cap provisos read as written vs as applied in Note 8(C)(iv).
-/
import Mathlib.Tactic.Linarith

namespace Sentencing.Drugs

/-- Level from a descending list of (level, lower bound). -/
def levelOf : List (Nat × Nat) → Nat → Nat
  | [], _ => 0
  | (L, lo) :: rest, q => if lo ≤ q then L else levelOf rest q

def crackMg : List (Nat × Nat) := [(38, 25200000), (36, 8400000), (34, 2800000), (32, 840000),
  (30, 280000), (28, 196000), (26, 112000), (24, 28000), (22, 22400), (20, 16800), (18, 11200),
  (16, 5600), (14, 2800), (12, 0)]

def cdwG : List (Nat × Nat) := [(38, 90000000), (36, 30000000), (34, 10000000), (32, 3000000),
  (30, 1000000), (28, 700000), (26, 400000), (24, 100000), (22, 80000), (20, 60000), (18, 40000),
  (16, 20000), (14, 10000), (12, 5000), (10, 2500), (8, 1000), (6, 0)]

def hashG : List (Nat × Nat) := [(38, 18000000), (36, 6000000), (34, 2000000), (32, 600000),
  (30, 200000), (28, 140000), (26, 80000), (24, 20000), (22, 16000), (20, 12000), (18, 8000),
  (16, 5000), (14, 2000), (12, 1000), (10, 500), (8, 200), (6, 0)]

def hashOilG : List (Nat × Nat) := [(38, 1800000), (36, 600000), (34, 200000), (32, 60000),
  (30, 20000), (28, 14000), (26, 8000), (24, 2000), (22, 1600), (20, 1200), (18, 800), (16, 500),
  (14, 200), (12, 100), (10, 50), (8, 20), (6, 0)]

def fluniU : List (Nat × Nat) := [(38, 5625000), (36, 1875000), (34, 625000), (32, 187500),
  (30, 62500), (28, 43750), (26, 25000), (24, 6250), (22, 5000), (20, 3750), (18, 2500),
  (16, 1250), (14, 625), (12, 312), (10, 156), (8, 0)]

/-- CDW lower bound of a level, in grams. -/
def cdwAt (L : Nat) : Nat := ((cdwG.filter (fun p => p.1 = L)).headD (0, 0)).2

/-- CDW lower bound in mg (1 g crack = 3,571 g CDW, so 1 mg crack = 3,571 mg CDW). -/
def cdwMg : List (Nat × Nat) := cdwG.map (fun p => (p.1, 1000 * p.2))

/-! ## Crack -/

theorem crack_short : (crackMg.all fun p => p.2 = 0 ∨ 3571 * p.2 < 1000 * cdwAt p.1) = true := by
  decide +kernel

theorem crack_exact_ratio :
    (crackMg.all fun p => p.2 = 0 ∨ 28 * 1000 * cdwAt p.1 = 100000 * p.2) = true := by
  decide +kernel

/-- Slack (mg of CDW) between the converted crack threshold and the CDW threshold. -/
def slackMg (p : Nat × Nat) : Nat := 1000 * cdwAt p.1 - 3571 * p.2

theorem crack_combination_lowers :
    ((crackMg.filter (fun p => p.2 ≠ 0)).all fun p =>
      levelOf crackMg p.2 = p.1 ∧ levelOf cdwMg (3571 * p.2 + (slackMg p - 1)) = p.1 - 2) = true := by
  decide +kernel

/-- 25.2 kg of crack alone: level 38. With 1 g of heroin (1 kg CDW = 10^6 mg): level 36. -/
theorem crack_25kg : levelOf crackMg 25200000 = 38 ∧
    levelOf cdwMg (3571 * 25200000 + 1000000) = 36 := by decide +kernel

/-- 28 g of crack alone: level 24. With 10 g of marihuana (10 g CDW): level 22. -/
theorem crack_28g : levelOf crackMg 28000 = 24 ∧ levelOf cdwMg (3571 * 28000 + 10000) = 22 := by
  decide +kernel

/-- The slack at 25.2 kg is 10.8 kg of CDW (e.g. 10.8 g heroin, 54 g cocaine, 10.8 kg marihuana). -/
theorem crack_25kg_slack : slackMg (38, 25200000) = 10800000 := by decide +kernel

/-! ## Hashish, hashish oil, flunitrazepam -/

theorem hashish_mismatch :
    (hashG.filter fun p => 5 * p.2 ≠ cdwAt p.1) = [(16, 5000)] ∧
    (hashOilG.filter fun p => 50 * p.2 ≠ cdwAt p.1) = [(16, 500)] := by decide +kernel

/-- 4.5 kg of hashish alone: level 14; the same hashish as CDW (22.5 kg) in a combination: 16. -/
theorem hashish_45 : levelOf hashG 4500 = 14 ∧ levelOf cdwG (5 * 4500) = 16 := by decide +kernel

theorem fluni_mismatch :
    (fluniU.filter fun p => p.2 ≠ 0 ∧ 16 * p.2 ≠ cdwAt p.1) = [(12, 312), (10, 156)] := by decide +kernel

/-- 312 units of flunitrazepam alone: level 12. Plus 100 Schedule IV tablets (6.25 g CDW): level 10.
(Values in units of 1/100 mg.) -/
theorem fluni_312 : levelOf fluniU 312 = 12 ∧
    levelOf (cdwG.map fun p => (p.1, 100000 * p.2)) (312 * 16 * 100000 + 100 * 6250) = 10 := by
  decide +kernel

/-! ## Schedule III/IV/V caps (Note 8(B), provisos to Note 8(D), example 8(C)(iv)) -/

/-- Converted drug weight in units of 1/100 mg: Schedule III unit = 1 g, IV = 0.0625 g,
V = 0.00625 g. Caps: V ≤ 2.49 kg; text: IV+V ≤ 9.99 kg; III+IV+V ≤ 79.99 kg. -/
def capText (s3 s4 s5 : Nat) : Nat :=
  min (100000 * s3 + min (6250 * s4 + min (625 * s5) 249000000) 999000000) 7999000000

/-- As applied in Note 8(C)(iv): IV alone ≤ 9.99 kg, V ≤ 2.49 kg, no combined IV+V cap. -/
def capExample (s3 s4 s5 : Nat) : Nat :=
  min (100000 * s3 + min (6250 * s4) 999000000 + min (625 * s5) 249000000) 7999000000

def cdwC : List (Nat × Nat) := cdwG.map (fun p => (p.1, 100000 * p.2))

theorem caps_readings :
    levelOf cdwC (capText 0 160000 400000) = 12 ∧ levelOf cdwC (capExample 0 160000 400000) = 14 ∧
    levelOf cdwC (capText 50000 160000 400000) = 18 ∧
    levelOf cdwC (capExample 50000 160000 400000) = 20 := by decide +kernel

/-- Note 8(C)(iv) states "88.48 kilograms" before the final cap; the proviso text gives 85.99. -/
theorem example_iv : 100000 * 76000 + min (6250 * 200000) 999000000 + min (625 * 600000) 249000000
      = 8848000000 ∧ capText 76000 200000 600000 = 7999000000 ∧
    100000 * 76000 + min (6250 * 200000 + min (625 * 600000) 249000000) 999000000 = 8599000000 := by
  decide +kernel

/-! ## Published examples in Note 8(A) and 8(C) -/

theorem note8A_oxymorphone : levelOf cdwG (100 * 5000) = 26 := by decide
theorem note8C_i : levelOf cdwG (70 * 1000 + 25000) = 22 := by decide      -- PCP 70 g + LSD 250 mg
theorem note8C_ii : levelOf cdwG (500 + 625) = 8 := by decide               -- 500 g marihuana + diazepam
theorem note8C_iii : levelOf cdwMg (80000 * 200 + 2000 * 3571) = 16 := by decide +kernel  -- cocaine + crack

/-- 2025 Concluding Commentary to Part D, Example 2: 230 g + 150 g cocaine and 75 g heroin
= 46 + 30 + 75 = 151 kg CDW, level 24. -/
theorem example2_2025 : 230 * 200 + 150 * 200 + 75 * 1000 = 151000 ∧
    levelOf cdwG (230 * 200 + 150 * 200 + 75 * 1000) = 24 := by decide

end Sentencing.Drugs
