# RESULT: does EPA's design-value rule always give one well-defined answer?

Date 2026-12-12. Texts come from the eCFR (40 CFR Part 50 as of 2026-12-01): App. N (PM2.5),
App. U (2015 O3), App. P (2008 O3), App. S (NO2) and App. T (SO2). All arithmetic is exact
(Python `fractions`, integer tenths of µg/m³ and ppb). The Lean 4 + Mathlib proofs are in
`formal/Formal/DesignValues/{RankTable,PM25,Ozone,NO2SO2}.lean`: 36 theorems, no `sorry`, no
`native_decide`, and each file is checked with `lake env lean`.

**Short answer: no.**

- **PM2.5.** The App. N rule is not monotone. Raising a single hourly value by 0.1 µg/m³ can
  turn a violation into attainment.
- **Substitution tests.** Neither of its two "very conservative" substitution tests is
  conservative.
- **A polluted incomplete year certifies attainment.** On EPA's own published design values,
  the validity of *attaining* DVs depends on the incomplete year being *polluted*. When the
  incomplete year exceeded the level, EPA listed the attaining DV as valid in 22 of 22 cases.
  When it did not, the DV was invalid in 143 of 143 cases.
- **NO2 and SO2.** Their appendices contain wording gaps exactly at the level.
- **Ozone.** The ozone design value itself is monotone, but its validity is not. The value of
  a sparse 8-hour average is not defined by the text.

## A. Real-world finding (EPA's published DV tables, three report cycles)

Sources are the 2021-23, 2022-24 and 2023-25 PM2.5 design-value spreadsheets from EPA
air-trends, site-level Tables 5a/5b. Scripts: `src/scan_exceed.py`, `src/scan_contrast.py`,
`src/robustness.py`.

| # | Finding | Evidence |
|---|---|---|
| A1 | **22 published, valid PM2.5 DVs at or below the level (12 sites) rest on an incomplete year.** That year has a quarter with 1-49 % capture, so the max-substitution test is barred (4.1(c)(ii), 4.2(c)(i)). It is valid only through the clause of 4.1(b)/4.2(b) that validates a year whose own mean or P98 *exceeds* the level. Sites: Lansing-Filley MI (both standards, all three cycles), Andersen School MN, Ramsey Health Center MN, St. Louis Park MN, Seattle 10th & Weller WA, Adams Co. CO, Lee Vining CA, Killens Pond DE, Detroit Stellantis MI, Five Points OH, Inland Port UT, Gillette WY. | `work/exceedance_validated_instances.txt` |
| A2 | **Contrast group.** Take the same configuration (exactly one incomplete year, a quarter at 1-49 %, ≥11 samples per quarter for the annual standard) but with that year's own statistic at or below the level. All **143 of 143** such DVs are published as *invalid*. EPA's validity flag therefore depends on the incomplete year being dirty. A cleaner year would have left these sites with no valid DV, so pollution certifies attainment. | `work/contrast_group.txt`; Lean `w2_lansing_published`, `w2_cleaner_is_invalid`, `w2_raise_to_attain`, `w2_lansing_annual` |
| A3 | **Two of these DVs sit exactly at the 2024 annual standard (9.0 µg/m³).** Ramsey Health Center 2021-23 is 9.0078 and Andersen School 2023-25 is 9.0430. For Andersen, if the 52 unmonitored days of Q3 2023 had averaged just **0.15 µg/m³** more than the 40 monitored days, the DV would round to 9.1, a violation. For Ramsey the figure is 0.83 µg/m³ (19 missing days of Q4 2021). | `work/robustness.txt`; Lean `w2_andersen_annual`, `w2_andersen_fragile` |
| A4 | **EPA compares the unrounded annual mean in 4.1(b).** St. Louis Park 2021 has a mean of 9.0469: it is > 9.0 unrounded but rounds to 9.0. The year was treated as valid, so EPA compared the unrounded mean. The parenthetical "(rounded according to … 4.3)" in 4.1(b) admits the other reading, under which the 2021-23 DV of 8.4 would be invalid. | Lean `w5_stlouispark` |
| A5 | **DVs are published for site-periods missing a whole year.** EPA prints them as the mean of the two available years: 115 annual and 115 24-h DVs in the 2023-25 file, and 2 annual DVs across the three cycles are *valid* (Ascarate Park TX, 14.6; Village Hall IL 2022-24, 11.0). App. N Eq. 3 averages three annual means and does not define this. Both are on the violation side, so this is minor. | `work/missing_year_dvs.txt` |

