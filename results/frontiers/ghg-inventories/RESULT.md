# Do the world's official national GHG inventories add up?

An exact, reproducible audit of the UNFCCC common reporting tables (CRT) of 120 Parties.
The draft paper is `paper/main.tex` (PDF in `paper/main.pdf` and `~/Downloads/New results (drafts)/`).

All findings below are **reporting inconsistencies** in the published tables. They are not
claims about intent or about the true emissions. Several BTR1 files carry a workflow status
in their file name ("started", "awaiting submission"), and later corrected versions may exist.

## 1. Answer in one paragraph

Mostly yes. 3,224 annual CRT workbooks of 120 Parties (44 Annex I, 76 non-Annex I) were
tested against about 3.95 million identities in exact rational arithmetic.

- **40 of 44 Annex I Parties** and **94 of 120 Parties overall** have no inconsistency in
  the error classes counted.
- **National totals that are not reproduced by their own tables:** 20.36 Mt CO2e in total
  in the latest reported years. That is about 0.04% of global GHG emissions (57.1 Gt CO2e in
  2023, UNEP Emissions Gap Report 2024).
- **Internal arithmetic is not where emissions go missing.** Recalculations between
  consecutive Annex I submissions are 7 times larger (149.6 Mt absolute in 2023), and the
  known inventory-versus-independent gaps are many Gt.
- **A handful of errors are large and certain**, and would mislead anyone who reads or
  machine-converts the tables. They are listed in section 2, strongest first.

## 2. Strongest findings (verified, quantified, real-world relevant)

Every cell in this section was re-read from the original workbook by an independent parser,
with the file's MD5 matched to its annex key (`work/verify_report*.json`). Each entry is also
stated as an exact Lean theorem.

### 2.1 Paraguay: the national total row omits agriculture, in all 32 years (1990-2021)

| | value (kt CO2e) |
|---|---:|
| `Summary2!K10` "Total (net emissions)", 2021 (BTR1) | 17,953.25 |
| Sum of sector cells K11 + K22 + K31 + K42 + K51 | 35,971.86 |
| Footer `K72` "Total CO2 equivalent emissions with LULUCF" | 35,971.82 |
| Gap (K72 - K10) | **18,018.6 (50%)** |
| Agriculture `K31` | 18,090.7 |

- **How the row is built.** K10 is the plain sum of row 10's gas cells. Those cells leave out
  agriculture: `D10` (CH4) = energy + IPPU + waste CH4 exactly, and omits the agriculture CH4
  stored as the text `14.665,06`.
- **Every year is affected.** The gap is 9.6 to 19.3 Mt in each year from 1990 to 2021, and
  equals 92% to 100% of that year's agriculture total. Agriculture is Paraguay's largest
  sector. The same sheet's footer has the complete total.
- **Lean:** `paraguay_2021_*` and `f02_par_*`.
- **Correction to the earlier run.** The earlier run read the text `2.542,25` (dot thousands
  separator) as non-numeric, which put the gap at 15.5 Mt. The parser now handles it. Only
  Paraguay has such cells (304 cells, scanned across the whole cache).

### 2.2 India 2020: masses in the CO2-equivalent summary

`Summary2!D10, E10, I10` (CH4, N2O, SF6) hold the Summary1 **mass** strings: 18,376.85,
464.69 and 0.0878 kt.

- **The total is consistent.** `K10` = 2,411,849.31 is the AR5-weighted sum of those masses
  with the other gases, to within 1e-6 kt.
- **The gas columns are not.** Their plain sum is short by **620,916.6 kt (25.7%)**.
- **Effect on a reader.** Anyone taking India's 2020 CH4 in CO2e from this sheet gets
  18.4 Mt instead of 514.6 Mt.
- **Other years:**
  - 2021 and 2022: K10 differs from the sum of its gas cells by 1,991.6 and 2,270.6 kt
    (0.08%).
  - 2005: the energy CH4 cell of Summary2 holds a mass, which leaves the national CH4 cell
    28,996 kt above the sum of the sector cells.
- **Downstream:** the PRIMAP extraction takes CH4 from the mass table (18,376.8 kt CH4),
  which is correct, so this error does not propagate there.
