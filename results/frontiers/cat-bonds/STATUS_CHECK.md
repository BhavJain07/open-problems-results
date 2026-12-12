# Prior-art status check: certified analysis of parametric cat-bond triggers (checked 2026-12-12)

**[V]** = read directly (fetched page, PDF or abstract). **[S]** = known only from search-result snippets or secondary reporting. **[I]** = inferred.

## Bottom line

There is a large literature on **basis risk** in parametric insurance and several papers on how to **design** cat-in-a-box triggers. There is also a lot of journalism on the Jamaica/Beryl non-payout and on the July 2026 Mexico near miss. I found **no** work that does any of the following:
- checks the published trigger definitions themselves: polygon validity, the coordinate list against the textual description, or boundary/tie/time-zone rules;
- formalises those definitions as executable, machine-checked objects;
- replays an actual payout decision with exact arithmetic on both the operational and the final agency data, and measures how far the outcome is from a cliff.

The closest items are:
- Artemis's qualitative remark that Beryl's track came near box 12, which has a 960 mb threshold. Artemis did not quantify the distance.
- Bloomberg's "missed by 9 millibars", which is a single pressure margin.
- The July 2026 "0.1 magnitude" near-miss reporting on Mexico, which compares the USGS and SSN figures. It does not look at the competing USGS moment magnitudes or the conversion conventions.

The novelty is therefore in the **method**: an audit of trigger clauses as formal objects, with Lean certificates. It is also in **four specific new findings**:
1. The Mexico 2024 Atlantic and Pacific Covered Area coordinate lists are self-intersecting as printed, and the Pacific vertex set admits 5 different simple polygons.
2. The Mexico 2024 Earthquake Covered Area contains parts of Nevada, Cuba and Costa Rica, contrary to its own textual description.
3. Beryl's no-payout was 7.0 km, measured perpendicular to the track, from a 0 → 30.5% cliff. This is well inside NHC's stated position uncertainty.
4. The July 2026 Mexico event rounds to 7.3 or 7.4 depending on which USGS moment tensor is used and which M0→Mw convention is applied.

The analysis of the boundary rule is partly a **negative/robustness** result: the rule is sound on uniform and aligned grids. That should be stated as such.

## 1. Basis risk and cat-in-a-box design (academic)

- Franco, G. (2010), "Minimization of trigger error in cat-in-a-box parametric earthquake catastrophe bonds with an application to Costa Rica", *Earthquake Spectra* 26(4). It optimises box design to cut "trigger error" (basis risk), and is summarised in an AIR Currents note. [S]
- Goda, K. (2013/2015), on basis risk of earthquake cat-bond triggers: magnitude/location ("first generation") versus station-intensity ("second generation") triggers. [S]
- Franco, Lemke-Verderame, Guidotti, Yuan, Bussi et al., "Typology and Design of Parametric Cat-in-a-Box and Cat-in-a-Grid Triggers for Tropical Cyclone Risk Transfer", *Mathematics* 12(11):1768 (2024). Cat-in-a-grid reduces basis risk by 18.5% in a Miami case study. [S, abstract via DOAJ/RePEc]
- Ery & Koch, arXiv:2609.22052 (Sept 2026), on a transparent parametric-modelled-loss cat bond for German windstorm. It is about design and pricing, with no audit of definitions. [V abstract]
- Practitioner notes on basis risk:
  - PwC (2024), "Basis risk in parametric insurance: challenges and mitigation strategies". [S]
  - BIS FSI Insights 62. [S]
  - Swiss Re, "cat-in-a-box explained". [S]
  - Guy Carpenter (2022), "Use of USGS ShakeMap for parametric earthquake transactions". It warns that ShakeMaps have no formal final version, that magnitudes are revised (Tohoku went from 7.9 to 8.9 in an hour), and that contracts must specify the version. This is the closest practitioner statement of our "first vs final" issue, but it is about ShakeMap, not the magnitude/depth/box triggers in IBRD bonds. [S]
- USGS publication "Exploration of parametric earthquake risk-transfer solutions that dynamically adapt to seismicity" (2020). It covers seismicity drift, not data revisions. [S]

