# STATUS_CHECK: prior art on auditing AQI formulas, NowCast and implementations

Checked 2026-12-12 by web search (general web, arXiv, GitHub, PyPI/npm), the GitHub API
(issue trackers and commit logs of the libraries tested), the AirNow-Tech forum, and by reading
the primary documents in `dl/`. "Not found" means not found by these searches; paywalled
journals and Google Scholar were not searched systematically, and Chinese-language
literature only through the standards themselves.

## Conclusion

Comparisons of national AQI scales, the general "max of sub-indices" design, the 0.5 floor of
the NowCast weight and its responsiveness, and the existence of different averaging periods
are all **well known** (Plaia & Ruggieri 2011 review; WHO 2026 AQI roadmap; aqicn.org 2015
comparison series; PurpleAir and IQAir blogs; AirMonitor/PWFSLSmoke vignettes; aqicn's
"Asian NowCast" proposal). The cross-country table in this project is therefore only an exact
restatement of known facts.

I found **no prior report** of any of the following, which are the claims of this project:

1. 40 CFR 58 App. G §3.4(d) (re-promulgated 89 FR 16403, 6 Mar 2024; present in eCFR since at
   least 2017-01-03) computes its worked example with the obsolete 8-h ozone row 0.116-0.374 ppm.
   With Table 2 as printed (0.106-0.200) the example's AQI is 226, not 206.
2. The TAD example "1-hr O3 0.162 ppm -> 148" (2018, 2024 and 2026 editions) is wrong; Eq. 1
   gives 147.487 -> 147. (A different typo in the same TAD section, "0.78" for "0.078" and
   "0.14" for "0.014", was reported to EPA on 2026-04-20, RFC 26004, and fixed in the May 2026
   edition; the 148 was not.)
3. Footnote 2 of Table 2 reads "(≤301)" in the Federal Register, "(>301)" in the eCFR and
   "(≥ 301)" in the TAD; footnote 3 says AQI ≥ 200 comes only from 24-h SO2 while the 1-h row
   reaches exactly 200 at 304 ppb.
4. The AirNow concentration-to-AQI calculator (`conc-aqi.js`, the reference the TAD points the
   public to) reports CO 3.3 ppm as AQI 37 (binary floating point turns the exact tie 37.5 into
   37.4999...), refuses PM10 > 604 and 24-h SO2 > 1004 although footnote 4 and the file's own
   comments say to extrapolate, and never returns the TAD's "200" for 1-h SO2 ≥ 305 ppb.
   Its inverse calculator (`aqi-conc.js`) uses wrong anchors for CO above 500 and for 1-h ozone
   above 300 (AQI 301 -> 0.404 ppm, which the forward calculator maps back to 300).
5. NowCast: an exact witness that raising one past hour by 1 µg/m³ lowers the reported category
   (USG -> Moderate), that losing one (the highest) reading raises it, that the AirNow-Tech worked
   example prints a denominator that is inconsistent with its own result (21.31 vs 28.41), and
   that two documented missing-hour conventions give different categories.
   The search found discussions of NowCast responsiveness and of the 0.5 floor (aqicn 2015,
   AirMonitor), and AirMonitor's code notes that negative data can make the weight negative or
   infinite, but nothing on non-monotonicity or on category changes from a single missing hour.
6. HJ 633-2026 (in force 2026-03-01) sets the AQI range to 1~500 and the first category to 1~50
   (HJ 633-2012 said 0~50), while its Table 3 and the round-up rule give AQI 0 for all-zero
   (rounded) concentrations.
7. India: the CPCB NAQI table has overlapping rows (PM2.5 250, PM10 430, O3 748, CO 10/17/34, ...)
   and gaps for non-integer averages; CPCB's own "AQI -Calculator.xls" (2015) uses different
   knots from the published table and has a wrong anchor in its Severe ozone branch
   (400 + (C-400)/5.39 instead of C-748): a 64.6-point jump between 748 and 749 µg/m³.
   Closest prior art: CPCB's statement of 10 Nov 2026 (Free Press Journal, 11 Nov 2026) that
   hourly PM above 999 µg/m³ is excluded and that the 2015 methodology is under internal review.
   It does not mention the table or calculator defects.
8. Library divergences: python-aqi 1.1.0 rounds EPA ties half-to-even (O3 0.072 ppm -> 104 vs
   the 105 of half-up; documented in its source but not flagged as a divergence), returns 37 for
   CO 3.3 ppm (28-digit `Decimal` division loses the exact tie 37.5), and computes
   1-h SO2 ≥ 305 ppb above 200; aqicalc 0.0.8.1 still uses the 2012 EPA tables and its CPCB class
   maps the Severe band to 301-400 or returns the *concentration string* as the index
   (PM2.5 400 µg/m³ -> "400").

## Important recent prior art (last 30-60 days)

- **python-aqi 1.0.0/1.1.0 (2026-11-08)**, by its maintainer: a careful rewrite with versioned
  EPA 2012/2015/2024 and HJ 633-2012/2026 tables, an archive of the standards (including the
  HJ 633-2026 scan that I used), exact HJ 633 rounding (GB/T 8170 half-even for concentrations,
  ceiling for IAQI) and a NowCast. Its HJ 633 implementation agrees with my exact reference at
  all 56 020 test points. It notes the TAD "0.78/0.14" typo but not the 148 or the CFR example.
  This is the closest technical prior art; my findings on it are two divergences, not a
  rediscovery.
- **RFC 26004** (EPA Request for Correction, email of 2026-04-20): the "0.78 / 0.14" typo in
  the TAD ozone example. Different defect from items 1-2.
- **CPCB statement, 10 Nov 2026**: 999 µg/m³ exclusion, 500 cap, review of 2015 methodology.
- No arXiv/Zenodo item in the last 30 days on AQI formula audits was found.

## Sources checked

- Plaia & Ruggieri (2011), "Air quality indices: a review", Rev. Environ. Sci. Biotechnol.
  10:165-179 (abstract only; full text restricted).
- WHO (2026), "Air quality indexes: key considerations and roadmaps for best practices".
- aqicn.org: "A comparison of worldwide air quality scales" (2015); "Air quality NowCast, a
  beginner's guide" (2015/2020).
- AirNow-Tech forum t/169 (AQI equation, "Rounding vs. Truncating": no tie rule), t/172
  (NowCast; worked example), t/171, t/453.
- GitHub issue trackers: hrbonz/python-aqi (#18-#67), ambeelabs/aqicalc, chatch/nowcast-aqi,
  MazamaScience/AirMonitor (NowCast code comments), airgradienthq/arduino PR #208 (calculator
  does not cap at 500), skalnik/aqi-wtf issues.
- Searches for: "AQI non-monotonic", "NowCast non-monotonic/counterintuitive", "Appendix G
  0.116 0.374 206", "AQI rounding half even", "CPCB calculator 748", "HJ 633-2026", "AQHI
  rounds to zero", "EAQI band boundaries", arXiv 2026 AQI audits.

## What is not new

- That AQI scales disagree across countries (quantified here only as a by-product).
- That the US AQI truncates and then rounds; that rows are contiguous on the truncation grid.
- That 8-h ozone does not define AQI ≥ 301 and 1-h ozone does not define AQI ≤ 100 (stated
  in Table 2 footnotes).
- The NowCast weight floor and the 2-of-3 rule; AirMonitor's documented departures.
- The AQHI formula and its 1-10+ scale; the existence of AQHI+ / PM-only modes.
