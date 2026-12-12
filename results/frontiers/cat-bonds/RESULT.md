# Certified audit of parametric cat-bond triggers (IBRD Jamaica 2024, Mexico 2024, Chile 2023)

**Status (2026-12-12).** The work is complete: Python audit, Lean certificates and paper draft (`paper/main.pdf`).
- Lean: 35 theorems in `formal/Formal/CatBonds/`. 34 are closed by `decide +kernel`, using only the axioms `propext`, `Classical.choice` and `Quot.sound`, or none at all. One, `BoxRule.uniform3_sound`, is closed by `native_decide`.
- Every file checks standalone with `lake env lean`.
- Novelty and prior art are in `STATUS_CHECK.md`. The documents and data used are listed in `SOURCES.md`.

*This is an analysis of public offering documents and agency data. It is not legal advice and not a determination under any bond. The Lean proofs show that each conclusion follows from the stated encoding and inputs. They do not show that the encoding is the only reading of the contract. Where the contract is ambiguous, that is the point, and every reading is stated.*

## Inputs and what they rest on

| Input | Status |
|---|---|
| Clause texts (Jamaica 2024 PS; Mexico 2024 PS + Class D Final Terms; Chile 2023 HKEX listing) | public, quoted verbatim |
| Mexico/Chile covered-area coordinates | printed in the clauses |
| Jamaica Min CP1/CP2 thresholds | printed in Figure 2 (II-3); **certified consistent with all 25 entries of Table 3** |
| Jamaica sub-area coordinates | **digitised** from Figure 2 (graticule-calibrated, ±0.01°); the authoritative list is in the confidential AIR Data File |
| Mexico Class B threshold 7.4 at the July 2026 epicentre | **secondary** (Artemis / actuary.info); the AIR Data File is confidential |
| NHC tracks | final best track (archived B-deck, identical to HURDAT2 2025 release) and real-time operational ATCF analyses (A-deck `CARQ`, τ=0) |
| USGS ComCat | full origin/moment-tensor revision histories (`includesuperseded=true`) |

## Findings

### A. Polygon validity (Mexico 2024). Lean: `Polygons.lean`, 12 theorems, all kernel-checked

1. **The Atlantic Covered Area is a bow-tie as printed.**
   - The clause lists the vertices in the order (i) 30/−98, (ii) 30/−86, (iii) 19/−98, (iv) 15/−91, (v) 15/−86. Taken in that order, edge (ii)→(iii) crosses the closing edge (v)→(i) at (615/26, −1208/13) ≈ (23.654N, 92.923W). This is certified by `atl_listed_self_intersects`.
   - Exactly one of the 12 cyclic orders gives a simple pentagon (area 166 deg²). That pentagon is certified simple in `atl_reordered_simple`.
   - The bow-tie covers only 86.15 deg², leaving out 48.1% of the intended area. That missing part includes offshore Cancún (21N 87W) and the central Gulf (25N 90W). These points are inside the pentagon but have winding number 0 for the polygon as printed: `atl_witness_cancun`, `atl_witness_gulf`.
   - The Covered Area matters in two places: the **Date of Occurrence** ("watch, warning, advisory or bulletin with respect to the Covered Area") and the requirement that the Named Storm Boxes lie "within the Atlantic Covered Area".
2. **The Pacific (Class D) Covered Area is self-intersecting as printed** (`pac_listed_self_intersects`).
   - Its six vertices admit **5 different simple polygons**, with areas 344.5, 318.56, 318.31, 252.31 and 208.56 deg² (`pac_many_simple_readings`).
   - There are points that are inside some of these readings and outside others (`pac_readings_disagree`).
   - So the printed list does not determine the region.
3. **The Earthquake Covered Area contradicts its own description.**
   - The clause says the area "is within the regions of" Mexico, Guatemala, Belize, El Salvador, Nicaragua, Honduras, California, Arizona, New Mexico and Texas.
   - The polygon (which is simple, `eq_simple`) nevertheless contains Searchlight in **Nevada**, Sandino in Pinar del Río (**Cuba**), and La Cruz and Los Chiles (**Costa Rica**). These are `eq_contains_*`. That each place lies in the named country is a gazetteer fact.
4. The Chile 2023 rectangle (−44…−16, −76…−68) and the reconstructed Jamaica grid have no defects. The 19 Jamaica sub-areas are simple and tile the Covered Area exactly (area 29/8 deg²); this is `Jamaica.tiling_area`.

### B. The box boundary rule (Chile 2023 and Mexico 2024, identical wording). Lean: `BoxRule.lean`

