# STATUS_CHECK: prior art on auditing US child-support guidelines and official calculators

Checked 2026-12-12 by web search (general and last-30-days queries), GitHub search (`gh search repos`),
and by reading the primary reviews listed below. "Not found" does not prove that nothing exists.
Paywalled journals, Google Scholar and law-review databases (Westlaw/Lexis) were not searched
systematically.

## Conclusion

Guideline "cliffs" are well known. The shared-parenting thresholds in particular are discussed in almost
every quadrennial review and in the academic literature. A certified audit of the kind attempted here
does not appear to exist. By that we mean statute against official table/calculator, with exact dollar
witnesses, across several states, machine-checked. Some specific items look new; others are re-derivations.

| Item | Status |
|---|---|
| Shared-parenting threshold cliffs (FL 20 %, OH 90 nights, PA 40 %, IL 146 nights) | **Known.** FL 2026 review (FSU, Feb 2026) calls it "the 20 percent cliff" and recommends a continuous credit. Ohio 2023 review: "precipitous decrease ... from 89 to 90 overnights". Kulldorff & Bhattacharya (NBER w29411, 2021) list the PA/NJ/RI/ID cliffs. IRP (Brown & Brito; Bartfeld 2025) discuss cliff effects. We only add exact witnesses. |
| FL threshold *raises* support when obligor's share > 60 % (1.5 × 80 % = 1.2) | Not found stated in the FL reviews we read. The algebra is elementary; it may be known to practitioners. Low novelty. |
| Leap-year dependence (FL "20 % of the overnights of the year"; PA worksheet divides by 365 while the rule says "40 % of the annual overnights") | Not found. Trivial but exact. |
| 100 % marginal-rate bands created by self-support reserves | **Known in general.** The Alabama 2020 memo notes that there is no incentive to earn more when every dollar goes to support, and the FL 2026 review discusses the phase-in rate. |
| **NY**: notch at the poverty test, and **more children ⇒ lower obligation** (e.g. $24,553.84: $3,007.84 for 1–4 children, $300 for five; $19,300: $600 for one child, $300 for two). The official OTDA chart shows it in 53 rows. | Not found. The NY 2023 quadrennial review (Venohr et al.) reports that 27 % of orders are ≤ $50/month but does not discuss these reversals. Searches for the reversal returned nothing. **Probably new as a stated, exact observation.** |
| **TX**: $1,000 low-income threshold is a notch (one cent more ⇒ $50.0015 more support; obligor keeps less until $1,062.49 for one child) | Not found in the 2021 OAG guidelines review or in practitioner pages (which describe the two schedules without the boundary). Mechanism obvious from the text. **Probably new as stated.** |
| TX calculator vs §154.129 table: 4 low-income cells differ by 0.01 % because the OAG JavaScript rounds an exact half in floating point | Not found. New, tiny (≤ $0.10/month). |
| TX §154.129 tables equal the §154.128 formula rounded half-up (all 112 cells) | Positive consistency result, not found stated. |
| TX OAG 2026 tax charts recomputed (352 rows): 5 one-cent differences; the $16,800 self-employed row ($2,810.39) contradicts the same document's worked footnote ($2,810.40) | Not found. Trivial. |
| **IL**: $40 minimum-order notch at 75 % FPG (2026), moving to 100 % FPG on 2027-01-01 under P.A. 104-733 ($40 → $207; $40 → $265 on 2026 tables) | Not found stated as a notch in HFS/Venohr 2026 addendum. The addendum aligns the schedule's first tier with 75 % FPG but does not quantify the jump. **Probably new as stated.** |
| **IL P.A. 104-733 (eff. 2027-01-01)**: new 110-night threshold and Adjustment Table; the cap "may not be greater than the amount that would have been ordered under the basic support guidelines" has two readings that differ by $76/month at B = $1,000 | Not found (the act is new; bill summaries only paraphrase). **New.** |
| **OH R.C. 3119.021(B)(1)(c)**: three-child coefficient 16.541 % breaks continuity by +$48.43 then −$47.42 (transposition of 16.514 %); similar ±$3.9 anomaly for two children (25.776 % vs 25.766 %) | Not found (searched the 2023 Ohio guidelines review; no mention). **New.** We could not obtain the JFS 07767 schedule to see whether it inherits the error. |
| OH R.C. 3119.05(G)(2) lets the court use the higher row, the lower row, or interpolate between $600 rows | Stated in the statute itself; we only note the indeterminacy. |
| **CA §4055(b)(3)** (operative 2024-09-01): integer band limits leave (2,900, 2,901), (5,000, 5,001), (10,000, 10,001) undefined; CS decreases from TN $10,000 to $10,001 and from $2,900 to $2,901 | The integer-gap style is old (pre-2024 bands had the same form). Not found discussed for the SB 343 bands. Small. |
| CA LIA: with ≥ 4 children the presumptive LIA amount has marginal rate > 100 % just below the threshold | Not found. Small band. |
| PA worked examples follow a whole-percent rounding that the rule text does not state (15 examples, ±$9.47/month); the $392 in 1910.16-4(d)(1) Ex. 1 matches neither convention | Not found. Minor. |
| PA online Code HTML omits the shading that Rule 1910.16-2(e) depends on (only the PDF shows it) | Not found. Documentary. |
| PA Part D can yield a negative obligation (share < t − 30 %) | Not found stated. Minor. |
| IL 2026 HFS addendum contains a leftover reviewer comment ("Commented [DB1]: Needs line for delineation.") | Documentary curiosity. |