**Interpretation.** Read literally, the 4.1(b)/4.2(b) text does make these years valid, so
EPA's tables follow the letter of the rule. The point is that the rule, read that way, lets an
exceedance stand in for missing data on the attainment side. That is exactly the situation in
which the maximum-substitution test (barred here) was meant to be required. Caveat: EPA could
have exercised discretion under 4.1(d)/4.2(d). The spreadsheets carry no footnote saying so,
and the 22/22 versus 0/143 pattern is what the literal clause predicts.

## B. Exact synthetic witnesses (all data obey every App. N/U rule; Lean-certified)

| # | Finding | Lean |
|---|---|---|
| B1 | **Non-monotone (PM 24-h).** A continuous monitor with 300 creditable days and six days at 80.0 µg/m³ has a day D with 17 hours. Raising one hour by 0.1 µg/m³ makes D valid (zero-substituted mean 35.5): cn goes 300 → 301, the Table 1 rank goes 6 → 7, and P98 goes 80.0 → 35.5. The valid DV goes **40 → 25 (violation → attainment)**, or 40 → 30 if D's value uses the 17-hour divisor. | `w1_*` |
| B2 | **Max-substitution test lowers the statistic.** A year with Q3 at 65 % has P98 = 40.0 (rank 7). Filling the 32 missing days with the 3-year Q3 maximum (15.0) and counting them in cn (rank 8) gives a TDV-year of **15.0**. With other years at 34.0: DV 36 (valid by 4.2(b), a violation) but TDVmax 28 ≤ 35, which 4.2(c)(i) "deems … met": two verdicts. If the substituted days are not counted in cn, TDV = DV. The text does not say which. | `w3_*` |
| B3 | **Min-substitution test raises the statistic.** Year 1 has an empty Q1, and Eq. 2 averages only the quarters with data. Putting 11 copies of the lowest Q1 value (16.0, from the dirty season of other years) into Q1 raises the DV **8.3 → TDVmin 9.2 > 9.0**. The heading of 4.1(c)(i) ("a DV that is above the level") excludes the case, but its procedure sentence says "deemed … violated". Under one reading the result is undetermined, under the other a violation. AQS documentation follows the heading. | `w4_min_test_raises` |
| B4 | **Ozone: validity is non-monotone.** In a 184-day season, raising one hour of a 5-hour day by 0.001 ppm (sum 0.567 → 0.568) makes that day valid (max 0.071 > 0.070). Year 3 goes from 137/184 (74.5 %) to 138/184 (75 %) valid days, and **"no valid DV" (0.066) becomes valid attainment (0.066)**. Holds under both divisor readings. | `o1_*` |
| B5 | **Ozone: undefined value.** App. U 3(b) says when an 8-h average with ≤5 hours is *valid*, not what its value is. On the same data, divisor 8 (the AQS dictionary convention) gives DV **0.067 (attain)** and divisor 5 gives **0.081 (violate)**. | `o2_*` |
| B6 | **App. S (NO2) gap at 100 ppb.** The NAAQS is met at DV ≤ 100, but incomplete DVs are validated only if "above" 100 or "below" 100. An incomplete DV of exactly 100 ppb can never be validated, for any test DV. | `s1_gap` |
| B7 | **App. T (SO2) internal contradiction.** (ii)(A) says "a test design value that is below the level", while (ii)(B) says "less than or equal to the level". At a TDV of exactly 75 ppb (1-h) or 10 ppb (annual secondary) the sentences disagree. | `t1_*` |

