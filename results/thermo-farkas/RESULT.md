# M2: Exact Farkas certificates for inconsistencies in NIST-JANAF

Date: 2026-12-08. Scope: **all 1795** NIST-JANAF text tables (janaf.nist.gov/tables/*.txt, fetched sequentially with a 0.3 s gap) plus the electron-gas table (HTML). For 13 findings, the printed 4th edition (Chase 1998, scanned page images at janaf.nist.gov/pdf) was compared by eye. Crops are in `data/pdf/`.

**Headline.** JANAF is **not** internally consistent to its printed precision. Across about 400,000 exact checks, **3,971 infeasible checks** have an exact rational certificate. They lie in **526 of 1795 tables** (1269 tables pass everything). They fall into five kinds:

1. **Web transcription defect (dominant).** In the online txt and html renditions, the first data row after every phase-transition line or `FUGACITY = 1 bar` line has its ΔfH, ΔfG and log Kf columns space-separated. The **minus signs are dropped**: 472 rows in **457 tables**, which is 25% of the database. Two cases were checked against the book: AlBr3(cr) 400 K, where the book has −554.791 / −471.592 and the web has 554.791 / 471.592; and Al(cr,l) 2800 K, where the book has −293.901 and −0.018 and the web has 293.901 and 0.018. **The printed book is correct.** Any software that scrapes janaf.nist.gov silently gets wrong-sign formation data at these rows. Re-signing those rows mechanically (`src/repair_check.py`) removes 469 of the 472 log Kf violations and 1458 of the 1466 sign-row violations overall.
2. **Web tables that are not the printed table (3 tables).** For B1H1O2(cr), Al1Cl4Na1(cr) and B8K2O13(l), the web file has ΔfG and log Kf columns (and, for B-133, S and ΔfH too) that differ from the book page. The web versions are inconsistent. For example, web HBO2(cr) has ΔfG(298.15) = −486.201, while the book has −734.994, which is exactly what ΔfH − TΔfS gives. Web NaAlCl4 has −996.454 where the book has −1041.574.
3. **Typos and numerical defects present in the printed book (verified on the page images).**
   - Hf(ref/cr/cr,l): −[G−H(Tr)]/T printed as **−65.394** and −45.871 at 100 and 200 K. The identity requires +65.393.
   - S3…S7(g): −[G−H(Tr)]/T ≠ S at T = Tr (S3: 304.899 against S = 269.517). They must be equal by definition.
   - K2B4O7(l): S(1900) printed as 888.108. The row identity, both neighbours and the (cr,l) composite table all require 889.108.
   - N2+(g): the 200 K row repeats the 298.15 K values of Cp and S.
   - NaAlO2(cr): H(298)−H(0) = 23.794 kJ, but S(298) = 70.400 J/K. Since H(298)−H(0) = ∫T dS ≤ 298.15·S(298) = 20.99 kJ, this is **impossible for any Cp ≥ 0**.
   - H2O2(g): S(200) = 210.632 is inconsistent with S(298.15) and H(298.15)−H(200) under Cp ≥ 0. The low-temperature block is off by several J/K.
   - Cs(g)/Cs(ref) at 4400–4500 and 5100–5200 K: second-law violations of 17–27 J/mol.
4. **Not checked against the book.** The same kind of defect, but the page was not inspected:
   - K, Rb, Mn high-T second-law violations (4–11 J/mol);
   - NH4Cl(cr), Mg(OH)2(cr), SrCl2(cr,l), CH3SiF3(g) at 0→100 K: the H(0) offset is impossible given S(100), or is printed as `0.`;
   - transition-row typos in Hf(l) 2500 K (dH 66.307 where the row identity needs 63.307), KBO2(l) 1220 K, Al-053, B-134, Li, NaOH(l), Li2TiO3(l);
   - one log Kf rounding inconsistency, Fe(cr) 1200 K, 9e-4 in log units.
5. **Cross-table (formation) inconsistencies: a species table against its own reference-element tables.**
   - **Cr: 12 compound tables.** ΔfH(T) is off by a *constant* 0.1025 kJ per Cr atom for T ≥ 400 K: 0.103 kJ for CrN and CrO_x, 0.206 for Cr2O3 and Cr2N, 0.31 for Cr3C2, 0.72 for Cr7C3 and 2.38 for Cr23C6. This is the signature of compounds computed against a different Cr(ref) between 298 and 400 K. The current Cr(ref) contains the 311.5 K Néel λ-anomaly. **Stale reference data, not a typo.**
   - **W: 22 gaseous tungsten-compound tables.** Small (0.002–0.05 kJ) systematic violations above 3600 K, the region near W melting (3680 K), where the W(ref) table changed.
   - **13 tables with large, T-growing ΔfH/ΔfG mismatches (up to hundreds of kJ):** HS(g) and S2O(g), where the residual is exactly proportional to the number of S atoms, so the S(ref) is stale; H2P(g), Be4O4(g), PbCl4(g), KH(cr), CH+(g), CH3SiCl3(g), CH3SiF3(g), Hg2F2(cr), CsOH(l), Na3AlF6(l) and one ICl/B4C row. For HS(g) the printed book was checked and **agrees with the web**, so the inconsistency is in the published book itself.

All findings, with their exact gap, category and the Lean theorem name, are in `findings.csv`. Exact certificates are in `certificates.json`.

## Method

Every printed decimal d with k decimals is read as the exact interval [d − ½·10⁻ᵏ, d + ½·10⁻ᵏ]. Temperatures are exact grid values or 298.15; transition temperatures with printed decimals also get intervals. No floating point is used anywhere (Python `fractions`). A check is infeasible when **no** choice of true values inside all the printed intervals satisfies the identity. The certificate is a Farkas vector: the multiplier λ = ±1 on the identity plus bound multipliers |λ a_j|, giving an exact positive slack. `src/certs.py` re-derives and verifies all 3925 linear and log Kf certificates independently from the printed tokens (3925 of 3925 verified). The 46 composite-table findings are pairwise interval disjointness and are checked only in Lean.

| Family | Identity (published columns) | Checks | Infeasible | Tables |
|---|---|---:|---:|---:|
| A row | −[G−H(Tr)]/T = S − 1000·(H−H(Tr))/T | 82,651 | 18 | 12 |
| B log Kf | log Kf = −1000·ΔfG/(R T ln10), **any R ∈ [8.3142, 8.3146]** | 80,310 | 472 | 457 |
| C second law | T₁(S₂−S₁) ≤ 1000(H₂−H₁) ≤ T₂(S₂−S₁), consecutive rows (assumes Cp ≥ 0 and latent heats ≥ 0) | 82,198 | 28 | 22 |
| D1 formation H | ΔfH(T) − ΔfH(Tr) = [H−H(Tr)]_sp − Σν[H−H(Tr)]_ref (electron gas for ions) | 70,841 | 1,775 | 494 |
| D2 formation G | ΔfG = ΔfH − T(S_sp − Σν S_ref)/1000 | 72,577 | 1,632 | 494 |
| E duplicates | Cp and S of each (cr,l) composite table = the same-T single-phase (cr)/(l) value | 12,682 | 46 | 7 |
| **Total** | | **401,259** | **3,971** | **526** |

Gap units: A in J K⁻¹ mol⁻¹; B in log₁₀ units; C in J mol⁻¹; D in kJ mol⁻¹; E in the column's own units.

Notes:
- JANAF's effective R, back-solved from every row with |log Kf| > 200, is 8.31430. The range above also covers all CODATA values, so the result does not depend on the choice of constant.
- ln 10 bounds are proved in Lean (`Log10.lean`).
- 11 formulas could not be parsed for the D checks.
- C uses consecutive rows only. A chained LP over a whole table could find more.

## Selected certified inconsistencies

Each Lean theorem is `¬ ∃ true values, (each rounds to its printed string) ∧ (identity)`. All names below are in namespace `ThermoFarkas`.

| Species (table) | Quantity / check | Printed | Exact gap | Kind | Lean theorem |
|---|---|---|---|---|---|
| AlBr3(cr) (Al-010) | log Kf vs ΔfG, 400 K | ΔfG 471.592, log K 61.584 | 123.16 log units | web sign drop (book: −471.592) | `janaf_Al_010_B_400` |
| Al(cr,l) (Al-004) | log Kf vs ΔfG, 2800 K | 0.968 / 0.018 | 0.0355 | web sign drop (book: −0.018) | `janaf_Al_004_B_2800` |
| HBO2(cr) (B-049) | ΔfG vs ΔfH, S at 298.15–1500 K | ΔfG −486.201 | up to 1699.5 kJ | web ≠ book | `janaf_B_049_D2_1500` |
| NaAlCl4(cr) (Al-030) | ΔfG vs ΔfH, S | −996.454 | up to 149.9 kJ | web ≠ book | `janaf_Al_030_D2_1000` |
| K2B8O13(l) (B-133) | row identity at 600 K; log Kf at 300 K | 399.165; 966.926 | 4.9975; 6.33 | web ≠ book | `janaf_B_133_A_600`, `janaf_B_133_B_300` |
| K2B4O7(l) (B-116) | S(1900) | 888.108 | 0.99932 = 18987/19000 J/K | book typo (889.108) | `janaf_B_116_A_1900`, `janaf_B_116_C_1800_1900` |
| Hf(ref) (Hf-001; same in Hf-002/005) | −[G−H]/T at 100 K | −65.394 | 130.781 J/K | book sign typo | `janaf_Hf_001_A_100` |
| S3(g) … S7(g) (S-016…020) | −[G−H]/T = S at Tr | 304.899 vs 269.517 | 35.381 to 209.491 J/K | book typo | `janaf_S_016_A_298_15` … |
| N2+(g) (N-024) | rows 200 → 298.15 K | S identical | 2857 J/mol | book copy error | `janaf_N_024_C_200_298_15` |
| NaAlO2(cr) (Al-073) | H(298)−H(0) against S, 0→100 K | −23.794 at 0 K | 11376.5 J/mol | book physical inconsistency | `janaf_Al_073_C_0_100` |
| H2O2(g) (H-070) | 200 → 298.15 K, second law | S(200) 210.632 | 802.1 J/mol | book physical inconsistency | `janaf_H_070_C_200_298_15` |
| Cs(g), Cs(ref) | 4400 → 4500 K | S 237.756 | 17 J/mol | book numerical defect | `janaf_Cs_005_C_4400_4500` |
| HS(g) (H-046) | D1 at 6000 K | ΔfH column | 90.70 kJ (D2: 515.9) | stale S(ref) in book | `janaf_H_046_D1_6000` |
| S2O(g) (O-011) | D2 at 6000 K | | 1031.8 kJ | stale S(ref) | `janaf_O_011_D2_6000` |
| Cr3C2, Cr7C3, Cr23C6, CrN, CrO, CrO2, CrO3, Cr2N, Cr2O3 ×3 | D1, 400–2900 K | | 0.103 × n_Cr kJ (constant) | stale Cr(ref) | `janaf_C_151_D1_1700`, `janaf_Cr_0xx_D1_*` |
| 22 W-compound gases | D1/D2, 3600–6000 K | | 0.002–0.05 kJ | stale W(ref) | `janaf_O_096_D1_5200` … |
| PbCl4(g), Be4O4(g), CH+(g), KH(cr), Hg2F2(cr), H2P(g), CH3SiX3(g) | D1/D2 | | 50–1800 kJ | formation column inconsistent | see `findings.csv` |
| Hf(l) (Hf-004) | transition row at 2500 K | dH 66.307 | 1.1996 J/K | typo (63.307) | `janaf_Hf_004_A_2500_000` |
| K2B4O7(cr,l) vs (l) | duplicate S(1900) | 889.108 vs 888.108 | 0.999 | duplicate disagreement | `janaf_B_117_E_S_1900` |

## Lean 4 formalisation

The files are in `lean/Formal/ThermoFarkas/`. All are generated by `src/gen_lean.py` except `Log10.lean` and `Basic.lean`.

- `Log10.lean`: proves 2.302585092 < log 10 < 2.302585094, using the Mercator series with Mathlib's remainder bound plus `log_two` bounds.
- `Basic.lean`: defines `Rnd x v u := v−u ≤ x ≤ v+u` and `RRange R`, and encloses R·ln10.
- `RowIdentity.lean`: 18 theorems (family A). Two have rounded transition T and use `nlinarith` with McCormick products.
- `LogK.lean`: 472 theorems (B). The bilinear identity `K·(R·T·log 10) = −1000 G` uses the real `Real.log 10` with any R in range; the proofs are McCormick plus `nlinarith`.
- `SecondLaw.lean`: 28 theorems (C).
- `FormationEnthalpy.lean` and `FormationGibbs.lean`: 494 + 494 theorems (D1, D2). This is one representative row per table, the one with the largest gap; every row has a certificate in `certificates.json`.
- `Composite.lean`: 46 theorems (E).

That is **1552 theorems** in total. All were checked with `lake env lean -j1 <file>` with **0 errors** (Composite.lean gives only linter warnings). Times are 22–202 s per file, single-threaded. `Log10` and `Basic` were built as single modules with `lake build Formal.ThermoFarkas.Log10` and `lake build Formal.ThermoFarkas.Basic`, because the other files import them; there was no full build. A negative control, refuting a *consistent* row (H2O(g), 1000 K), fails as expected.

**Trusted base:**
- Lean kernel, Mathlib, and `linarith`/`nlinarith` (whose certificates the kernel re-checks). No `native_decide`.
- The transcription from printed token to Lean literal is done by the generator. Each docstring cites the raw line.
- The modelling statements: column definitions; for C, Cp ≥ 0 and latent heats ≥ 0; for D, JANAF's reference-state and electron conventions.

## What is and is not claimed

- These are certified contradictions *among the published numbers*. They say nothing about which number is wrong. The categorisation above (web vs. book, typo, stale reference) comes from human inspection of 13 printed pages plus the residual patterns. It is not formal.
- The C and D checks assume the tables' own conventions. "Stale reference" is the most plausible explanation for the constant-per-atom offsets, not a proof of history.
- **Step 4 (cross-database Hess networks) was not done.** JANAF's stated ΔfH uncertainties exist only in the scanned page images, not in the machine-readable files. A meaningful JANAF-vs-ATcT or JANAF-vs-Burcat interval network therefore needs either OCR of about 1800 headers or WebBook scraping well beyond the "small number of requests" limit. The infrastructure (interval semantics, certificate emitter, Lean generator) carries over directly.
- Prior art is in `STATUS_CHECK.md`. I found no published errata list for the 4th edition or its online renditions, and no exact or certified audit of JANAF.

## Files

All paths below are relative to `./lean-frontiers/thermo-farkas/`.

- `src/janaf.py`: exact parser.
- `src/check.py`: checks A–D, which write `results.json`.
- `src/composite.py`: check E, which writes `results_composite.json`.
- `src/repair_check.py`: sign-drop diagnosis, which writes `results_repaired.json`.
- `src/certs.py`: Farkas certificates, which write `certificates.json`.
- `src/summarize.py`: writes `findings.csv`.
- `src/gen_lean.py`: generates the Lean files.
- `src/fetch_janaf.sh` and `src/bookpage.sh`: data download and book-page rendering.
- `data/janaf/`: the 1795 raw tables (17 MB).
- `data/pdf/*.png`: book-page crops used for verification. The PDFs were deleted.

Total disk use is about 26 MB.
