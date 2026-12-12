# Machine-checked arithmetic and dimensional audit of public engineering standards

Date: 2026-12-12. Documents (all freely downloadable):
- NIST SP 811 (2008), Appendix B (nvlpubs.nist.gov), and the NIST web edition of Appendix B (updated 2025-08-18);
- NIST Handbook 44 (2026), Appendix C, PDF and Word (nist.gov). The same tables appear in NIST Handbook 133 (2027), Appendix E;
- MIL-HDBK-217F base document (1991), Notice 1 (1992) and Notice 2 (1995). Distribution A, from a university mirror, because ASSIST and NAVSEA reject scripted downloads;
- U.S. Standard Atmosphere 1976 (NTRS 19770009539). See `ussa1976/NOTES.md` and the USSA section below.

A finding is reported only if (i) it was recomputed in exact rational arithmetic, or with mpmath at 40–60 digits for exp, log and non-integer powers, from the document's own definitions, and (ii) it was confirmed by eye on the page image. Crops are in `data/crops/`.

## Coverage

| Document | Entries checked | Method | Result |
|---|---:|---|---|
| SP 811 B.8 + B.9 | 889 rows (445 + 444); 837 modelled, 52 non-derivable (data-based units such as inHg at 60 °F or Btu at 39 °F) | Units are parsed from the printed symbols into an exact typed model (Fraction × π^k, an 8-component dimension vector). From-unit and to-unit dimensions are compared, and the factor is compared with the printed mantissa (bold = exact). B.8 is cross-checked against B.9 on 470 matching pairs. | All 837 modelled rows are dimensionally consistent. 815 are correct (294 exact, 521 correctly rounded). 1 exponent error, 1 symbol error, 1 non-conventional value. 0 rounding errors. |
| HB 44 App. C §4 | 661 numeric matrix cells (tables of length, survey measure, area, volume, dry and liquid measure, mass, pressure) | Exact recomputation from the Word source; underline = exact | 1 decimal-shift error (×10). 12 pressure cells whose printed digits beyond the 7th significant figure are wrong. 1 misrounding. |
| HB 44 App. C §5 | about 150 "equivalents", screened by hand; 11 recomputed exactly by script (`src/hb44_equiv.py`) | Exact | 1 missing decimal point (×10⁴). 1 entry inconsistent with its own exact companion. 1 false "(exactly)". 3 entries off by more than 1 in the last digit. 4 misroundings of 0.5–0.9 in the last digit. |
| MIL-HDBK-217F (current pages) | 1,145 table entries in 19 tables (microcircuit π_T, 248 entries; C₂ package rates; resistor π_T, π_P, π_S; capacitor π_T, π_C, π_V; diode and transistor π_T, π_S, π_R, λ_b, π_A; coil π_T; motor α_B, α_W; relay λ_b, π_L; switch π_L, π_C; connector π_T, ΔT), plus 3 worked examples | Transcribed by eye from page images (zoomed 200 dpi crops for dense tables); formulas read from the same pages | **No substantive table error.** 3 last-digit slips (one exactly at a rounding tie). 1 rounded row label. 1 model-domain defect (PIN-diode π_R < 0). |

## Confirmed findings

