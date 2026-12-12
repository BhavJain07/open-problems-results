# RESULT: does the AQI people see follow the official formulas, and are the formulas consistent?

Date 2026-12-12. All numbers are exact rationals (Python `fractions`); the IEEE-754 claims are
certified by exact conversion of the doubles (Python floats and Node share binary64). Lean 4 +
Mathlib: `formal/Formal/AQI/{AppendixG,NowCast,International}.lean`, 57 theorems, no `sorry`,
each file checked with `lake env lean`.

Short answer. The **US formula is internally consistent**: the rows of Table 2 are gap-free and
overlap-free on the truncation grid, the index is monotone, and the tie rule can change the
number but never the category (theorems G6, G7; full grid sweep). The **texts around it are
not**: the regulation's own worked example and a TAD worked example give wrong answers. The
**reference implementations diverge** in a few exactly identified places. The **NowCast** is
non-monotone and sensitive to one missing hour. Several **other national indices** have
genuine coverage gaps or overlaps (India, EU, China-2026 at 0) or unstated tie rules (UK).

## A. United States (40 CFR 58 App. G as of 89 FR 16403; TAD EPA-403/B-26-003)

| # | Finding | Evidence |
|---|---|---|
| A1 | §3.4(d) worked example (Equation 4) uses the 2008 8-h O3 row 0.116-0.374 ppm. With Table 2 (0.106-0.200) 0.130 ppm gives 10635/47 = 226.28 -> **226**, so the example's AQI should be 226, not **206**. Same text in eCFR since at least 2017-01-03 (table updated in 2015, example not); re-promulgated 2024. Category unchanged (Very Unhealthy). | Lean `g1_*`; `dl/fr2024.txt` l.18186; `dl/ecfr_appG*.xml` |
| A2 | TAD (2018, 2024, 2026): "1-hr 0.162 ppm -> 148". Eq. 1 = 5752/39 = 147.487 -> **147**. | Lean `g2_*` |
| A3 | Exact .5 ties exist on the grid: 8-h O3 0.072, 0.074, ..., 0.153 ppm (8 points), CO 1.1 and 3.3 ppm, SO2 245 ppb, NO2 77 and 505 ppb (13 in all). "Round to the nearest integer" has no tie rule anywhere (CFR, TAD, AirNow-Tech). The TAD's only tie example (125.5 -> 126) is consistent with both half-up and half-even (126 is even). | Lean `g3_*`; `work/us_audit.txt` |
| A4 | Tie rule never changes the category (rows = categories, both roundings stay in [I_lo, I_hi]). | Lean `g6_*` |
| A5 | Coverage: all rows contiguous on the grid (PM2.5 proven in Lean). Uncovered by design: 8-h O3 > 0.200 ppm (footnote 2), 1-h O3 < 0.125. An implementation that skips truncation meets open gaps such as (9.0, 9.1) µg/m³. No non-monotone step anywhere on the grid (12 857 points swept). | `work/us_audit.txt`; Lean `g7` |
| A6 | Footnote 2 reads "(≤301)" (Federal Register 89 FR 16405), "(>301)" (eCFR), "(≥ 301)" (TAD). Footnote 3 ("AQI values of 200 or greater are calculated with 24-hour SO2") contradicts the 1-h row, which gives exactly 200 at 304 ppb. | Lean `g5_so2_304`; text diff |

## B. AirNow official calculators (airnow.gov `conc-aqi.js`, `aqi-conc.js`, fetched 2026-12-12)

27 210 inputs run in Node against the exact rule (`work/airnow_js_divergences.tsv`):

