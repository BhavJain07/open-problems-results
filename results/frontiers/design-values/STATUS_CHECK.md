# STATUS_CHECK: prior work on the well-definedness of NAAQS design-value rules (40 CFR Part 50)

Checked 2026-12-12 using web search, the arXiv API, the eCFR versioner API (Part 50 as of
2026-12-01), and the primary documents listed below. "Not found" does not prove that nothing
exists. Paywalled journals and Google Scholar were not searched systematically, and the
regulations.gov comment dockets were only searched through the preamble responses to comments.

## Conclusion

- **Strategic monitoring is well studied as an empirical phenomenon.** We claim nothing new there.
- **Rule-level analysis is not.** I found no published analysis that treats the Part 50
  design-value rules as an algorithm and exhibits exact witnesses of non-monotonicity,
  undetermined or conflicting verdicts, or text-versus-table conflicts.
- **The published EPA data have not been audited for this.** I also found no audit of EPA's
  published design values showing that the validity of *attaining* PM2.5 DVs depends on the
  incomplete year being polluted.
- **Positioning.** New exact witnesses at the rule level, plus one empirical finding on EPA's
  own published tables. This is not a claim about the size of strategic behaviour.

## 1. Rule texts and their histories

| Text | Source | Notes |
|---|---|---|
| App. N (PM2.5) | eCFR 2026-12-01; 78 FR 3277 (2013), 82 FR 14327 (2017), 89 FR 16381 (2024) | The validity and substitution logic (4.1(b)-(c), 4.2(b)-(c)) dates from 2013. |
| App. U (O3 2015) | eCFR; 80 FR 65458 (2015) | |
| App. P (O3 2008) | eCFR; 73 FR 16511 (2008) | |
| App. S (NO2) | eCFR; 75 FR 6532 (2010) | |
| App. T (SO2) | eCFR; 89 FR 105785 (2024 rewrite) | |

- **2013 PM preamble (78 FR 3086, at 3230-31).** EPA added the maximum-quarterly-value test and
  stated that "the data substitution tests provided in the finalized appendix N are all very
  conservative approaches to verify that the NAAQS standards are either met or not met." One
  commenter objected to the philosophy of substitution, proposing better imputation. **No
  comment or response addresses any of the following:**
  - rank inflation inside the max test;
  - the empty-quarter case of the min test;
  - the exceedance-validates-year clause producing *attainment*;
  - the rounding of the annual mean in 4.1(b).
- **2024 PM rule (89 FR 16202, section VI.B).** App. N changes were limited to references and
  site combinations, and EPA "received few comments". No comment on validity logic was found.
- **2015 ozone preamble (80 FR 65292, section on data handling).** It explains the 0.567 ppm
  equivalence: "if the sum is 0.568 ppm or higher, the resulting 8-hour average must be at
  least 0.071 ppm". So the dependence of that equivalence on truncation is **known and
  intended**, and we do not claim it. The preamble does not say what *value* a 5-or-fewer-hour
  8-hour average takes (our O2).
- **App. T rewrite (Dec 2024).** It changed the DV condition to "equal to or below", but left
  "test design value that is below the level" in (ii)(A) next to "less than or equal to" in
  (ii)(B). I found no correction notice.

## 2. Reference implementations

- **No EPA design-value code is public.**
  - GitHub `USEPA/RAQSAPI` retrieves data only.
  - `bcgov/rcaaqs` is Canadian.
- **AQS documentation was used as the reference.**
  - The *AQS Data Dictionary* "Value Assignment" defines an incomplete 24-h PM2.5 average as
    Σ/24 and an incomplete 8-h ozone average as (Σ + (8−n)·MDL/2)/8. The latter is the App. P
    (2008) half-MDL rule, while App. U prescribes zero.
  - The *PM2.5 DV Workfile* field definitions say that MIN_SUBST is computed "where the Annual
    Design value is above the level" and MAX_SUBST "where ... less than or equal to". AQS
    therefore reads the headings of 4.1(c)(i)-(ii) as preconditions.
  - The Workfile documentation also has copy errors. For example, `*_ANNUAL_Q*_MAXIMUM` is
    described as "The minimum daily mean", and the YEAR_2 MEAN_VALIDITY/MIN_SUBST/MAX_SUBST
    descriptions are shifted. This is trivia; it is noted only.