- **Lean:** `india_2020_*` and `f01_ind_*`.

### 2.3 Israel 2008-2022: CO2e values in the SF6 mass column (15 consecutive years)

`Summary1!I10` (kt SF6) holds the same string as `Summary2!I10` (kt CO2e) in every year from
2008 to 2022, for example 1,088.147 in 2008. The national CO2e totals match the CO2e reading,
so the mass column is the one in error.

- **Physically impossible as masses.** The 15 values range from 79.2 to 1,088.1 kt. That is
  8 to 120 times **global** SF6 emissions, which atmospheric measurements put at 9.04 kt/yr
  in 2018 (Simmonds et al., ACP 20, 7271, 2020).
- **Propagation.** The public PRIMAP machine-readable extraction `ISR_CRT1_V0.0.csv`
  (annex key `MD5E-s303319--2b053890bdbfc9dd2151ef67b2127ab1`) records these values as SF6 in
  kt. Any pipeline that applies the GWP gets 25.6 Gt CO2e for Israel in 2008, about 45% of
  global emissions.
- **Lean:** `israel_2008_*`, `israel_2012_*` and `f07_isr_*`.

### 2.4 Template patterns tied to the 2024 reporting-tool version

The patterns affect category rows of Table 3 only. Totals and the 3.A and 3.D parents are
correct.

**P1.** Row 3.A.1 (cattle, enteric fermentation) total CO2e = 28 x CH4(3.A.1) + 265 x
N2O(3.B.1), i.e. cattle *manure* N2O is added into the enteric row.

- Holds exactly in **661 party-years of 29 Parties**.
- Overstatement in the latest year, total **37.9 Mt**:

  | Party | Mt CO2e |
  |---|---:|
  | China 2021 | 12.62 |
  | USA 2022 | 12.58 |
  | Indonesia | 6.46 |
  | Uzbekistan | 1.59 |
  | South Africa | 1.14 |
  | Brazil | 1.03 |
  | Tajikistan | 0.45 |
  | Ghana | 0.44 |
  | 21 smaller Parties | |

- Examples:
  - Kenya 1990: J12 10,117.712 = 28 x 357.37463 + 265 x 0.41971. Its children sum to
    exactly 28 x D12.
  - USA 2022: J12 198,484.66 = 28 x 6,639.28 + 265 x 47.49.
- The only exception is Thailand (BTR1 2020-2022, tool version 2025), where the row fails
  differently.

**P3 (new in this pass).** Row 3.D.1 (direct N2O, managed soils) total CO2e = 265 x
(N2O(3.D.1.a) + N2O(3.D.1.b)), leaving out 3.D.1.c-g.

- Holds in **125 party-years of 5 Parties**.
- Understatement in the latest year, total **44.5 Mt**: China 2021 34.28 Mt, Argentina
  8.64, Namibia 1.42, Guyana 0.14, Singapore ~0.
- Example, China 2021: J30 = 118,655.64263 = 265 x (340.310205 + 107.446937) exactly. The five
  subcategory totals sum to 265 x 577.127331 = 152,938.74.

**By tool version** (`work/template_by_tool.json`; version taken from the file name):

| tool version | 3.A.1 correct | P1 | key/other | 3.D.1 correct | P3 | key/other |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 533 | 661 | 181 | 1,216 | 125 | 67 |
| 2025 | 111 | 0 | 46 | 150 | 0 | 7 |
| 2026 | 1,518 | 0 | 76 | 1,524 | 0 | 70 |

Neither pattern occurs in any of the 1,751 workbooks from tool versions 2025 and 2026. This
is consistent with a 2024 template formula that was later fixed. The files hold values only,
so the formulas themselves cannot be checked.

**P2 (minor).** The 3.B.5 indirect N2O row has no CO2e total, in 753 files of 36 Parties.

### 2.5 Other certain errors

- **Algeria, all 33 years.** The sector 3 total in Summary2 = CH4 + N2O only. The urea CO2
  (3.H, 44.5-67.5 kt) is omitted, so the national total is low by that amount. 2022:
  `K31` 9,539.643 = D31 + E31, and `C31` = 67.467.
