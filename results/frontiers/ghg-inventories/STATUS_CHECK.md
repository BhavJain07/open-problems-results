# STATUS_CHECK: prior work on the internal consistency of national GHG inventories

Date: 2026-12-12. Question: "Do the official national GHG inventories add up?" Proposed angle: an
exhaustive, exact (rational-arithmetic), reproducible audit of the internal arithmetic of every
CRT submission we can obtain. The audit covers sum identities, GWP aggregation, summary tables
against sectoral tables, totals with and without LULUCF, trend tables against annual tables, the
reference approach against the sectoral approach, implied emission factors and impossible
negative values. The top findings are checked in Lean 4.

Access note: unfccc.int and di.unfccc.int sit behind a bot wall (Incapsula), so curl and WebFetch
receive a challenge page. Fetching UNFCCC documents through web.archive.org was refused by this
session's permission system, and we did not try other workarounds. So we did not read the UNFCCC
review documents directly. What we say about them below comes from search-engine excerpts and
secondary sources, and is marked as such. The CRT data come from the public PRIMAP mirror of the
UNFCCC submission files (see README/RESULT).

## Summary verdict

* **Novel enough to proceed, with care in how we frame it.** We found no published audit that
  re-checks the arithmetic of the reporting tables exhaustively, cell by cell and exactly, across
  all Parties and all years. We also found no machine-checked one.
* **Closest prior work (must be cited, and we must not overclaim):**
  1. The **UNFCCC secretariat's own checks.** For annual Annex I reviews these were the CRF
     Reporter validation, the "status reports" and the "synthesis and assessment" (S&A) reports.
     For the 2025 cycle there is a **contingency Excel-based tool with automated checks focused
     exclusively on the information reported in the CRTs** (FCCC/SBSTA/2025/INF.2, per search
     excerpts), used in the "simplified review" initial assessments (e.g. srr2025_ESP, srr2025_PRT,
     srr2025_BLR, srr2025_NOR, srr2025_JPN, srr2025_GRC, srr2025_GBR). According to the excerpts,
     these findings centre on **recalculations of the NDC reference year, completeness ("NE")
     and new key categories**. They are per-Party reports, not a cross-Party arithmetic audit. The
     ETF reporting tool also computes aggregates itself, so tool-computed sums should hold by
     construction. Testing whether they do in the published files is part of what we do.
  2. **Expert review teams** (ARR, and under the ETF the TERR of BTRs) flag individual issues,
     often about the reference approach against the sectoral approach, IEF outliers and time-series
     consistency. These reviews are expert and per Party, not exhaustive arithmetic checks.
  3. **External gap studies** compare inventories with external estimates (Washington Post 2021,
     Grassi et al. 2018 and later, Climate TRACE, EDGAR comparisons, inversions). They answer a
     different question ("are the inventories right?"), not ours ("are they arithmetically
     self-consistent?").
  4. **Data compilers** (PRIMAP-crf: Jeffery et al., ESSD 2018; PRIMAP-hist: Gütschow et al.,
     ESSD 2016) met inconsistencies while processing the CRF tables. In their review response
     they mention discrepancies from unpublished sub-categories, structural CRF table issues and
     "clear errors such as wrong units". They handle these by processing rules; they do not
     publish an audit.
* **What we must not claim:** that nobody checks the inventories (the secretariat runs automated
  checks and the ERTs check RA/SA differences and IEFs), or that our findings are errors in the
  emissions themselves. They are reporting inconsistencies in the published tables.

## 1. UNFCCC processes

* Annex I annual review (decision 13/CP.20 guidelines). The cycle runs from initial checks to
  status reports, the synthesis and assessment report (S&A Part I compares RA/SA and IEFs across
  Parties; Part II flags per-Party issues), and then the ERT review. Under the ETF (decision
  18/CMA.1, MPGs) all Parties report CRTs. Technical expert review of BTRs follows decision
  18/CMA.1 chap. VII. In 2025 the secretariat ran "simplified reviews" of the Annex I inventories.
  - FCCC/SBSTA/2025/INF.2 (search excerpt): "In the absence of a fully automated and integrated
    simplified review tool... a contingency Excel-based tool" was built, and its "automated
    approaches ... focused exclusively on the information reported in the CRTs".
  - srr2025_ESP / srr2025_PRT (excerpts): the initial-assessment findings "are the result of
    automated checks and do not necessarily indicate issues of completeness or consistency with
    the MPGs".
  - srr2025_BLR (excerpt): example finding, "Lubricant use Table2(I) Total GHG emissions 2023 NE
    — Reporting of 'NE' detected".
  - SR AUS 2023 (excerpt): automated checks are "hard to design so they flag only material
    issues"; time-series checks often flag ordinary inter-annual variability.
  - Lead reviewers' presentation (BTR LRs meeting, excerpt): proposes enhancements (using CRT 9 to
    identify "NE"); "assessment with AI was not conducted for the 2025 SR cycle".
  - FCCC/SBI/2026/21: secretariat compilation of 1990–2024 Annex I data, submissions as at
    7 August 2026. It reports that 41 Annex I Parties made recalculations in 2026.
