# PSD audit of prescribed regulatory correlation matrices (status 2026-12-12)

## TL;DR

- **The Basel FRTB GIRR delta tenor matrix (MAR21.46) is not positive semidefinite.** For the base (medium) matrix this is **not new: Zhan (2021, SSRN 3934013) already showed it** (see Novelty below). This holds in all three MAR21.6 scenarios, and both for the exact formula and for the printed Table 2. It is **proved in Lean 4 / Mathlib** with only the standard axioms (`propext`, `Classical.choice`, `Quot.sound`).
  - The simplest witness is a **plain 3-tenor butterfly**: WS = (−1, +2, −1) on 6m / 3y / 15y gives xᵀρx = −0.153.
  - So K_b = √max(0, ·) = 0 for a nonzero, economically ordinary position.
  - The 10-tenor witness (164, −553, 363, −6, 228, −97, 77, −485, −148, 459) is negative in all three scenarios. The SBM takes the maximum over scenarios (MAR21.7), so its GIRR delta charge is zero.
- **The 40% floor is not the cause.** The unfloored kernel exp(−θ|T_k−T_l|/min(T_k,T_l)) is itself indefinite:
  - numerically for every θ ∈ (0, 0.139];
  - in Lean, for every θ ∈ (0, 1/29], which contains the prescribed 3%.
  - The ratio distance |s−t|/min(s,t) breaks the angle triangle inequality: arccos ρ(6m,3y) + arccos ρ(3y,15y) = 58.1°, but arccos ρ(6m,15y) = 65.2°. That would force ρ(6m,15y) ≥ 0.528, whereas the rule gives 0.419.
  - So lowering θ cannot repair it. The scout's "floored max(f,c) kernel" framing is wrong for GIRR. A floor *can* break PSD in general, and Lean proves that too, but it is not what happens here.
- **The same defect reaches every vega bucket.**
  - The MAR21.93/94 option-maturity kernel (α = 1%, maturities 0.5/1/3/5/10) is indefinite: medium −0.018, low −0.040. Proved in Lean.
  - Two vega factors on the same underlying have delta correlation 1, so every vega bucket in every risk class contains this matrix.
  - A vega-neutral calendar book (2, −3, 0, −1, 2) gets zero vega capital in the medium and low scenarios. In the high scenario, where all entries cap at 100%, it also gets exactly 0.
- **Other FRTB structures (numerical):**
  - CSR non-securitisation inter-bucket γ is indefinite in the base scenario (BIS scope, −0.220). Equity γ is indefinite in the high scenario (−0.231).
  - In both cases, when every bucket holds one risk factor, the MAR21.4(5)(b) "alternative S_b" fallback changes nothing. The across-bucket radicand stays negative and **the rule text then has no defined value.**
  - The 100% cap in the high scenario also breaks PSD in CSR, CTP, non-CTP, equity and commodity buckets. These effects are mostly tiny (≈ −10⁻³). They are material for CSR index buckets with several indices (−0.324) and for non-CTP with several tranches (−0.199).
- **ISDA SIMM v2.9 (and v2.8) passes.** Every matrix is PSD, but the IR tenor matrix only barely (λmin = +0.0016; +4·10⁻⁵ with sub-curves, inflation and cross-currency basis).
- **Insurance:**
  - Solvency II module matrices, the adopted ICS matrices and the NAIC RBC structures are PSD.
  - The Solvency II nat-cat region matrices are **not**: windstorm, and flood both before and after 2027. Neither are 58 of 68 zone matrices (worst: Poland hail −13.7), nor Bermuda BSCR Table E.
  - All of these aggregate nonnegative capital amounts and are copositive, so they can never produce zero or negative capital. These are textual and consistency defects, not capital holes.