- **Ecuador 2012.** The Table 4 total-CO2e column is 10^10 x its gas cells, e.g. `I14` =
  387,812,524,618,043 against 38,781.25. The summaries are correct.
- **Tunisia, 1,049 cells.** The CH4 and N2O IEFs are 1,000 times smaller than E/AD
  (0.025 instead of 25.0 kg/TJ), i.e. t/TJ entered in a kg/TJ column.
- **Sweden (CRT2026, Annex I).**
  - In Table 1, row 1.A.2 exceeds the sum of 1.A.2.a-g by 0.6-2.3 Mt CO2 in every year from
    2015 to 2024.
  - In 2022, 1.A exceeds the sum of 1.A.1-1.A.5 by **6.06 Mt (20%)**.
  - The energy and national totals are consistent, so this is an allocation problem
    (possibly unallocated confidential data, which cannot be checked from the tables).
  - The **EU** inventory carries the identical values.
- **USA (BTR1).** 2.F.2 (foam blowing) HFC up to 6.8 Mt while its children are notation keys
  only.
- **EU and Poland.** The sector 4 total includes N2O that does not appear in rows 4.A-4.H
  (structural; about 0.5 Mt EU, up to 0.59 Mt Poland).

## 3. Aggregate "unaccounted" CO2e

The "national-level defect" of a party-year is the largest defect among the identities that
involve the Summary2 national total: the sum of sectors, the GWP-weighted sum of gases, and
the totals with and without LULUCF.

| Party | latest year | defect (kt CO2e) |
|---|---|---:|
| Paraguay | 2021 | 18,018.6 |
| India | 2022 | 2,270.6 |
| Algeria | 2022 | 67.5 |
| Ghana | 2022 | 0.6 |
| Ecuador | 2022 | 0.5 |
| **Total, latest years** | | **20,357.8** |

- **All party-years:** 1,093 Mt CO2e (80 party-years, 7 Parties), dominated by India 2020
  (620.9 Mt) and Paraguay. In India 2020 the total is correct and the gas columns are wrong,
  so "unaccounted" overstates the effect there.
- **Unit and decimal errors are not counted** as unaccounted emissions: Israel SF6
  (25.6 Gt if read as mass) and Ecuador (3.9e14 kt). They are mislabelled cells, not missing
  emissions.

## 4. Coverage, method, tolerance

**Data.** UNFCCC CRT workbooks via the public PRIMAP mirror (GitHub
JGuetschow/UNFCCC_non-AnnexI_data, git-annex keys `MD5E-s<size>--<md5>`, public R2 store).
unfccc.int itself blocks automated access.

- **Annex I:** latest CRT2026 for 41 Parties, plus CRT2025 for recalculations.
- **Other Parties:** BTR1 or BTR2.
- **Totals:** 120 Parties; 4,664 files indexed (14.85 GB); only the needed sheets fetched
  by HTTP range (4.2 GB transferred, 171 MB cache).
- **Not covered:** Pakistan (file not annexed), Sri Lanka and a few others (non-CRT files).
  The USA is covered by BTR1 only (to 2022).

**Checks** (`src/check.py`, `src/check_cross.py`):

- sums by category code (Summary1/2, Tables 1, 2(I), 3, 4, 5)
- GWP rows (AR5: CH4 28, N2O 265, SF6 23,500, NF3 16,100)
- Summary2 = GWP x Summary1
- Summary1 = sectoral tables
- totals with and without LULUCF
- fuel sums in Table 1.A(a)
- IEF x AD = E + |captured CO2|
- Table 10 trends = annual summaries
- Table 8 "previous" = the CRT2025 file
- recalculations CRT2025 -> CRT2026
- RA versus SA
- physical IEF bounds
- impossible negatives

Totals: 3,177,772 internal checks and 775,824 cross checks.

**Exact arithmetic.** Every cell is read as its stored decimal string and converted to a
Python `Fraction`.

**Tolerance.**

- Radius of a stored string s:
  - 0.5 x 10^(e-14) if s has 15 or more significant digits (the value is known to 15 digits);
  - |s| x 2^-52 otherwise.
- Flag if |T - sum c_i x_i| > r(T) + sum |c_i| r(x_i) + (n+1) 2^-52 (|T| + sum |c_i x_i|).
- The last term bounds floating-point summation error (Higham).
- A flagged identity is then retested with half a unit of the *printed* decimals. Passing
  that test makes it "rounding" (for Parties that typed rounded numbers).