**None of these treats the contract text as an object to verify.** They model basis risk statistically, as the mismatch between index and loss. We study *definitional* and *measurement* risk, meaning the mismatch between two admissible evaluations of the same index.

## 2. Jamaica / Beryl (2024) and Melissa (2025)

- Contemporary reporting:
  - Artemis (several notes, July 2024): Beryl crossed boxes with Min CP1 of 950 and 940 mb at about 959 mb. A later note says "box 12 ... 960mb ... any adjustment to the track could perhaps bring heightened risk". This is qualitative, and gives no distance or probability. [S]
  - Plenum: "six of the 19 sub-areas", no payout. [S]
  - Bloomberg (feature, 2024): "missed ... by nine millibars". [S; page 403 to automated fetch]
  - Fortune, Insurance Journal, Bretton Woods Project, V20 report (Ahmed & Rambarran, July 2024): "the conditions for triggering a payout are hard and specific". [S]
  - Centre for Disaster Protection (Meenan): the outcome was arguably correct given Jamaica's layered financing. [S]
- CAS *Actuarial Review*, "Beryl missed, Melissa paid" (Xuan You, May–June 2026). It is qualitative on the trade-off and has no computation. [V]
- World Bank: Melissa triggered a 100% payout of USD 150m (press release, 7 Nov 2025). Case study of the 2026 renewal (CAR 137, USD 200m). [V]

**Not found anywhere:**
- the exact Calculated Central Pressure per sub-area;
- the operational (real-time) versus final best-track comparison;
- the minimal displacement that triggers;
- the cross-check of the public thresholds against the prospectus's own Table 3.

Our reproduction of Plenum's "six sub-areas" is an independent confirmation.

## 3. Mexico 2017 (FONDEN) and the July 2026 near miss; Peru 2019; Chile

- Chiapas 2017: Artemis, Reinsurance News and the World Bank all report a full USD 150m payout of Class A, confirmed about 5 weeks after the event. Magnitude is reported variously as 8.0, 8.1, 8.2 or 8.4. **We did not find the FONDEN 2017 prospectus online**, so the replay here is limited to the USGS revision history. [S]
- Peru 2019: a 30% (USD 60m) payout on IBRD CAR 120 (Pacific Alliance, 2018). The depth and box terms are not public in anything we could find. [S]
- July 2026 M7.3 offshore Chiapas:
  - Artemis: "near-miss ... 0.1 magnitude short of triggering a 25% payout on the USD 70m Class B". [S]
  - actuary.info gives a Class B threshold of 7.4 (Class A 7.9) and the SSN magnitude of 7.4. [V]
  - Neither source discusses the USGS Mwc solution (M0 = 1.28e20 N·m) or the IASPEI versus Hanks–Kanamori conventions.
- Chile 2023: World Bank case study and press releases. Nothing on the boundary rule or the depth ranges. [V/S]

## 4. Formal and geometric verification of contracts

- Formal methods for financial and legal texts exist:
  - Catala (tax law);
  - Lexifina's Lean models of US law (see `../cliff-atlas/STATUS_CHECK.md`);
  - ACTUS/Marlowe for financial contracts;
  - smart-contract verification of insurance workflows (e.g. arXiv:2402.13169, ClaimChain).
- Blockchain parametric-insurance papers (arXiv:2305.09961, 2412.05321, etc.) *implement* triggers but do not audit real sovereign terms. [V abstracts via search]
- **No formal or geometric verification of the polygon/box/time clauses of any sovereign cat bond was found.**

## 5. Honest positioning

- This is an audit of three public offering documents (Jamaica 2024, Mexico 2024 A–D, Chile 2023), plus agency data. It is not a study of all sovereign parametric covers.
- CCRIF policies use modelled-loss triggers whose parameters are not public, so they are out of scope.
- The authoritative sub-area and box coordinates and thresholds are in a **confidential "AIR Data File"** distributed through Intralinks. Several of our results therefore depend on coordinates we digitised from the public prospectus figures (Jamaica), or on thresholds reported secondhand (Mexico 2026: Class B 7.4). Each claim in RESULT.md says which inputs it rests on.
- The public prospectus does not by itself determine the payout function. That is a finding about transparency, not about correctness.