The rule says points on a box's north or east edge are excluded, *unless no other box is "contiguous"* to that edge. A "provided further" clause then strips eastern edges when two boxes claim a point. We formalised three readings of "contiguous": any overlap, full coverage, and pointwise.

- **Edge readings are sound on aligned grids.**
  - On all 511 layouts of a uniform 3×3 grid, the "any" and "full" readings give every point of the union exactly one box (`uniform3_sound`, via `native_decide`).
  - The same holds in Python on all 19,682 "quadtree" layouts mixing 1° boxes with complete 2×2 blocks of 0.5° boxes. Chile's figure shows exactly this structure.
  - This is a robustness result: as drawn, the Chile and Mexico grids are not broken by the rule.
- **The readings break on partial adjacency.** Take a 1° box whose north edge is only half covered by a 0.5° box.
  - Under "any" the uncovered half of the edge belongs to **no box**, which is a gap (`gap_any`).
  - Under "full" the covered half belongs to **two boxes**, and the "provided further" clause cannot resolve this (`double_full`).
- **The literal pointwise reading fails even on uniform grids.** Two diagonal neighbours both disclaim their shared corner (`gap_point_diagonal`). The pointwise reading fails on 232 of the 511 layouts.
- Epicentres do land on half-degree lines at USGS's reported precision. This happened for 3 of 1,531 M5+ events in the Mexico area (2000–2026).

### C. Magnitude rounding and "which moment magnitude". Lean: `Readings.lean`

5. **The tie rule differs between the two bonds.** Mexico 2024 says "rounded to the nearest tenth" with no tie rule. Chile 2023 (a year earlier) spells out half-up.
   - At Mw 7.25, half-up gives 7.3 and half-even gives 7.2 (`tie_725`).
   - A real tie exists in the Mexico Covered Area: ComCat preferred **5.25 mw**, Calipatria CA, 2021-06-05 (`tie_calipatria`). It is below every threshold.
   - 36 of 1,531 M5+ events in the area have a non-zero hundredths digit. Among the 1,720 M6.5+ events worldwide since 1990 there are 4 two-decimal values and no ties.
6. **The July 17, 2026 M7.3 offshore Chiapas event (us7000t1bu) is the live payout cliff.** It missed the USD 17.5m first rung of Class B (threshold 7.4, per secondary sources) by 0.1.
   - USGS publishes two moment tensors: Mww 7.3 (M0 = 1.1×10²⁰ N·m, preferred) and Mwc 7.3 (M0 = 1.28×10²⁰ N·m).
   - Applying the **Hanks–Kanamori** conversion (used by Global CMT, which is the first Back-up Reporting Source) to the USGS Mwc moment gives **Mw 7.372, which rounds to 7.4** (`mwc_hk_rounds_to_74`). The **IASPEI** conversion (used by USGS) gives 7.338, which rounds to 7.3 (`mwc_iaspei_rounds_to_73`).
   - Both results are robust to the 3-significant-figure printing of M0 (`mwc_robust_to_M0_printing`).
   - The preferred Mww gives 7.3 under both conventions (`mww_both_73`). So the most natural reading (preferred Mww) gives $0, as reported.
   - The contract names neither the solution nor the convention. It only requires a conversion "as calculated by the Event Calculation Agent" when the source does not report Mw.
   - Cliff mass: USGS's stated magError for the preferred Mww is 0.025. With the unrounded Mww at 7.294 (IASPEI) the probability that it is ≥ 7.35 is 1.3%. With 7.328 (HK) it is 18.5%.

### D. First report versus frozen parameters (≥ 14 days). Lean: `Readings.lean`

7. **Peru, 26 May 2019, M8.0 (us60003sc0).**
   - USGS depth was 109.88 km on day 0, then **122.82 km** on day 5 (the value in force at the 14-day Calculation Date), and finally 122.57 km. The reviewed 2025 origin gives 133.0 km.
   - The **120 km** Depth Condition of Mexico 2024, and the deep range (60, 120] of Chile 2023, are met by the first report and failed by the frozen value (`peru_depth_cliff`).
   - This is a counterfactual: Peru's own 2018 terms are unpublished, and Peru was paid 30%.
8. **Chiapas, 7 Sep 2017, M8.2 (us2000ahv0).**
   - Depth went 35 → **69.65** (in force from 05:52Z on day 0 through day 26) → 56.67 → 47.39 km.
   - Under Chile-style depth ranges the event moves from Shallow to Deep and back (`chiapas_depth_band_flips`). Which band applies depends on whether the agent fetched the parameters before or after 3 Oct 2017.
   - The reviewed 2022 origin moves the epicentre from 15.0222N to 14.97N, across the 15.0N line (`chiapas_box_flip`).
   - Magnitude went 8.0 → 8.4 → 8.1 → 8.2 → 8.23.
   - The FONDEN 2017 terms were not found online, so the actual 2017 payout is not re-derived.