- **Novelty (updated 2026-12-12 after reading Zhan 2021 in full).**
  - **Anticipated by Zhan (2021), SSRN 3934013, §6** (dated 4 July 2021): the base GIRR tenor matrix is not PSD (his Table 22: eigenvalues −0.165 and −0.1063); a zero-delta-risk portfolio exists (the eigenvector of λ = −0.00017 of the 4×4 submatrix on 1Y/2Y/5Y/10Y, i.e. (−0.513, 0.487, 0.487, −0.513)); this is a capital-arbitrage opportunity; "none of the correlation matrices assigned by FRTB rules are guaranteed to be PSD"; a PSD repair by eigenvalue clipping. We claim no priority for these.
  - **Still new relative to Zhan:** the mechanism (unfloored kernel indefinite for θ ≤ 0.139, Lean for θ ≤ 1/29; floor irrelevant); the high/low GIRR scenario matrices and the 10-tenor witness negative in all three scenarios (Zhan's portfolio has radicand +0.021 in the low scenario, so its MAR21.7 capital is positive); the integer 3-tenor butterfly (Rayleigh quotient −0.025, ~150× Zhan's); the printed Table 2; the Lean certificate; the vega kernel; the CSR and equity γ analysis; the fallback gap for ≥ 3 buckets (Zhan proves the fallback works for 2 buckets); the 100%-cap failures; SIMM and insurance audits; the understatement statistics.
  - CSR γ (medium) and equity γ (high): already stated informally in a GitHub PR (Oct 2026).
  - The paper, the journal package, NOTIFY.md and the FRTB post were reframed on 2026-12-12 to credit Zhan. The Zenodo record 10.5281/zenodo.25140148 still has the old framing until the author uploads a new version.

## 1. Rule text (primary sources; details in `data/frtb_params.md`)

| Jurisdiction | GIRR same-curve tenor correlation | θ | Floor | Table printed? | Scenarios |
|---|---|---|---|---|---|
| BCBS d352 (Jan 2016) para 77 | max(e^(−θ\|Tk−Tl\|/min), 40%) | 3% | 40% | no | high ×1.25 capped at 1; **low = 0.75ρ** |
| BCBS d457 (Jan 2019) / Basel Framework MAR21.46 (version of 23 Mar 2026) | Table 2 plus the formula in fn 13 | 3% | 40% | yes, 10×10, 0.1% | high min(1.25ρ,1); low max(2ρ−1, 0.75ρ) |
| EU CRR Art. 325af(2) (consolidated 29.06.2025) | formula only | 3% (ϑ) | 40% | no | Art. 325h, same as BIS |
| UK PRA, Market Risk ASA (CRR) Part, 325af(2) (from 1 Jan 2027) | formula only | 3% | 40% | no | 325h, same |
| US NPR 2023 (88 FR 64028) and re-proposal 2026 (91 FR 14952), §__.209(b)(1) | **table only** (upper triangle, same values) | not stated | not stated | yes | §__.206(e), same |

Notes:
- **Printed table.** Table 2 is the formula rounded to 0.1%; every entry reproduces. Lean checks the printed table separately: `table2_*`, with the 10-tenor witness at −79211.28 / −121585.72 / −36836.84.
- **Live BIS text.** The current BIS web and PDF text has **lost the fn-13 formula image** (HTTP 404). Only "θ is set at 3%" is visible; the floor and formula survive only in d457.
- **2016 low scenario.** d352's low scenario (0.75ρ) would have made the low GIRR matrix PSD (λmin +0.126). The 2019 change to max(2ρ−1, 0.75ρ) is what makes it indefinite.
- **US preambles.** Both still describe the low scenario as "decrease by 25 percent", which contradicts their own rule text.
- **Other discrepancies** (in `data/frtb_params.md` §6):
  - EU-only γ = 80% for EUR vs ERM-II narrow-band currencies. Its high scenario is indefinite only if there are ≥ 2 such currencies, which is not the case today.
  - The scope of the CSR rating factor differs across BIS, EU, UK and US. In the EU/UK/US-2023 scope the base CSR γ is PSD (+0.099); in the BIS and US-2026 scope it is not.
  - The equity repo reference reads "(a)–(d)" in some versions and "(a)–(e)" in others.
  - Commodity buckets are restructured differently across jurisdictions.
  - The US alone sets a GIRR curvature ρ of 99.8%.

## 2. Findings (λmin per scenario medium / high / low; X = not PSD)