| # | Finding |
|---|---|
| B1 | **CO 3.3 ppm -> 37**; App. G gives exactly 37.5 -> 38 under half-up *and* half-even. Cause: `(3.3/4.4)*50` in binary64 = 37.49999999999999. IEEE steps certified in Lean (`g4_*`: each double is the unique nearest one). Inputs 3.30-3.39 all affected. All other 12 exact ties are rounded up correctly. |
| B2 | PM10 > 604 µg/m³ and 24-h SO2 > 1004 ppb -> "Out of Range", though footnote 4 (and the file's own comments) say values above 500 use the Hazardous slope; PM2.5, CO, NO2 and 1-h O3 do extrapolate. |
| B3 | 1-h SO2 ≥ 305 ppb: message "AQI values of 201 or greater are calculated with 24-hour SO2" (305-604) or blank (≥ 605); the TAD rule gives 200 when the 24-h value is below 305. |
| B4 | 24-h SO2 still uses the pre-2024 rows 605-804/805-1004 (301-400/401-500) instead of 605-1004 (301-500); no integer input gives a different rounded value (max deviation < 0.5), so harmless. |
| B5 | Inverse calculator: CO above AQI 500 uses anchor 401 (AQI 600 -> 70.5 ppm; footnote 4 gives 60.4); 1-h O3 above 300 uses 404 ppb instead of 405 (AQI 301 -> 0.404 ppm, which the forward calculator maps to 300, Very Unhealthy); 1-h SO2 above 500 references an undefined variable. |
| B6 | No divergence for PM2.5 at all (0-650 µg/m³, 1 and 2 decimals), PM10 ≤ 604, NO2, ozone. |

## C. Open-source libraries

| Library | Finding |
|---|---|
| python-aqi 1.1.0 (41 k downloads/month; rewritten 2026-11-08) | EPA ties rounded half-to-even: O3 0.072/0.076/0.080/0.084/0.153 ppm and CO 1.1 ppm differ from half-up by 1 (0.072 -> 104 vs 105; CO 1.1: 12.5 -> 12 vs 13). CO 3.3 ppm -> **37**, wrong under every tie rule: `Decimal` computes 50/4.4 to 28 digits first, so the value is 37.49999999999999999999999999 (same wrong answer as AirNow, different cause). 1-h SO2 ≥ 305 ppb computed on the 24-h rows (305 -> 201, Very Unhealthy) instead of capped at 200: category differs at 700 grid points. HJ 633-2012/2026: **0 disagreements** in 56 020 points. NowCast matches the AirNow convention exactly. |
| aqicalc 0.0.8.1 (Ambee; 2.8 k/month) | EPA tables are the 2012 ones (PM2.5 Good to 12.0, O3 Good to 0.059): category differs from current App. G at 530 PM2.5 and 30 O3 grid points (e.g. 10 µg/m³: Good vs Moderate). CPCB class: Severe band mapped to (301, 400) and to an infinite breakpoint; any PM2.5 ≥ 251 µg/m³ returns the input string ("400" for 400 µg/m³, which reads as Very Poor instead of Severe); PM2.5 30.5 -> "30.5". |
| chatch/nowcast-aqi (npm) | A valid reading of 0 is treated as missing, and if the 1-hour-ago reading is 0 the weight sum starts from the current *concentration*: [20, 0, 20 x 10] -> 1.46 instead of 15.0. |
| AirMonitor (USFS AirFire, R) | Matches the AirNow convention; clamps w to [0.5, 1] (the TAD clamps only from below). |

## D. NowCast (PM) — exact witnesses (Lean `NowCast.lean`)

| # | Witness (current hour first) |
|---|---|
| D1 non-monotone | [24, 47 x 11]: w = 24/47, NowCast 35.741 -> 35.7 -> AQI 101 (USG). Raise the oldest hour to 48: w = 1/2, NowCast 35.497 -> 35.4 -> **AQI 100 (Moderate)**. |
| D2 one missing hour | [24, 47 x 10, 48] -> 100 Moderate; the same with the 48 missing -> 35.738 -> **101 USG**. Losing the highest reading raises the category. |
| D3 conventions | [12, –, 60 x 10]: skip (AirNow result) 27.99 -> 86 Moderate; printed AirNow-Tech denominator (missing weight kept) 20.99 -> 73; re-index valid readings 35.99 -> **102 USG**. The AirNow-Tech worked example itself: printed formula gives 21.31, stated result 28.41 (skip convention). |
| D4 degenerate | TAD step 3 divides by max: undefined for max = 0 (all-zero or zero/negative data); for max < 0 the weight exceeds 1 ([-1 x 6, -3 x 6] -> w = 3, older hours dominate); TAD step 5 clamps only from below. |
| D5 2-of-3 | Current hour missing is still reported: [–, 12, 80 x 10] -> 45.98 -> 127 USG. |

## E. Other countries

| # | Finding | Lean |
|---|---|---|
| E1 China HJ 633-2026 | Range "1~500", Table 1 "1~50" (2012: "0~50"); Table 3 + round-up give AQI 0 when every value rounds to 0 (≤ 0.5 µg/m³, CO ≤ 0.05 mg/m³): no category. Above the table (PM2.5 > 500, PM10 > 600 µg/m³, etc.) no IAQI is defined; only SO2 1-h and O3 8-h have saturation notes. Concentration rounding is half-even (35.5 -> 36 -> 52, 60.5 -> 60 -> 100). | `c1_*` |
| E2 India NAQI | Table overlaps at PM2.5 250, PM10 430, NO2 400, O3 748, CO 10/17/34, SO2 1600, NH3 1200/1800, Pb 0.5/3.5; gaps for non-integer values (30, 31), (60, 61), ... No rounding/truncation rule published. CPCB's calculator uses knots 30->50, 60->100 (not 31->51) — up to 2.33 index points from the table reading, category differs at 20 of 7 639 half-integer points; its O3 Severe branch jumps 400.19 -> 464.75 between 748 and 749 µg/m³ (anchor 400 instead of 748), and its Very-poor branch exceeds 400 (slope /539 on a 540-wide row). Zero inputs are treated as missing; AQI output is unrounded; Pb is absent. | `i1_*`, `i2_*` |
| E3 EU EAQI (ETC HE 2024/17 Table 5.2) | Integer bands 0-5, 6-15, ...: values in (5, 6), (15, 16), ... have no band; no rounding rule is published. Upper-limit and lower-limit readings give Good vs Fair at 5.5 µg/m³. Same structure in the old index. | `e1_gap` |
| E4 UK DAQI | Defra (2013): round to integers once, at the end; tie rule unstated. At 35.5, 53.5, 70.5 µg/m³ PM2.5 (and analogous points for every pollutant) half-down changes the *band*; at 70.5 half-even also does (High vs Very High). | `u1_*` |
| E5 Singapore PSI (NEA 2014) | Worked example interpolates from (12, 50); printed row is 13-55 -> 51-100 (40 µg/m³: 82.56 vs exact tie 82.5). Example lists O3 = 45 then uses 46. 8-h O3 > 785: "use the 1-hour concentration", but no 1-h breakpoints are given. | `s1_*` |
| E6 Canada AQHI | Formula gives values below 0.5 (O3 9 ppb alone -> 0.466 -> 0), outside "1-10+". | `a3` |

## F. Cross-system by-product (constant PM2.5, stationary profile)

Exact partition of 0-500 µg/m³ into 27 cells for US, China-2026, India (CPCB calculator), EU-2024,
UK, Singapore, Canada (PM-only AQHI) in `work/intl_audit.txt` / `work/pm25_partition.json`.
Example: 55 µg/m³ is USG (US), 良 "Good" (China), Satisfactory (India), Poor (EU), High (UK),
Moderate (Singapore), Low risk (Canada AQHI). Multi-pollutant (Lean `a1`, `a2`): the vector
NO2 53 ppb, O3 54 ppb, PM2.5 9 µg/m³ — each at the top of the US "Good" row — has AQHI ≥ 7.5
(High risk); PM2.5 56 µg/m³ alone (US Unhealthy) has AQHI < 3.5 (Low risk). PM-only AQHI stays
≤ 10 (High) up to ~212.8 µg/m³ (US Very Unhealthy).

## Novelty (honest)

See STATUS_CHECK.md. New as far as the searches show: A1, A2, A6, B1-B5, C (library-specific),
D1-D3, E1 (zero gap of the 2026 revision), E2 calculator defects, E4/E5 details. Not new:
cross-country disagreement, NowCast design criticisms, the structure of the US table. The
practical impact of most items is small (one index point, a category only at sharp edges);
the largest are B2/B3 (no output), C (aqicalc Severe), E2 (CPCB ozone jump) and D1-D3
(category flips from one hour's data).

## Files

- `src/aqi_exact.py` reference semantics; `src/us_audit.py`, `src/pylib_audit.py`,
  `src/nowcast_audit.py`, `src/intl_audit.py`; `src/airnow_harness.js`; `src/xls_formulas.py`
- `work/*.txt|tsv|json` outputs; `dl/` official texts (CFR/FR/eCFR, TADs, AirNow JS,
  HJ 633-2012/2026, CPCB About_AQI + calculator xls, ETC HE 2024/17, Defra DAQI, NEA PSI)
- `paper/main.tex`, `paper/main.pdf`; `NOTIFY.md` (drafts, not sent)