* None of these, as far as we can see, publishes an exhaustive, machine-readable list of cells
  where the published tables fail their own sum identities.

## 2. Washington Post, Nov 2021 ("Countries' climate pledges built on flawed data")

The Post (Mooney, Eilperin, Butler, Muyskens, Narayanswamy, Ahmed; 7 Nov 2021) estimated a gap
of **8.5–13.3 Gt CO2e/yr** between reported emissions and the emissions actually entering the
atmosphere. At least 59 % of the gap came from land (LULUCF sink accounting) and much of the rest
from methane. The UNFCCC attributed the gap to differing reporting formats and to inconsistent
scope and timeliness. The comparison was against external estimates, not internal arithmetic.
We used secondary coverage (Grist, Stars and Stripes, Yale e360, Planetizen), because the Post's
page sits behind a paywall.

## 3. Climate TRACE

Climate TRACE builds independent, mostly asset-level estimates (remote sensing plus ML) and
compares them with reported inventories. It addresses "reliance on self-reported data that may
be inaccurate" (Climate TRACE, arXiv 2511.19277). It does not check internal consistency.

## 4. LULUCF gap (Grassi et al.)

Grassi et al., *Nature Climate Change* 8, 914–920 (2018), doi:10.1038/s41558-018-0283-x, found
that global land models and national inventories differ by about 4 Gt CO2/yr in net land-use
emissions. About 3.2 Gt CO2/yr of this comes from conceptual differences (indirect effects,
managed land). There are follow-ups in ESSD (2021–2023) on harmonising models with inventories.
This is again external, conceptual work.

## 5. Academic QA/QC and data-compilation work

* IPCC Good Practice Guidance (2000) ch. 6.3 (Olivier, Winiwarter, Chang: "Checks and
  verification at national and international levels"; PBL) distinguishes *validation* (internal
  consistency checks) from *verification*. These are guidance documents, not audits.
* IPCC 2006 GL Vol. 1 ch. 6 (QA/QC) lists Tier 1 checks, including "check that totals are summed
  correctly". The inventory compiler is expected to run them.
* PRIMAP-crf (Jeffery et al., ESSD 10, 1427, 2018) and PRIMAP-hist (Gütschow et al., ESSD 8, 571,
  2016) are discussed above.
* EDGAR against UNFCCC: ESSD 17, 6461 (2025), and an ESSD preprint essd-2025-385. These compare
  datasets, not internal arithmetic.
* UN SEEA air-emission-accounts validation rules (2025) include a rule that the "sum of components
  equals the corresponding total". This is the same kind of rule in a different reporting system.
* OECD: "Reporting national GHG inventories through CRTs" and *Climate Action Monitor 2026*
  (which used CRTs as of 25 June 2026 and gap-filled them).