| Structure | Size | Medium | High | Low | Witness / note |
|---|---|---|---|---|---|
| **GIRR delta tenor matrix (exact formula)** | 10 | **−0.1650** | **−0.3611** | **−0.0376** | (164,−553,363,−6,228,−97,77,−485,−148,459): −79458.8 / −121355.8 / −37561.9. Butterfly 6m/3y/15y (−1,2,−1): −0.153 / −0.953 / +0.64. 4-tenor 6m/1y/15y/30y (5,−6,6,−5): −11.49 / −19.29 / −3.68 |
| GIRR Table 2 as printed | 10 | −0.1651 | −0.3609 | −0.0369 | same witnesses (Lean, exact ℚ) |
| GIRR unfloored kernel | 10 | −0.1495 | −0.6306 | −0.0437 | indefinite for θ ≤ 0.139; with the floor, for θ ≤ 0.273 |
| GIRR full bucket, 2 curves + inflation + xccy | 22 | −0.330 | −0.734 | −0.075 | contains the tenor matrix |
| **Vega option-maturity kernel (α=1%)** | 5 | **−0.0182** | 0 (all entries cap to 1) | **−0.0398** | (2,−3,0,−1,2): −0.0833 / 0 / −0.1665. Indefinite for α ≤ 0.0595 |
| GIRR vega (option × underlying maturity) | 25 | −0.0876 | −0.1817 | −0.1714 | Kronecker product of the kernel with itself |
| CSR NS / equity / commodity / FX vega, one underlying | 5 | −0.0182 | 0 | −0.0398 | same kernel |
| **CSR NS γ, BIS scope** | 18 | **−0.2203** | −0.5254 | +0.085 | 6 single-name sector buckets + IG and HY index buckets. Book: long 1 in each of buckets 1–15, short 3 in each index → radicand −3.35 |
| CSR NS γ, EU/UK/US-2023 scope | 18 | +0.099 | −0.126 | +0.324 | high: buckets 1, 2, 9, 10 with (−1,1,1,−1) |
| CSR CTP γ | 16 | +0.122 | −0.097 | +0.342 | |
| Equity γ | 13 | +0.015 | **−0.231** | +0.261 | long 1 in buckets 1–10, short 3 in each of indices 12 and 13 → high radicand −5.75 (medium +1.0) |
| CSR NS bucket (names × 5 tenors × bond/CDS) | 10–30 | +0.0002 | −0.0010 | +0.0014 | high-scenario cap: 0.999 → 1 while 0.8125 ≠ 0.8117 |
| CSR NS index bucket, ≥ 2 indices | 20 | +0.0001 | **−0.324** | +0.0013 | 0.80 × 1.25 = 1 across indices at the same tenor |
| CSR non-CTP, ≥ 2 tranches | 20 | +0.0001 | −0.199 | +0.0013 | 0.8 × 1.25 = 1 |
| CSR CTP bucket | 10–30 | +0.002 | −0.010 | +0.014 | |
| Equity bucket (names × spot/repo) | 4–6 | +0.0002 to +0.0009 | −0.0001 to −0.0010 | + | spot/repo 0.999 → 1 |
| Commodity bucket, ≥ 2 commodities | 44 | +0 | −0.004 to −0.020 | + | tenor 0.99 → 1 |
| GIRR γ 50%, FX γ 60%, commodity γ, all curvature γ² and curvature ρ² | — | PSD | PSD | PSD | |
| EU GIRR γ with 80% ERM-II rule (EUR + 2 narrow-band ccys) | 3 | +0.091 | −0.136 | +0.319 | hypothetical today |
| **ISDA SIMM v2.9** IR tenor 12×12; with 2–7 sub-curves + inflation + xccy; CQ / EQ / CM γ; ψ | 12–86 | PSD (+0.0016; +0.00004; +0.49; +0.59; +0.048; +0.33) | n/a | n/a | SIMM has no scenarios. Curvature ρ² is PSD by Schur. The FX 2×2 lookups are not correlation matrices; the full N-currency FX matrix needs > 200 high-vol currencies to fail |
| Solvency II BSCR, market (A = 0 / 0.5 / B = 0.25), life, health, non-life, CorrS 12×12 | ≤ 12 | PSD | | | agrees with Milhaud et al. 2018 |
| **Solvency II windstorm regions** (23) / **flood regions** (14 now, 21 from 2027) | | −0.018 / −0.095 / −0.120 | | | all entries ≥ 0 and inputs ≥ 0, so harmless for the capital amount |
| Solvency II nat-cat zone matrices | up to 124 | 58 / 68 indefinite (worst −13.7, Poland hail 99×99) | | | non-transitive 1.00 entries, e.g. Belgium windstorm minor det −0.0625. Inputs ≥ 0 |
| ICS (Dec 2024): top level, life, equity, market (effective 6×6), non-life | ≤ 6 | PSD | | | the printed 7×7 with both NDSR rows is −0.281, but only one row is ever nonzero |
| Bermuda BSCR LT Table E | 8 | −0.168 | | | has a negative entry; copositive (min +0.5 on x ≥ 0), so harmless |
| NAIC RBC Life / P&C / Health | 7 / 6 / 4 | PSD (0/1 blocks, identity) | | | |
| US CCAR / Fed | — | no prescribed capital-aggregation matrix | | | the GMS copula matrix (estimated) is PSD |