**Classes** (`src/classify.py`), in this order:

- numerical
- confidential (C key)
- notation-key
- unit-factor / decimal-shift (a single-cell factor of 10^k or a GWP makes the identity hold
  exactly)
- gwp-set
- rounding
- template (P1/P2/P3)
- structural
- resubmission
- physical
- format
- substantive

"Inconsistency" = substantive + unit-factor + decimal-shift + gwp-set + notation-key.

| class | Annex I | non-Annex I |
|---|---:|---:|
| confidential | 155 | 1,327 |
| decimal-shift | 0 | 569 |
| format | 0 | 1 |
| gwp-set | 0 | 1 |
| notation-key | 33 | 703 |
| numerical | 144 | 322 |
| physical | 965 | 1,401 |
| resubmission | 2,386 | 0 |
| rounding | 0 | 3,225 |
| structural | 355 | 6,081 |
| substantive | 256 | 3,754 |
| template | 134 | 2,925 |
| unit-factor | 0 | 1,290 |
| **total** | **4,428** | **21,599** |

## 5. Physical plausibility

**RA versus SA.** The IPCC says the gap is "typically" 5% or less. The UNFCCC review flags
anything above 2%.

- All party-years: >2% in 1,563 party-years (93 Parties); >5% in 994 (77 Parties).
- Latest year: >2% for 56 Parties, >5% for 29.
- Extremes:

  | Party | year | RA-SA |
  |---|---|---:|
  | Tunisia | 2022 | -100% (RA = 0) |
  | Macao | 2021 | -68.4% |
  | USA (BTR1) | 2022 | -51.2% (RA 2,351,461 vs SA 4,814,568 kt) |
  | Estonia | 2024 | +46.6% (RA 11,729.9 vs SA 8,000.6 kt) |
  | Panama | 2021 | -44.1% |
  | Malta | 2024 | +28.2% |
  | Zimbabwe | 2022 | -26.2% |
  | Algeria | 2022 | -23.6% |

- Gaps this large usually mean the RA table is incomplete or covers different fuels. They are
  listed, not judged.

**CO2 IEF above 1,000 t/TJ** (impossible: pure carbon gives about 112 t/TJ). 116 cells in 9 Parties (Mexico 67, Georgia 13, South Africa 13, Algeria 6, Qatar 5, Cyprus 4, Romania 4, EU 3, Iceland 1). Most come from tiny or mis-scaled activity data, e.g. Mexico 1990 1.A.1.a gas with AD 0.0144 TJ. Qatar 2019 1.A gaseous fuels gives 2,724 t/TJ on 31,056 TJ.

**Gaseous-fuel CO2 IEF below the floor.** The floor is the smaller of the pure-methane value
(54.86 t/TJ NCV) and the IPCC natural-gas lower limit (54.3), or the GCV methane value (49.42)
whenever GCV is declared. 47 cells in 9 Parties: Honduras 33 years at 21.0 t/TJ; Hong Kong 2005 0.08 t/TJ; China 2005 45.1; UAE 2019 46.9; India 2005 49.2; Israel (6 years, min 51.2); Estonia 2023-24 (53.5-54.0); South Africa 2019 53.8; Turkiye 2019 54.27.

- The basis handling was corrected in this pass. Korea's mixed basis label "GCV,NO" had been
  tested against the NCV bound, and values between 54.3 and 54.86 are inside the IPCC range.

**IEF outside the IPCC default ranges** (NCV only, informative). 625 cells in 38 Parties.

**Negatives outside LULUCF and memo items:** 15 cells, all Chile.

## 6. Recalculations and Table 8 (41 Annex I Parties, CRT2025 -> CRT2026)

- **Coverage of the revisions.** Every Party's national totals changed in every year
  (1990-2023).
- **Size in 2023.** The sum of |change| is **149.6 Mt CO2e**, of which 121.3 Mt is LULUCF.
  The net change is -1.7 Mt.