| # | Document, location | Printed | Recomputed (exact) | Class | Lean theorem | Novelty |
|---|---|---|---|---|---|---|
| S1 | **SP 811 §B.9, "Thermal Resistivity"** (printed p. 62; PDF p. 74): °F·h·ft²/(Btu_th·in) → m·K/W | **6.938 112 E+04** | 164 592 000 000/23 722 880 951 = 6.938 111 79 (B.8 prints E+00, which is correct) | **Exponent error, factor 10⁴.** Present in the 2008 PDF and in NIST's current web edition (updated 2025-08-18). | `sp811_B9_thermRes_wrong`, `sp811_B8_thermRes_ok`, `thermRes_dim` | New. No report found. |
| S2 | SP 811 §B.8 (p. 45): "British thermal unit_th (**Btu_IT**)" → J, 1.054 350 E+03 | symbol Btu_IT | factor matches Btu_th | Symbol label error (the factor is right) | — | Already corrected in the web edition (shows Btu_th). |
| S3 | SP 811 §B.8 and §B.9: calorie (15 °C) → J | 4.185 80 | CIPM 1950 / IUPAC / ISO 80000-5: 4.1855 | Value disagrees with the internationally adopted value by 3×10⁻⁴ J, while printed to 6 figures (60× its own rounding interval). Inherited from the ANSI/IEEE 268 lineage. | `sp811_cal15_not_conventional` | Probably unremarked. Low impact. |
| H1 | **HB 44 (2026) App. C §4, "Units of Mass Not Greater Than Pounds and Kilograms"** (p. C-18): 1 avoirdupois dram → apothecaries or troy ounces | **0.569 661 5** | 875/15 360 = 0.056 966 15 | **Decimal shift, factor 10.** The same row's own troy-pound cell (0.004 747 179 × 12 = 0.056 966 15) contradicts it. Also in HB 133 (2027) App. E. | `hb44_dram_troy_wrong`, `hb44_dram_troy_corrected` | New. No report found. |
| H2 | **HB 44 App. C §5, Units of Area** (p. C-23): "1 square inch = **6 451 6** square centimeters (exactly)" | 6 451 6 (no decimal point) | 6.4516 exactly | **Missing decimal point (reads as 64 516; factor 10⁴).** Also in HB 133 (2027). | `hb44_square_inch`, `hb44_square_inch_printed_wrong` | New. |
| H3 | **HB 44 App. C §5, Units of Capacity or Volume** (p. C-26): "1 water ton (English) = **270.91** U.S. gallons; 224 British Imperial gallons (exactly)" | 270.91 | 224 × 4.546 09 L / 3.785 411 784 L = **269.012 78** | Wrong value, inconsistent with the exact equivalent in the same cell (+1.9 gal, +0.7 %). Also in HB 133. | `hb44_water_ton_wrong`, `hb44_water_ton_corrected` | New. Third-party converters give 269.01. |
| H4 | HB 44 App. C §5, Units of Length (p. C-22): "1 millimeter = 0.039 370 1 inch (exactly)" | 0.039 370 1, "exactly" | 1/25.4 = 0.039 370 078 7… | False exactness claim | `hb44_mm_inch_not_exact` | New. Minor. |
| H5 | HB 44 App. C §4, Units of Pressure (p. C-20): 1 kPa = 0.145 037 744 psi; 1 psi = 51.714 918 1 mmHg; 1 kPa = 7.500 615 05 mmHg; 1 mmHg = 0.535 255 057 inH₂O, etc. (12 cells) | 9–10 significant figures | 0.145 037 737 7; 51.714 925 2; 7.500 615 76 (conventional mmHg = 133.322 387 415 Pa; psi exact) | Reciprocals were computed from *rounded* values (6.894 757 kPa, 133.3224 Pa, 249.082 Pa). The digits past the 7th significant figure are wrong, by up to 300 units in the last printed place. Spurious precision. | `hb44_kPa_psi_wrong`, `hb44_psi_mmHg_wrong` | New. Minor (relative error ≤ 1.4×10⁻⁷). |
| H6 | HB 44 App. C §5: 1 km² = 247.104 acres; 1 bushel = 35.238 L; 1 British fl oz = 28.412 mL | | 247.105 38; 35.239 07; 28.413 06 | Off by 1.1–1.4 units in the last digit (truncated rather than rounded) | `hb44_km2_acres_wrong`, `hb44_bushel_liters_wrong`, `hb44_brit_floz_wrong` | New. Minor. |
| H7 | HB 44 App. C §5: hectoliter 26.418 gal (26.417 2); British quart 69.354 in³ (69.354 86); cubic foot 28.316 L (28.316 85); US fl oz 29.573 mL (29.573 53). §4: 1 Pa = 0.007 500 615 mmHg (…615 76) | | | Misrounding by 0.5–0.9 of the last unit | — | Minor. |
| H8 | HB 44 App. C §4 mass tables: "apothecaries scruple (**dr ap**)" in one table ("s ap" elsewhere); "apothecaries pound (**lb**)" | | | Symbol label inconsistencies | — | Minor. |
| M1 | **MIL-HDBK-217F §6.2, p. 6-5** (Revision F; not superseded by either notice), PIN-diode power rating factor π_R = 0.326 ln(P_r) − 0.25 | table: 0.50 for P_r ≤ 10 W | formula < 0 for all P_r < e^{0.25/0.326} ≈ 2.15 W; at 1 W it equals −0.25 | **Model-domain defect.** The table bins hide it, but a formula-based implementation gives a negative failure rate for most small-signal PIN diodes. | `pin_piR_negative`, `pin_piR_one` | New as far as we found. Commercial tools may clamp silently. |
| M2 | MIL-HDBK-217F N2 p. 15-2, connector default insert temperature rise, 22 gauge, 9 A | 57 | 0.989·9^1.85 = 57.616 | Last-digit slip | `connector_deltaT_22ga_9A` (exact, via the 20th power) | Minor. |
| M3 | MIL-HDBK-217F N2 p. 13-1, relay λ_b, 85 °C rating, T_A = 85 °C | .021 | .020 39 | Last-digit slip (0.6 of the last unit) | — | Minor. |
| M4 | MIL-HDBK-217F N2 p. 9-2, resistor π_P row label ".13" W | .44 | P^0.39 is .451 at .13 W but .444 at 1/8 W | Rounded row label; the table was computed at 0.125 W | — | Benign. |