The scripts that reproduce every number are in `src/`: `audit_frtb.py`, `audit_tables.py`, `gamma_analysis.py`, `quantify.py` and `check_table2_and_allscen.py`.

## 3. How much capital can be understated (GIRR delta, single curve)

The reference is the **Higham nearest correlation matrix** of each scenario matrix. Its largest entry change is 0.066 (medium), 0.148 (high) and 0.015 (low). Understatement means 1 − K_reg/K_ref. DV01 weights use the MAR21.42 risk weights divided by √2.

| Book family | Medium | High | Low |
|---|---|---|---|
| DV01-neutral 50/50 butterflies (all 120 tenor triples) | 12/120 get **K_b = 0** (all have a 6m wing, e.g. 6m/3y/15y, 6m/2y/20y); median understatement 9.3% | 62/120 zero; median 100% | 0/120 zero; worst 17% (10y/15y/30y) |
| Butterflies with any wing split (10,920 grid points) | 620 zero | 5,805 zero | 0 |
| Random DV01-neutral books (20,000 Gaussian) | P(K_b = 0) = 8.8%; median 0.3%, 90th pct 62%, 99th pct 100% | P = 27%; 90th pct 100% | P = 0.8%; 99th pct 62% |
| Random unconstrained books | P(K_b = 0) = 1.4% | 5.9% | 0.07% |
| **Random DV01-neutral books, zero in all three scenarios** (so the reported GIRR delta charge is 0) | **0.59%** (100,000 draws); 27.7% are zero in at least one | | |

For the 6m/3y/15y butterfly (DV01 legs −0.35 : +1 : −0.55), K_reg = 0 while K_ref = 0.139 · ‖WS‖₂. A bank whose GIRR book is dominated by such hedged curve trades could report a materially understated GIRR delta charge. An optimiser that minimises capital would find these directions immediately. Outright and directional books are barely affected (median understatement ≈ 0%).

## 4. Lean

All files are in `lean/Formal/PSDAudit/`. Each checks with `lake env lean <file>`; no `lake build` was run and nothing was added to `Formal.lean`. There is no `sorry` and no `native_decide`.

### `GIRR.lean` (991 lines, generated by `src/gen_lean_girr.py`, ~1.5 min on one core)

- **Definitions:** the regulatory formula over ℝ (`tenor`, `girrRho θ k l = max(exp(−θ|T_k−T_l|/min), 2/5)`, `highS`, `lowS`, `girrMatrix`, `capitalKb`).
- **Entry bounds:**
  - Each exp is enclosed to 10⁻⁶ by `Real.exp_bound` (degree-7 Taylor polynomial plus remainder).
  - Floored entries are shown to equal 2/5 exactly via `exp_neg_one_lt_d9`.
  - Scenario maps are handled by monotonicity lemmas.
