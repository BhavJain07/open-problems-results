# U.S. Standard Atmosphere, 1976 — arithmetic and dimensional audit

Document: NASA-TM-X-74335 (NTRS 19770009539), `docs/usatm1976.pdf`, a 243-page scan.
PDF page = printed page + 16 in the front text (printed pp. 1–50) and printed page + 15 in the tables.

## Method

1. **Model.** `src/atm76.py` implements the document's own equations in mpmath at 40 digits:
   - eqs 17–19, 23, 33a/b, 41, 42, 44, 46–53;
   - constants as printed in the text (R* = 8314.32, NA = 6.022169e26, g0, r0 = 6356766 m, M0 = 28.9644, P0, T0, β = 1.458e-6, S = 110.4, γ = 1.4, σ = 3.65e-10);
   - the 7 layer bases and lapse rates;
   - M = M0 and T = T_M below 86 km.
2. **OCR.** Pages were rendered at 300 dpi and read twice with tesseract psm 6: pass A on the raw image, pass B upscaled ×1.5 and thresholded. `src/parse_ocr.py` assigns columns from a per-table x-template with a fitted offset, then repairs decimal points from the format, the altitude grid and the signs. The pages read were Table I PDF 65–88, Table II PDF 89–112 and Table III PDF 113–130.
3. **Compare.** `src/compare.py` and `src/merge.py` compute the error in units of the last printed place (ulp) for every cell. A cell counts as checked when both passes read the same string.
4. **Third read and visual review.**
   - Every cell out of tolerance in either pass was read a third time on its own (`src/cellocr.py`: psm 7, digit whitelist, ×3 upscale).
   - Cells still unresolved were inspected by eye on contact sheets (`src/montage.py`).
   - Both OCR passes can agree on the same wrong digit, so no finding rests on OCR alone.
5. **Hand-transcribed checks.** The small tables (2, 8, 10, 11) and the text were transcribed by hand from crops (`src/table8.py`, `src/table10.py`).
6. **Systematic tests.**
   - Rounding vs truncation per column.
   - Sutherland S (110 vs 110.4).
   - k_t coefficient fit (`src/ktfit.py`).
   - Geometric-page H(Z) offset (`src/geomshift.py`, `src/dHfit.py`, `src/hexchop.py`).
7. **Lean.** `formal/Formal/StandardsAudit/USSA1976.lean` checks cleanly with `lake env lean`, with no `sorry`.
   - eq 53 at 288.15 K is enclosed in [0.0253257, 0.0253260]. Because 12/288.15 = 80/1921, the power of ten satisfies y^1921 = 10^-80, so y is bracketed by integer-power certificates checked with `decide +kernel`. √288.15 is bracketed by squares.

## Coverage

Cells where both OCR passes agree, metric tables, 0–86 km (geopotential and geometric pages):

| Table | Column | Cells |
|---|---|---|
| I | T | 1112 |
| I | T_M | 1215 |
| I | t | 495 |
| I | P mb | 1113 |
| I | P torr | 1167 |
| I | P/P0 | 1147 |
| I | ρ | 1170 |
| I | ρ/ρ0 | 1177 |
| II | g | 944 |
| II | H_P | 1024 |
| II | n | 907 |
| II | V | 999 |
| II | ν | 891 |
| II | L | 1008 |
| II | M | 906 |
| III | C_s | 787 |
| III | μ | 796 |
| III | μ/μ0 | 1020 |
| III | η | 1066 |
| III | η/η0 | 1042 |
| III | k_t | 1106 |
| III | k_t/k_t0 | 1079 |
| All | paired altitude column | 3357 |

That is about 25,600 checked entries.

Review of the cells out of tolerance:
- 3894 cells were out of tolerance in at least one pass.
- The third read resolved 2378 of them as OCR errors.
- Of the 1516 left, the 559 large-error candidates (more than 1.5 ulp in every read) were all inspected visually: all were OCR or row misreads.
- The remaining ≤1.5-ulp cells match the systematic effects below and were not inspected one by one.

Also checked:
- Table 2 against the text.
- Table 8 (all H↔Z and M/M0 entries).
- Table 10 (all sea-level values).
- Table 11 (all conversion factors).

Not covered:
- English Tables IV and V (PDF 131–194).
- Pressure-altitude Tables VI and VII (PDF 195–224).
- Table VIII (PDF 225–230).
- The 86–1000 km part of Tables I–III. Above 86 km the tables depend on the diffusion model, which these closed-form equations do not reproduce.

## Findings

Details, crops and Lean names are in `findings.json`. Crops are in `data/crops/`.