## Prior work read

- Kulldorff, M. & Bhattacharya, J. (2021). *A Child Support Framework Accounting for Parenting Time and
  Half-Siblings*, NBER WP 29411. Ten randomly chosen states; "design issues" (CT income reversal at 50/50,
  ID cliff at 25 %, half-sibling treatment, health insurance). No exact statute-vs-calculator checks.
- Cancian & Costanzo (2019), *Children and Youth Services Review* 96: comparison of models; cited by
  Kulldorff for a Minnesota example in which the obligor pays more when the obligee earns more.
- Norrbin, Macpherson, Beaumont, Andrei (FSU), *Quadrennial Review of the Florida Child Support
  Guidelines*, Feb. 1, 2026: SSR history, phase-in, 20 % cliff, recommends a continuous credit.
- Venohr et al., *Review of the New York Child Support Guidelines* (Dec. 2022, rev. Oct. 2023): data on
  low-income orders; no notch/reversal analysis.
- Venohr, *2026 Addendum to the Illinois Schedule of Basic Obligations and Standardized Net Income Table*
  (Mar. 13, 2026).
- Ohio Department of Job and Family Services, *2023 Child Support Guidelines Review*: discusses the
  90-overnight cliff.
- Texas OAG, *Texas Child Support Guidelines Review Report 2021*.
- Bartfeld (IRP, 2025), *Shared Placement in Wisconsin* (stylised examples of cliffs).
- California: DCSS Guideline Calculator was decertified by the Judicial Council on 2025-12-13 pending
  tax updates (DCSS notice). That is a known calculator problem and is not ours.

## Code and data on GitHub

- `campbefs/checktheworksheet` (2026). A line-by-line reproduction of the Massachusetts CJ-D 304 worksheet,
  pinned to the form's XFA scripts, plus a 51-jurisdiction engine. Its findings concern MA. It is
  the closest existing work in spirit: code-level reproduction of an official worksheet. We do not
  audit Massachusetts.
- `unvow/child-support-guidelines-by-state` (2026): parameter dataset, no audit.
- Several state-specific calculators (AR, GA, KY, MA docassemble). No formal verification found.
- A Hacker News post titled "I built open child-support calculators for 7 states, then found my own bugs"
  appeared in search results (mirror returned 404). It concerns the author's own bugs, as the title says.

## Last 30 days

The search tool has no date filter, so we ran searches with 2026 terms ("2026", "calculator error",
"P.A. 104-733", "tax charts 2026"). They found the California calculator decertification follow-ups and
generic coverage of the New York cap increase to $193,000 (March 2026). GitHub repositories updated in
2026 are listed above. We found nothing on the
specific items marked "probably new" above.