### E. Time zones. Lean: `Readings.lean`

9. **Mexico 2024 Class A mixes time zones.**
   - The Risk Period starts at 00:00 **Eastern** and ends at 23:59:59 **Pacific**. "Date of Occurrence" is "the date ... as reported", and USGS reports in UTC.
   - Reading the period as an interval of instants and reading it by calendar date disagree for 11 hours (`start_window`, `end_window`). That is 0.03% of the term.
   - Since 23:59:59 is a whole second, the last 0.999 s of the day is also ambiguous.

### F. Jamaica: historical replays (exact). Lean: `Jamaica.lean`, all kernel-checked

10. **Table 3 is reproduced.** Every one of the 25 simulated (sub-area, CCP, %) entries in the prospectus's Table 3 equals the half-up rounding of the PT-12 formula with the Figure-2 thresholds (`table3_reproduced`). This independently confirms that we read the thresholds correctly.
11. **Beryl (3–4 July 2024) produced no payout** on both the final and the operational track (`beryl_no_payout`).
    - It crossed sub-areas 10, 11, 16, 17, 18 and 19. That is six, matching Plenum's statement.
    - The tightest pressure miss was sub-area 18: CCP 958.3 mb against Min CP1 950. The needed 8.3 mb is 2.1× NHC's average error for major hurricanes with aircraft (3.9 mb; Landsea & Franklin 2013). P ≈ 4.5% under a normal model.
12. **The real cliff is geometric.**
    - Moving the final track **0.067° north (7.0 km perpendicular to the track)** puts it on the SW corner of **sub-area 12** (Min CP1 **960** mb) at an interpolated 959.566 mb. The payout then jumps from 0 to **30.506%**, which is **USD 45.8m** (`beryl_cliff_north`).
    - On the real-time operational track (17.2N rather than 17.3N at 18Z) the cliff is 0.11° away, or 11.3 km perpendicular (`beryl_cliff_north_op`). The final best track therefore moved Beryl *closer* to a payout. Under the contract's freeze rule, this only matters if parameters are taken from the later file.
    - NHC's average position error for major hurricanes with aircraft is 11.2 n mi (20.7 km). Under an isotropic normal model the probability of an error of 7.0 km or more toward the corner is ≈ 34%.
    - The great-circle reading of the track moves it 0.19 km toward the corner. Interpolating pressure by the contract's haversine Distance rather than linearly changes CCPs by < 0.001 mb. Neither changes the verdict.
    - Digitisation error of ±0.01° moves the cliff by ±1.1 km.
13. **Melissa (28 Oct 2025) paid 100%** on both tracks (`melissa_full_payout`), crossing sub-areas 3, 5, 6, 11 and 16 (CCP 892.7 mb in 16). This matches the World Bank's full USD 150m payout. Pressures would have had to be **36.4 mb** higher everywhere for the payout to drop below 100%. The outcome was robust.

## Certification summary

| File | Theorems | Method |
|---|---|---|
| `Polygons.lean` | 12 | `decide +kernel` (integer millidegrees) |
| `Jamaica.lean` | 7 | `decide +kernel` (exact `Rat`, full track replay; about 30 s) |
| `BoxRule.lean` | 4 | 3 × `decide +kernel`, 1 × `native_decide` (`uniform3_sound`) |
| `Readings.lean` | 12 | `decide +kernel` (6 use no axioms at all) |

Mutation tests: altering a claimed value makes the corresponding theorem fail. This was checked for `beryl_no_payout`, `gap_any`, `uniform3_sound` and `mwc_hk_rounds_to_74`.

**Not certified in Lean:**
- the gazetteer facts (that each place lies in the named country);
- the equivalence between the log-bounds and the integer power inequalities (elementary monotonicity, stated in the docstrings);
- the stratification argument that makes the probe points exhaustive in `uniform3_sound`;
- all probabilities;
- the 19,682-layout quadtree check, which is Python only.

## Reproduce

```
cd lean-frontiers/cat-bonds
python3 -I tools/polygons.py; python3 -I tools/boxrule.py; QUADTREE=1 python3 -I tools/boxrule.py
python3 -I tools/jamaica.py; python3 -I tools/eq.py; python3 -I tools/gen_lean.py
cd ../../formal && for f in Polygons Jamaica BoxRule Readings; do lake env lean Formal/CatBonds/$f.lean; done
```