- **EPA's published DV spreadsheets** (2021-23, 2022-24, 2023-25; epa.gov/air-trends) were used
  as the de facto reference output. The site-level tables carry per-quarter capture, creditable
  counts, annual statistics and the valid/invalid split, which is enough to infer which App. N
  route validated a DV.

## 3. Academic literature

- **Strategic monitoring.**
  - Zou (2021, AER), "Unwatched Pollution": the 1-in-6-day schedule, with worse air on
    off-days.
  - Mu, Rubin & Zou, NBER w28735 (2021), "What's Missing in Environmental (Self-)Monitoring":
    strategic shutdowns ahead of alerts, 14 metro areas.
  - Grainger, Schreiber & Chang (2018/2019): siting monitors away from hotspots.
  - Fowlie, Rubin & Walker (2019): satellite versus monitor gaps.
  - Sullivan & Krupnick (RFF 2018): satellites fill network gaps.

  These are empirical and econometric studies. None analyses the Appendix N/U completeness and
  substitution *algorithm*, or the rank-table dependence on creditable counts, at the level of
  exact witnesses.
- **Rank depends on sample count.** That the 98th-percentile rank depends on sampling
  frequency (1-in-3 gives the 3rd-highest value, daily the 8th) is textbook and stated by EPA
  itself (2006 rule, 71 FR 61144; Technical Basis for SILs, 2018). We do **not** claim it. We
  claim the *hourly-validity × rank* interaction, under which raising a concentration lowers
  the DV, and the rank inflation inside the max-substitution test.
- **arXiv, last 30 days** (queried 2026-12-12 for "design value", NAAQS, nonattainment, and
  air-quality monitor missing data): nothing on design-value rules. The closest item is a
  2026-10-15 Bayesian model for preferentially sampled air-quality extremes, which is
  statistical and not rule-level.
- **Formal methods.** I found no formalisation of NAAQS design-value rules in Lean, Coq or
  Isabelle, or with SMT. The separate project `lean-frontiers/aqi` covers the public AQI
  (Part 58 App. G), not design values, and does not overlap with this one.

## 4. Honest novelty assessment per finding

| # | Finding | Prior art found? | Claim |
|---|---|---|---|
| 1 | 22 published *attaining* PM2.5 DVs (12 sites, 3 report cycles) valid only because the incomplete year exceeded the level; all 143 structurally identical DVs with a clean incomplete year are invalid | none | **new (empirical, on EPA's own tables)** |
| 2 | +0.1 µg/m³ in one hour flips a valid 24-h DV from 40 (violation) to 25 (attainment) | rank/frequency dependence known; this interaction not found | new witness |
| 3 | Max-substitution test can lower the statistic (rank inflation); contradicts "very conservative" | not found | new |
| 4 | Min-substitution test can raise the annual DV (empty quarter) | not found | new |
| 5 | App. T (A) "below" vs (B) "≤"; App. S DV = 100 unvalidatable | not found | new (textual) |
| 6 | O3: raising one hour by 1 ppb turns "no valid DV" into valid attainment | not found | new witness, modest |
| 7 | O3: value of a ≤5-hour 8-h average undefined (0.067 vs 0.081 on the same data) | AQS dictionary picks divisor 8 | new as a text-level gap |
| 8 | App. N definition of 98th percentile selects the minimum, read literally; Table 1 = ⌈cn/50⌉ | not found | new but minor (wording) |
| 9 | St. Louis Park 2021 mean 9.047: EPA compares the unrounded mean in 4.1(b) | not found | new, minor |
| 10 | 0.567 ppm equivalence needs truncation | **known** (2015 preamble) | not claimed |
| 11 | Strategic non-sampling quantification (daily: P98 can become the 97th-highest day) | strategic shutdowns known empirically | exact bound new, modest |
