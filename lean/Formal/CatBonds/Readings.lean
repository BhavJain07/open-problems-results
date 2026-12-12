/-
  Two-readings witnesses for the earthquake triggers of IBRD CAR Mexico 2024 and Chile 2023, and
  revision cliffs in real USGS ComCat histories.  All proofs `decide +kernel` (exact Int/Nat/Rat).
  Python twin: lean-frontiers/cat-bonds/tools/eq.py; data: cat-bonds/data/raw/*.json, *_history.tsv.
-/
namespace CatBonds.Readings

/-! ### 1. "rounded to the nearest tenth" (Mexico 2024, PT-21) has no tie rule

Mexico 2024: "Magnitude will mean the moment magnitude as reported by the applicable Earthquake
Reporting Source ... and rounded to the nearest tenth".
Chile 2023 (PT-14) adds: "(if the second decimal number is five or greater, then the first decimal
number shall be increased by one ...)" -- i.e. half-up. -/

/-- Nearest tenth, ties up (Chile 2023's explicit rule), result in tenths. -/
def roundUp (x : Rat) : Int := (10 * x + 1/2).floor

/-- Nearest tenth, ties to even (IEEE 754 default / "banker's" rounding), result in tenths. -/
def roundEven (x : Rat) : Int :=
  let y := 10 * x
  let f := y.floor
  if y - f < 1/2 then f else if y - f > 1/2 then f + 1 else if f % 2 == 0 then f else f + 1

/-- Generic witness: Mw 7.25 rounds to 7.3 or 7.2. -/
theorem tie_725 : roundUp (29/4) = 73 ∧ roundEven (29/4) = 72 := by decide +kernel

/-- Real witness in the Mexico 2024 Earthquake Covered Area: USGS ComCat preferred magnitude 5.25 (mw),
2021-06-05T17:55:58.820Z, "11km W of Calipatria, CA" (California is named in the Covered Area clause).
(Below every payout threshold; it shows that two-decimal tie values do occur in the preferred
catalogue: 36 of 1,531 M5+ events in the area have a non-zero hundredths digit.) -/
theorem tie_calipatria : roundUp (21/4) = 53 ∧ roundEven (21/4) = 52 := by decide +kernel

/-! ### 2. Which "moment magnitude"? The 17 July 2026 M7.3 offshore-Chiapas event (us7000t1bu)

ComCat lists, all from source `us`: Mww 7.3 (scalar moment M0 = 1.1E+20 N m, preferred) and Mwc 7.3
(M0 = 1.28E+20 N m); the Class B threshold in that box is reported as Mw 7.4 (25% = USD 17.5m;
Artemis, July 2026).  Two standard conversions from M0 to Mw exist:
  IASPEI (2013), used by USGS:      Mw = (2/3)(log10 M0[N m] - 9.1)
  Hanks-Kanamori (1979), used by Global CMT (the first Back-up Reporting Source):
                                    Mw = (2/3) log10 M0[dyn cm] - 10.7  = (2/3)(log10 M0[N m] - 9.05)
Each statement below is the exact integer form of a bound on log10, obtained by raising both sides of
"M0 >= 10^(1.5 (Mw + c))" to a whole power; e.g. HK Mw >= 7.35 for M0 = 1.28e27 dyn cm
  <=> log10(1.28) >= 0.075 <=> 1.28^40 >= 10^3 <=> 128^40 >= 10^3 * 100^40. -/

/-- Mwc under Hanks-Kanamori: 7.35 <= Mw < 7.45, i.e. it rounds to **7.4** (payout 25%). -/
theorem mwc_hk_rounds_to_74 :
    10 ^ 3 * 100 ^ 40 ≤ (128 : Nat) ^ 40 ∧ (128 : Nat) ^ 40 < 10 ^ 9 * 100 ^ 40 := by decide +kernel

/-- Mwc under IASPEI: 7.25 <= Mw < 7.35, i.e. it rounds to **7.3** (payout 0).
(Lower bound: 1.28 >= 10^(-0.025) since 1.28 >= 1.) -/
theorem mwc_iaspei_rounds_to_73 : (128 : Nat) ^ 8 < 10 * 100 ^ 8 ∧ 100 ≤ 128 := by decide +kernel

/-- Robust to the 3-significant-figure printing of M0: every M0 in [1.275, 1.285)e20 gives HK Mw >= 7.35
and IASPEI Mw < 7.35. -/
theorem mwc_robust_to_M0_printing :
    10 ^ 3 * 1000 ^ 40 ≤ (1275 : Nat) ^ 40 ∧ (1285 : Nat) ^ 8 < 10 * 1000 ^ 8 := by decide +kernel

/-- The preferred Mww (M0 = 1.1e20 N m, printed to 2 s.f.: [1.05, 1.15)e20) rounds to 7.3 under both
conventions (upper bounds: HK 1.15^40 < 10^3, IASPEI 1.15^8 < 10; lower bounds hold as 1.05 >= 1). -/
theorem mww_both_73 : (115 : Nat) ^ 40 < 10 ^ 3 * 100 ^ 40 ∧ (115 : Nat) ^ 8 < 10 * 100 ^ 8 ∧ 100 ≤ 105 := by
  decide +kernel

/-! ### 3. "first report" vs parameters frozen at the Calculation Date (>= 14 days) -/

/-- Depth Condition of Mexico 2024 ("less than or equal to one-hundred twenty (120) kilometers") and
the Deep Depth Range of Chile 2023 ((60 km, 120 km]), applied to the USGS revisions of the
26 May 2019 M8.0 northern-Peru earthquake (us60003sc0): 109.88 km (origin of 2019-05-26T08:14Z)
satisfies it; 122.82 km (2019-05-31T04:54Z, the value in force 14 days after the event) and the
final 122.57 km do not.  (Peru's 2018 bond used different, unpublished, terms and paid 30%.) -/
theorem peru_depth_cliff :
    (10988 : Rat) / 100 ≤ 120 ∧ ¬ ((12282 : Rat) / 100 ≤ 120) ∧ ¬ ((12257 : Rat) / 100 ≤ 120) := by
  decide +kernel

/-- Chiapas 7 Sep 2017 M8.2 (us2000ahv0), USGS depth revisions: 35 km (05:08Z) -> 69.65 km
(05:52Z, in force on day 14 = 22 Sep) -> 56.67 km (3 Oct) -> 47.39 km (27 Oct).  Under Chile-2023-style
depth ranges the event moves from the Shallow range (0, 60] to the Deep range (60, 120] and back. -/
theorem chiapas_depth_band_flips :
    (35 : Rat) ≤ 60 ∧ 60 < (6965 : Rat) / 100 ∧ (6965 : Rat) / 100 ≤ 120 ∧ (5667 : Rat) / 100 ≤ 60 := by
  decide +kernel

/-- Chiapas epicentre: preferred origin latitude 15.0222 N (2017) vs the reviewed 2022 origin 14.97 N:
the epicentre crosses the 15.0 N line, i.e. changes 0.5-degree box on any grid with a line at 15.0 N. -/
theorem chiapas_box_flip : (15 : Rat) ≤ 150222 / 10000 ∧ (1497 : Rat) / 100 < 15 := by decide +kernel

/-- Magnitude history of the same event: 8.0 (05:08Z), 8.4 (05:38Z moment tensor), 8.1 (05:52Z),
8.2 (18 Oct), 8.23 (2022 reviewed `mw` origin; rounds to 8.2 either way). -/
theorem chiapas_mag_8_23 : roundUp (823/100) = 82 ∧ roundEven (823/100) = 82 := by decide +kernel

/-! ### 4. Risk Period in local time vs "Date of Occurrence ... as reported" (USGS reports UTC)

Mexico 2024 Class A: Risk Period from "12:00:00 a.m., Eastern time, on the day after the Issue Date"
(25 Apr 2024 00:00 EDT = 04:00 UTC) "to and including ... 11:59:59 p.m., Pacific time, on April 17,
2028" (= 2028-04-18T06:59:59 UTC).  "Date of Occurrence" means "the date of such Earthquake as reported
by the Earthquake Reporting Source"; an Earthquake Event needs "a Date of Occurrence during the Risk
Period".  Reading I: the origin instant is in the period.  Reading D: the reported (UTC) calendar date
lies between the period's first and last local calendar dates (2024-04-25 .. 2028-04-17).
Times are Unix milliseconds; day = ms / 86 400 000. -/

def startMs : Nat := 1714017600000
def endMs : Nat := 1839653999000
def readingI (t : Nat) : Bool := decide (startMs ≤ t) && decide (t ≤ endMs)
def readingD (t : Nat) : Bool := decide (19838 ≤ t / 86400000) && decide (t / 86400000 ≤ 21291)

/-- 2024-04-25T02:30Z (= 24 Apr 22:30 EDT): outside the period as an instant, inside by reported date. -/
theorem start_window : readingI 1714012200000 = false ∧ readingD 1714012200000 = true := by
  decide +kernel

/-- 2028-04-18T03:00Z (= 17 Apr 20:00 PDT): inside the period as an instant, outside by reported date. -/
theorem end_window : readingI 1839639600000 = true ∧ readingD 1839639600000 = false := by
  decide +kernel

end CatBonds.Readings