* We found no Lean, Coq or Isabelle work on emission accounting (searches for "formal verification
  greenhouse gas accounting proof assistant" found nothing relevant).

## 6. Recent CRT/BTR data-quality work

* The searches found no independent cross-Party analysis of CRT arithmetic for 2024–2026. The US
  CRT 2024 had a published erratum (23 Dec 2024), according to the UNFCCC document listing.

## Reference values used in the audit (verified from primary text where marked)

* **RA against SA (IPCC 2006 Vol. 2 ch. 6, p. 6.11; text verified from the archived PDF):**
  "Typically, the gap between the two approaches is relatively small (5 per cent or less) when
  compared to the total carbon flows involved." The RA "theoretically ... indicates an upper bound
  to the Sectoral Approach '1A Fuel Combustion'". The 2 % figure that reviewers commonly use comes
  from the UNFCCC reporting and review practice (CRF/CRT Table 1.A(c) documentation box), not from
  this chapter. We report both thresholds and say which one we use.
* **GWP100 (AR5, decision 18/CMA.1 annex para. 37):** CH4 28, N2O 265, SF6 23 500, NF3 16 100.
  AR4: CH4 25, N2O 298, SF6 22 800, NF3 17 200.
* **IPCC 2006 Vol. 2 ch. 1 Table 1.4, default effective CO2 EFs (kg/TJ, NCV basis; default
  [95 % lower, upper]); verified from the archived PDF:** natural gas 56 100 [54 300, 58 300];
  gas/diesel oil 74 100 [72 600, 74 800]; motor gasoline 69 300 [67 500, 73 000]; residual fuel
  oil 77 400 [75 500, 78 800]; LPG 63 100 [61 600, 65 600]; jet kerosene 71 500 [69 700, 74 400];
  refinery gas 57 600 [48 200, 69 000]; petroleum coke 97 500 [82 900, 115 000]; other bituminous
  coal 94 600 [89 500, 99 700]; sub-bituminous 96 100 [92 800, 100 000]; lignite 101 000
  [90 900, 115 000]; anthracite 98 300 [94 600, 101 000]; coke oven coke 107 000
  [95 700, 119 000]; coke oven gas 44 400 [37 300, 54 100]; blast furnace gas 260 000
  [219 000, 308 000]; oxygen steel furnace gas 182 000 [145 000, 202 000]; peat 106 000
  [100 000, 108 000]; industrial wastes 143 000 [110 000, 183 000]; waste oil 73 300
  [72 200, 74 400]; MSW non-biomass 91 700 [73 300, 121 000].
* **Stoichiometric bounds (our derivation; constants from standard thermochemistry):**
  - Graphite: ΔcH = 393.5 kJ/mol C, so 44.01/393.5 = 111.8 t CO2/TJ. This is the CO2-per-energy
    of pure carbon. Fuels made only of C and H emit less per TJ, because hydrogen adds heat
    without CO2.
  - Methane: NCV 802.3 kJ/mol, so 44.01/802.3 = 54.86 t CO2/TJ. Methane has the highest H/C ratio
    of any hydrocarbon, so a gas made of hydrocarbons, N2 and CO2 cannot fall below about
    54.8 t/TJ on an NCV basis. Lower values need H2 (as in refinery gas or coke oven gas) or a
    GCV basis: about 10 % lower for gas, giving about 50.5.
  - Fuels containing oxygen or inert CO2 can exceed 111.8 t/TJ (CO gives 155.5; blast furnace
    gas 260), so there is no universal upper bound for "solid fuels", which include derived gases.

## Implications for our framing

1. Report the findings as **reporting inconsistencies in the published tables** and sort them by
   type: floating-point artefacts, rounding, notation-key artefacts, structural (table design),
   recalculation-related, and substantive (unexplained). Make no accusations.
2. State plainly that the secretariat and the ERTs already check the RA against the SA, IEFs and
   recalculations. Our contribution is that the audit is **exhaustive, exact, reproducible and
   cross-Party**, and that the top items are **formally checked**.
3. Do not present the "unaccounted CO2e" total as missing emissions. It measures how far the
   published tables fail their own identities.