- **Final step:** an inequality that is linear in the entries, closed by `linarith`.
- **Main theorems:**
  - `girr_{medium,high,low}_not_psd_w10` (`¬ (girrMatrix s).PosSemidef`, Mathlib's `Matrix.PosSemidef`)
  - `girr_{medium,high}_not_psd_bfly`
  - `girr_{medium,high,low}_not_psd_w4`
  - `girr_*_capital_zero_*` (K_b = 0)
  - `vega_{medium,low}_not_psd`, `vega_*_capital_zero` (5×5 option-maturity kernel, α = 1/100)
  - `table2_*` (the printed Table 2 over ℚ, `decide +kernel`)

### `Mechanism.lean` (153 lines)

- `floor_breaks_psd`: for every c ∈ [0,1) there is a PSD 4×4 correlation matrix A_c = cJ + (1−c)·Gram(e₁, e₂, (4/5,−3/5), (3/5,4/5)) whose entrywise floor max(A_c, c) is not PSD (witness (1,1,−1,−1), value −(2/5)(1−c)).
- `ratio_kernel_not_psd`: for **every** θ ∈ (0, 1/29], the unfloored MAR21.46 kernel on tenors (0.5, 3, 15) is not PSD (butterfly witness; degree-4 Taylor bounds plus `nlinarith` on a cubic). The special case θ = 3/100 is `ratio_kernel_not_psd_three_percent`.

## 5. Caveats

1. **Economic relevance.**
   - Within-bucket K_b = 0 requires a hedged book whose weighted sensitivities lie in the negative cone.
   - Large real books hold many curves and currencies, but the capital *is* computed bucket by bucket (currency by currency). For a single currency, the GIRR delta contribution is exactly K_b.
   - The total SBM charge also includes vega, curvature, other risk classes, the DRC and the RRAO, so a firm-wide charge of zero is not claimed.
2. **Benchmark.** "Understatement" is relative to the nearest PSD matrix, which is our choice of benchmark. The regulators' intended values are the prescribed ones.
3. **Across-bucket results.** The CSR, equity and cap findings are numerical (float64 eigenvalues plus explicit witnesses), not Lean-checked. The CSR and equity radicand examples use one risk factor per bucket.
4. **Transcriptions.**
   - The SIMM and insurance matrices were transcribed by agents. Two extractors were used for SIMM and for the Solvency II zone matrices. Only spot checks were done by eye.
   - The ISDA licence restricts redistribution of the SIMM tables.
5. **Unread sources.** Zhan (2021) was read in full on 2026-12-12 (see STATUS_CHECK.md). EU DR 2026/1221 was read from the Council text. Later PRA changes were not checked.

## Files

- `RESULT.md`, `STATUS_CHECK.md`, `NOTIFY.md` (draft only, **not sent**)
- `paper/main.tex`, `paper/refs.bib`, `paper/main.pdf` (8 pp.; reframed 2026-12-12 to credit Zhan; title now "…: mechanism, scenarios and a machine-checked certificate"), copied to `~/Downloads/New results (drafts)/Jain - Indefinite correlation matrices in the FRTB standardised approach (draft).pdf` (refreshed with the reframed PDF on 2026-12-12). The first version is on Zenodo as 10.5281/zenodo.25140148 (old framing); the reframed version is to be uploaded by the author as a new Zenodo version.
- `data/`:
  - `frtb_params.md` (verbatim rule text, all jurisdictions)
  - `simm_params.md`
  - `insurance_params.md`
  - `insurance_s2_natcat_zone_matrices.json`
  - `frtb_mineig.json`, `insurance_mineig.json`, `quantify.json`
- `src/`:
  - `frtb_matrices.py` (builders)
  - `audit_frtb.py`, `audit_tables.py`, `gamma_analysis.py`, `quantify.py`
  - `girr.py`, `girr_subsets.py`, `check_table2_and_allscen.py`
  - `gen_lean_girr.py` (generates GIRR.lean and re-checks each interval argument in exact ℚ)
- `sources/` (~190 MB): local copies of the BIS / EU / US / UK texts, SIMM PDFs, insurance excerpts and novelty sources
- Lean: `formal/Formal/PSDAudit/GIRR.lean`, `formal/Formal/PSDAudit/Mechanism.lean`
- To reproduce: `cd formal && lake env lean Formal/PSDAudit/GIRR.lean && lake env lean Formal/PSDAudit/Mechanism.lean`, then `/opt/anaconda3/bin/python3 src/audit_frtb.py` (and the other scripts)