## C. Rank tables and definitions

- **C1 (Lean `tableN_eq_ceil`, `tableT_eq_ceil`).** App. N/S Table 1 is ⌈cn/50⌉ and App. T
  Table 1 is ⌈cn/100⌉, for every cn in 1..366. The tables are internally consistent.
- **C2 (Lean `literal_def_selects_min`, `literal_vs_table_example`).** App. N defines the 98th
  percentile as "the smallest daily value … below which no more than 98 percent of all daily
  values fall". Read literally, this selects the **minimum** of the data. Two repairs match
  Table 1 exactly: "the *largest* such value", or "the smallest value exceeded by fewer than
  2 %". The textbook rank ⌊0.02n⌋+1 differs from Table 1 at n = 50, 100, …, 350
  (`textbook_rank_differs`). The definition also counts *all* daily values, while the table
  uses creditable ones. This is wording; it is harmless in practice because Table 1 governs.

## D. Strategic non-sampling within the completeness rules (exact bounds)

These figures come from `src/witnesses.py` W10, using App. N's rounded capture rates.

| Schedule | Samples that can be skipped while every quarter stays "complete" (≥75 % after rounding) | P98 rank | Effect on P98 |
|---|---|---|---|
| Daily, non-leap year | 22+23+23+23 = 91 | 8 → 6 | can become the **97th-highest** true day instead of the 8th |
| 1-in-3 | 28 | 3 → 2 | can become the 30th-highest |
| 1-in-6 | 13 | 2 → 1 | can become the 14th-highest |

For ozone (App. U), a DV ≤ level needs 90 % completeness on average and 75 % in each year.
With a 184-day season, up to 46 days can be skipped in one year and 55 in total. That replaces
the 4th-highest value by the (4+r)th. This quantifies the known strategic-shutdown concern
(Mu, Rubin & Zou) at the rule level; the observation is modest.

## E. Checked and found sound, or trivia (reported honestly)

- **Ozone DV value is monotone** in the hourly values (8-h means, truncation, maxima, 4th-highest
  and the mean are all monotone; the argument is in the paper and is not formalised in Lean). Only validity is non-monotone (B4).
- **The App. U 0.567 ppm equivalence needs truncation, and EPA's 2015 preamble says so.** Not a
  finding.
- **The worked examples in App. U and App. P recompute exactly** (0.065666→0.065, 0.073333→0.073,
  0.075666→0.075, 0.096333→0.096).
- **The PM 24-h rounding tie is handled half-up in practice.** Killens Pond 2021-23 is exactly
  22.5 and is published as 23.
- **Ozone completeness percentages.** App. U does not say whether they are rounded; EPA prints
  integers. Eight published valid DVs have displayed yearly percentages averaging 89.67 %. The
  printed table cannot settle this, so it is trivia.
- **AQS documentation.** It lists half-MDL substitution for incomplete 8-h ozone (App. P),
  whereas App. U prescribes zero. The Workfile PDF has copy errors in field descriptions. These
  are documentation issues only.

## Files

- **Text and data:** `dl/part50.xml` (eCFR), `dl/epa/*.xlsx` (EPA DV reports), `dl/fr/`
  (2013 PM, 2015 O3 and 2024 PM preambles).
- **Scripts:** `src/xml2txt.py`, `src/xlsx.py` (stdlib reader), `src/witnesses.py`,
  `src/scan_exceed.py`, `src/scan_contrast.py`, `src/scan_missing_year.py`,
  `src/robustness.py`, `src/scan_o3.py`.
- **Paper:** `paper/main.tex`, `paper/refs.bib`, `paper/main.pdf`.
- **Notification draft:** `NOTIFY.md` (not sent).