| # | Where | Printed | Correct | Class | Novelty |
|---|---|---|---|---|---|
| F1 | Table III, whole k_t column (p.100–115) | 2.5362−5 at sea level | 2.5326−2 (eq 53) | d + b: ×10⁻³ scale, and mantissa 0.144 % high; the column fits c ≈ 2.65019e-6 (1101/1102) | Scale known (Gursel 2015; Wolfram 2020). **Mantissa novel** |
| F2 | Table 10, k_t,0 (p.20) | 2.5326 × 10⁻³ | 2.5326 × 10⁻² | d | novel |
| F3 | Table 10, L0 and ν0 (p.20) | 6.6328e-8, 6.9193e9 | 6.6332e-8, 6.9189e9 (eqs 47/49; also Table II) | c (±4.3 ulp; fits σ = 3.65012e-10) | novel |
| F4 | Table 10, v_m0 (p.20) | 23.643 | 23.6444 | c (minor, −1.4 ulp) | novel |
| F5 | Table 10 title | "Seal-level" | "Sea-level" | c (text) | novel |
| F6 | Table 11, k_t and N divisors (p.20) | 6.226477504e-3; 3.531466672e2 | 6.226477504e3; 3.531466672e1 | d | novel |
| F7 | Table 2: R*, r0, σ, S (p.2) | e-3; e6 km; e-1 m; 110 | e3; e3 km; e-10 m; 110.4 | d/c | known (Gursel 2015) |
| F8 | p.4 text, β | 1.458 × 10⁶ | 1.458 × 10⁻⁶ | d | novel |
| F9 | S = 110 (Table 2, p.4) vs 110.4 (eq 51 text) | — | tables use 110.4 (779/782 vs 0/781) | c | known (Gursel 2015) |
| F10 | Table 8, H = 84500, M/M0 (p.9) | 0.999679 | ≈0.999625 | c (breaks monotonicity, +54e-6) | novel |
| F11 | Six pressure and ratio columns | e.g. 8.4559+2 | 8.4560+2 if rounded | b: truncated, not rounded | not documented |
| F12 | P torr column | — | uses 101325/760, not Table 1's 133.322 | b (benign) | not documented |
| F13 | Geometric pages above ~60 km | ≤1.3 ulp off | — | b: H(Z) ≈ 0.03–0.06 m low; likely low-precision H in the original program | not documented |
| F14 | Table 8 H↔Z | up to 0.12 m off | eq 18 | b (minor) | not documented |

**Negative result.** No isolated typo was found in Tables I–III, 0–86 km. Every large OCR-level discrepancy was a misread.

**On the letter's question.** "2.5362 vs 2.5326" is a real discrepancy: the Table III column is systematically 0.144 % above eq 53, in addition to the factor 1000. Table 10 has the right mantissa but the wrong exponent.

## Novelty sources checked

- **Y. Gursel's 2015 letter**, appended to the NTRS scan (`docs/usatm.txt`, lines 7350–7436). It covers Table 2 R*, r0, S and σ, and the Table III k_t factor 1000.
- **Wolfram Community thread** https://community.wolfram.com/groups/-/m/t/2123140 (2020). StandardAtmosphere returns k_t = 2.5362e-5, "too low by 3 orders". The mantissa is not discussed.
- **Searched with no errata found:**
  - PDAS (Carmichael) atmos.html and atmosrefs.html
  - Wikipedia Talk:U.S. Standard Atmosphere
  - NASA/NOAA errata
- **ISO 2533/ICAO** use a different k_t formula (sea level 2.5339e-2), so it is not a source of the 2.5362.

## Lean theorems (`Formal/StandardsAudit/USSA1976.lean`, namespace `StandardsAudit.USSA1976`)

- **Table 2:** `table2_Rstar_factor_1e6`, `table2_k_vs_Rstar_over_NA`, `table2_r0_factor_1e3`, `table2_sigma_factor_1e9`
- **Table 11:** `table11_N_factor_off_by_10`, `table11_kt_factor_off_by_1e6`
- **Table 8:** `table8_entry_inconsistent`, `table8_Z_of_84500`
- **k_t:**
  - `kt53_sea_level_bounds`
  - `tableIII_kt_sea_level_wrong`
  - `table10_kt0_exponent_off_by_10`
  - `tableIII_kt_coefficient_ratio`
  - helpers `yTen_pow`, `big_lo_nat`, `big_hi_nat`, `root_ge`, `root_le`, `yTen_ge`, `yTen_le`, `sqrt_288_15_bounds`
- **Viscosity:** `mu0_with_S110_disagrees`, `mu0_with_S110_4_agrees`

## Data files

- `data/merged.csv`: every compared cell (both passes, printed vs model, ulp error).
- `data/cell3.csv`: third-read results.
- `data/cand_big.csv`: the 559 large-error candidates, all visually reviewed.
- `data/dHfit.csv`: the geometric H-offset fit.
- `data/table8_check.json` and `data/table10_11_check.json`.
- `data/crops/`: crops of all findings.