Also observed: in the MIL-HDBK-217F capacitor worked example (N2 §10.2) the voltage stress S = 0.6768 is rounded to 0.68 before π_V is evaluated, which gives 2.9 instead of 2.8. This is benign intermediate rounding. The final λ_p = 0.049 is correct for the stated factors. The 217F worked examples in §6.15 and §12.1 were recomputed and are correct.

**Not errors (checked and cleared).** The extractor flagged the SP 811 5/9 factors (°F→°C, °R→K) as "bold but inexact". The page image shows they are *not* bold; the flag was an extraction artefact. The microcircuit π_T table (Notice 1 p. 5-13, 248 entries, including the GaAs columns with T_ref = 423 K) and the C₂ table (72 entries) are correct to their printed precision.

## U.S. Standard Atmosphere 1976 (NTRS 19770009539)

Details are in `ussa1976/NOTES.md`, `ussa1976/findings.json` and `ussa1976/data/crops/`.

**Coverage.** Tables I–III (metric), 0–86 km, with about 25,600 cells where two OCR passes agree. Every column was checked against the document's equations at 40 digits. 3,894 out-of-tolerance cells were re-read, and the 559 remaining large candidates were checked by eye. All of them were misreads. Tables 2, 8, 10 and 11 and the text constants were hand-transcribed. **Not covered:** English Tables IV–V, Tables VI–VIII, and anything above 86 km.