- **Largest changes:**
  - Sweden 2023: +13.2 to -1.8 Mt (net sink after the LULUCF revision).
  - Australia 2023: +31.2 Mt.
  - Russia 2002: +64.2 Mt.
  - Poland 1995: -39.2 Mt.
- **Table 8 "previous submission" values** equal the CRT2025 file exactly for 38 of 41
  Parties. The exceptions are the UK (2,214 cells), Australia (121) and Norway (51), most
  likely resubmissions after the mirrored CRT2025 version. These are classed "resubmission",
  not errors.
- **Why it matters.** Revisions are about 7 times larger than all internal inconsistencies in
  the latest year.

## 7. Cross-dataset comparison (CTF NDC tracking, Table 4): little signal

- **Scope:** 214 indicator values from 57 Parties.
- **Agreement:** 17 exact (to 0.005 kt), 23 within 0.1%, 26 within 1%, 6 within 10%, 142
  above 10%.
- **Why the large differences mean little.** Most of them are EU member states, whose
  indicators use effort-sharing scope, other sectors or other units. Without each Party's
  indicator definitions this supports **no** inconsistency claim, and none is made.
- **Nepal:** the CTF file is not a valid zip.

## 8. What turned out to be trivia

- **Rounding:** 3,225 non-Annex I findings, all within the printed decimals.
- **Numerical noise:** 466.
- **Confidential-key effects:** 1,482.
- **Notation-key mismatches:** 736.
- **Structural features:** first-submission Table 8 left NA; LULUCF N2O shown only in totals.
- **Trend-table vs annual-table differences of under 2 kt** (e.g. Chile).

None of these affect the substance of any inventory.

## 9. Formal verification (Lean 4 + Mathlib)

Files are in `lean/Formal/GHGInventories/`. Each was checked singly
with `lake env lean`; there is no `sorry` and there are no warnings.

- **`Basic.lean`** (9 theorems):
  - `gwp_total_comm` (the general GWP-aggregation lemma: Sum_c Sum_g w_g m_cg =
    Sum_g w_g Sum_c m_cg)
  - `grand_total_consistent`
  - `co2e_add`, `co2e_single`
  - `defect_bound`, `certified_discrepancy`
  - `gwp_set_determined`, `ar4_ar5_ch4_distinct`
  - `defect_additive`
- **`Findings.lean`** (24 theorems): for 12 findings, the exact rational defect plus a
  certificate that no values within the rounding radii satisfy the identity. The radius is
  max(half a unit in the last printed digit, half a unit in the 15th significant digit). The
  file is generated by `src/gen_lean.py` from `work/lean_selected.json`.
- **`Diagnostics.lean`** (22 theorems): exact statements of what the cells do satisfy, for:
  - India's GWP-weighted total
  - Paraguay's omitted agriculture
  - Kenya, USA (P1) and China (P3)
  - Algeria's urea omission
  - Ecuador's 10^10 shift
  - Israel's SF6 against the global rate
  - the RA-SA gaps of Estonia and the USA

The link between a Lean numeral and a spreadsheet cell is not formal. It rests on the
extraction, which was cross-checked by `src/verify.py`: an independent regex parser on the
full original files, with MD5 matched to the annex key, 15/15 findings matching.

## 10. Reproduction

Run the scripts from `/tmp` with `python3 -I`:

1. `src/manifest.py`
2. `src/fetch.py`
3. `src/check.py`
4. `src/check_cross.py`
5. `src/patterns.py`
6. `src/classify.py`
7. `src/summary.py`
8. `src/toolversion.py`
9. `src/ctf.py`
10. `src/gen_lean.py`
11. `src/verify.py`

Outputs are written to `work/`. The full per-Party table is in `work/summary.md`, and every
classified finding, with file, annex key, cell, values, defect and class, is in
`work/findings_classified.jsonl`.

## 11. Limitations

- Files are taken as mirrored; drafts may have been superseded.
- Classification is heuristic beyond the verified patterns.
- Values only: the workbook formulas are not visible.
- Some Parties are not covered (section 4).
- Consistency is tested, not accuracy.
- Prior work (see `STATUS_CHECK.md`):
  - The UNFCCC secretariat runs automated CRT checks, and review teams examine inventories,
    but no public exact audit of this kind was found.
  - No proof-assistant work on inventories was found.