| # | Location (printed page) | Printed | Recomputed | Class | Lean | Novelty |
|---|---|---|---|---|---|---|
| U1 | **Table III k_t column** (pp. 100–115), sea level | 2.5362−5 J/(m s K) | eq 53: 0.025 325 8 | The ×10³ exponent error is known. **The mantissa is systematically 0.144 % high: 1,101 of 1,102 entries fit eq 53 with coefficient 2.650 19e-6 instead of 2.646 38e-6.** | `kt53_sea_level_bounds`, `tableIII_kt_sea_level_wrong`, `tableIII_kt_coefficient_ratio` | ×10³ known (reader letter appended to NTRS, 2015; Wolfram Community 2020). The letter asked whether 2.5362 or 2.5326 is right. **The systematic 0.144 % is new.** |
| U2 | Table 10 (p. 20), k_t,0 | 2.5326 × 10⁻³ W/(m K) | 2.5326 × 10⁻² | Exponent error, ×10 | `table10_kt0_exponent_off_by_10` | New |
| U3 | Text p. 4, Sutherland β | 1.458 × 10⁶ | 1.458 × 10⁻⁶ | Exponent sign (×10¹²) | — (eye-confirmed) | New |
| U4 | Table 11 (p. 20), divisors for N and k_t | 3.531 466 672e2; 6.226 477 504e-3 | e1; e3 | Exponent errors (×10, ×10⁶) | `table11_N_factor_off_by_10`, `table11_kt_factor_off_by_1e6` | New |
| U5 | Table 10 (p. 20): L0, ν0, V_m,0, and the title | 6.6328e-8; 6.9193e9; 23.643; "Seal-level" | 6.6332e-8; 6.9189e9; 23.6444 | L0 and ν0 are reproduced with σ = 3.650 12e-10 instead of 3.65e-10, and disagree with Table II | — | New, minor |
| U6 | Table 8 (p. 9), M/M0 at H = 84 500 m | 0.999 679 | ≈ 0.999 625 | Breaks monotonicity: Z = 85 638.4 m lies above the 85 500 m entry of 0.999 641 | `table8_entry_inconsistent`, `table8_Z_of_84500` | New, minor |
| U7 | Table 2 (p. 2): R*, r0, σ, and S = 110 vs 110.4 | | | Exponent errors and a value mismatch. The tables use S = 110.4 (779 of 782 μ entries match; none match with 110). | `table2_*`, `mu0_with_S110_disagrees`, `mu0_with_S110_4_agrees` | Known (reader letter) |
| U8 | Conventions | | | Benign. Six columns are truncated, not rounded. The torr column uses 101325/760. The geometric pages above 60 km are off by ≤ 1.3 ulp. | — | Not documented |

No isolated wrong entry was found in Tables I–III between 0 and 86 km.

## Why it matters

- **HB 44** is adopted into law by U.S. states for commercial weights and measures, and **HB 133** governs net-content checking of packaged goods. H1–H3 are not rounding issues. They are wrong by factors of 10 and 10⁴, or inconsistent within a single cell. A user copying "6 451 6" or "0.569 661 5" gets a result off by four or one orders of magnitude.
- **SP 811** is NIST's reference for unit conversion, and its factors are copied verbatim into converters, textbooks and software. S1 is a 10⁴ error in a thermal-insulation conversion (thermal resistivity, used in building and cryogenic insulation work). It survives in the current web edition.
- **MIL-HDBK-217F** is still the most widely used reliability-prediction handbook in defense and aerospace. Its π-factor tables are clean. The one real defect is in a formula (M1), and it bites exactly when software evaluates formulas instead of reading tables.

## Lean 4 formalisation

Files are in `lean/Formal/StandardsAudit/`. Each is checked with `lake env lean <file>`. The axioms are only `propext`, `Classical.choice` and `Quot.sound`. `thermRes_dim` uses none.
- `Units.lean`: a dimension-vector type `Dim` (L, M, T, I, Θ), typed quantities `Qty d` with exact rational values, and `factor : Qty d → Qty d → ℚ`, which only type-checks for equal dimensions. It also holds the exact definitions of inch, foot, pound, g_n, lbf, °F interval, Btu_IT and Btu_th (with proofs of their exact values).
- `NistTables.lean`: S1 (including the dimension proof of the row), S3, H1–H6.
- `MilHdbk217F.lean`: M1 (for all 0 < P ≤ 2, via log 2 < 0.6931471808) and M2 (by comparing 9³⁷ with (57.5/0.989)²⁰).
- `USSA1976.lean`: the US Standard Atmosphere workstream (see below).

## Files

- `src/sp811_extract.py`, `src/sp811_entries.py`, `src/sp811_model.py`, `src/units.py`, `src/sp811_audit.py`: SP 811 pipeline. Output in `data/sp811_results.json`.
- `src/hb44_extract.py`, `src/hb44_audit.py`, `src/hb44_equiv.py`: HB 44 pipeline. Output in `data/hb44_results.json` and `data/hb44_equiv_results.json`.
- `src/m217_check.py` and `data/m217/*.txt`: MIL-HDBK-217F transcriptions (each with its source page and formula) and the checker.
- `data/crops/`: page crops for each confirmed finding.
