# RESULT: Does ERG2024 agree with 49 CFR 172.101 and with itself?

Date: 2026-12-12. Everything below was computed mechanically from the published files. The
arithmetic is exact (Python `fractions`, or integers). Coverage is computed as set
differences. The key statements are re-checked in Lean 4 (`formal/Formal/ERG/*.lean`).
Novelty and prior work are covered in STATUS_CHECK.md.

## Short answer

ERG2024 is **internally very consistent**:

- the yellow, blue and green sections and Tables 1 and 2 agree entry for entry;
- the English, French and Spanish indexes agree on every ID, guide and highlight;
- Table 1 is numerically identical in all three languages.

The CFR comparison finds **no TIH material that is missing by accident in a way that matters
much**. Five CFR poison-inhalation-hazard (PIH) entries are not highlighted, all of them
low-volume or obsolete gases. Every non-explosive CFR and TDG ID number is present in the
guide.

The substantive problems are in **Table 3** (large spills of six common TIH gases):

1. **The Spanish edition (GRE2024) prints the ERG2020 Table 3.** All 308 values are the 2020
   values. They differ from the English and French ERG2024 in 60 of 154 metric cells, by up
   to 0.5 km.
2. **Four UN1079 (sulfur dioxide) cells of the English Table 3 print km and miles that cannot
   describe the same distance** under any rounding. In three of them the miles are stale 2020
   values. In the fourth (multiple ton cylinders, night, low wind: 7.4 km / 4.3 mi), the
   miles are 0.48 km *shorter* than the km. The same four cells appear in Argonne's
   methodology report.

The other items are minor editorial points or heuristic flags.

## Sources (SHA-256)

| File | Source | SHA-256 |
|---|---|---|
| ERG2024 English, 392 pp. | Transport Canada; byte-identical to DOT NTL ROSAP dot:74109 DS1 | 180eb92e649d1ada7d2f39855da70d5742ff211d6863a8804ed2abb835c96e30 |
| GRE2024 Spanish, 392 pp. | Transport Canada | 2e42b207ab972432aa36fc09b349d6d3daf71a66232cc0cd52182ec555238aa7 |
| GMU2024 French, 380 pp. | Transport Canada | 8fb42e2c01ab73b78ce61b5ee4837c925cf36c57c5ecf9963ba82cd7b80aa2ec |
| ERG2024 Summary of Changes | DOT NTL ROSAP dot:74109 DS2 | 4c8dd782… |
| ERG2020 English, 396 pp. | NIFC mirror (gacc.nifc.gov) | 397e8626… |
| 49 CFR 172.101 (2026-12-10; also 2024-03-01), 172.102 | eCFR versioner API | 3207ca99…, 9ec16a30…, 5a190814… |
| TDG Regulations SOR/2001-286 (current to 2026-07-21) | Justice Canada XML (GitHub mirror) | a47bcb58… |
| Argonne ANL/SSS-25/11 (ERG2024 methodology) | OSTI 2569588 | f282db0c… |

PHMSA's own `ERG2024-Eng-Web-a.pdf` could not be fetched (HTTP 403), so it was **not** checked.
Mexican NOM lists were not checked, because no easily accessible machine-readable list was
found.

## Extraction and its verification

- **Yellow and blue pages** (`src/extract_yb.py`, PyMuPDF). Words are grouped by column and
  line. The green highlight is read from the **vector fill colour** of the drawing commands
  (RGB ≈ 0.55, 0.78, 0.25), not from text.
  - EN: 2771 yellow and 2771 blue entries, 522 highlighted.
  - FR: 2431 entries, 381 highlighted.
  - ES: 2665 entries, 415 highlighted.

  The counts differ by language because English lists both "poisonous/toxic" and
  "sulfur/sulphur" variants. Spot-checked against page renders
  (`work/render/y-031.png`, `b-091.png`, `fr-089.png`).
- **Table 1** (`src/extract_t1.py`). The pages are typeset rotated. Row and column boundaries
  are taken from the ruling segments drawn in the PDF. This gives 537 entries (272 distinct IDs). Every value
  parsed as one of the expected formats (`N m`, `(N ft)`, `N km`, `(N mi)`, `N+`,
  "Refer to Table 3"). The same code reads FR (metric only) and ES.
- **Table 2** (108 entries) and **Table 3** (22 container rows × 14 values). Table 3 was
  checked against renders (`work/render/t3-345.png`, `es_t3-341.png`).
- **CFR HMT** (`src/parse_cfr.py`): 3,004 rows with an ID number, 2,370 distinct IDs, 377 of
  them explosives (0xxx).
- **TDG Schedule 1** (`src/check_tdg.py`): 2335 IDs.

## A. Internal consistency (all exact)

| Check | Result |
|---|---|
| Yellow = blue, as multisets of (ID, guide, highlight, name) | EN, FR, ES: identical. The only differences are typographic: one U+2010 hyphen in UN2913, and a line-break space in "1, 3-diol" (UN3241) |
| Green entries = Table 1 entries (ID, guide, name; "(when spilled in water/on land)" stripped) | 522 = 522, identical |
| Table 2 = Table 1 "(when spilled in water)" entries | 108 = 108, identical |
| Every guide reference points to a guide that exists | yes. Guides 121 and 167 are "intentionally left blank" and are never referenced |
| EN vs FR vs ES yellow pages, per ID: guide set and highlight | identical (0 differences) |
| EN vs FR vs ES Table 1, all metric values; EN vs ES imperial values | identical (0 differences) |
| EN vs FR Table 3 (metric) | identical |
| **EN vs ES Table 3** | **60 of 154 metric cells and 46 imperial cells differ. ES = ERG2020 in all 308 values** (Finding 1) |

## B. ERG vs 49 CFR 172.101 (eCFR 2026-12-10; same results with the 2024-03-01 table)

- **Coverage.** Every CFR ID ≥ 1000 appears in the yellow pages. The 377 explosives
  (UN0004–0513) are covered by the generic "Explosives" entries (guides 112/114), by design.
  33 ERG IDs have no row in the CFR table (listed in `work/cfr_check_2026.json`): mostly
  entries used only in Canada, Mexico or the UN Model Regulations, and UN3551–3560.
- **PIH highlighting.** "PIH" here means CFR Division 2.3, or special provision 1, 2, 3, 4 or
  6: 183 IDs. All but five are highlighted and have Table 1 rows. The exceptions are
  **Finding 3**.
- **The reverse direction.** 94 green IDs carry no CFR PIH marker. 78 of them are
  water-reactive materials (Table 2), and that is the purpose of the highlight. The other 16
  are conservative inclusions:
  - n.o.s. entries with CFR SP 5 ("if PIH, use an inhalation-hazard name"), and UN1614;
  - UN1061 methylamine, UN1093 acrylonitrile;
  - UN3492/3493 (not in the CFR);
  - UN3494 sour crude (SP 343).

  Over-inclusion is protective, so these are not discrepancies.
- **Class vs guide.** A cross-tabulation of CFR primary class against ERG guide finds no
  toxic-gas entry sent to a non-toxic-gas guide, and no gas sent to a non-gas guide. Every
  apparent mismatch I traced is explained by one of:
  - an ID that covers several commodities (UN1057, UN3166, UN3171);
  - the U.S. domestic classification of anhydrous ammonia (Div. 2.2 with SP 13; the ERG
    treats it as TIH, as TDG and UN do);
  - a deliberate ERG grouping, such as desensitized explosives → 113, or dry ice → 120.
- **Water reactivity (heuristic).** Of the CFR Div. 4.3 entries with a 6.1 subsidiary, only
  zinc phosphide (UN1714, p.41) and stannic phosphides (UN1433, p.37) are not in Table 2. The
  other metal phosphides are (Ca, Al, Mg, K, Na, Sr, Mg-Al). Low confidence. Zinc phosphide
  hydrolyses slowly in water, which may be why.
- **Polymerisation "P" (Finding 4)**, below.

## C. ERG vs the Canadian TDG Schedule 1 (special provision 23 = "toxic by inhalation")

- Every TDG ID ≥ 1000 appears in the ERG.
- 175 IDs carry SP 23. Of these, the IDs not highlighted in the ERG are
  **UN1023, UN1071, UN3168, UN3169**, the same as the CFR exceptions, and **UN3550**:
  - UN3550, cobalt dihydroxide powder (≥ 10 % respirable), is TIH in TDG.
  - In the CFR it carries no PIH marker.
  - In the ERG it is guide 151, not highlighted (yellow p.86, blue p.102).

## D. Findings

Pages are the printed page numbers of the English ERG2024 unless stated otherwise.

### Finding 1: the Spanish GRE2024 Table 3 is the ERG2020 table (moderate)

- **Where:** GRE2024, Tabla 3, pp. 339–341 (PDF pp. 341–343).
- **What:** All 22 rows × 14 values are, cell for cell, the values of the English ERG2020
  Table 3. 60 of the 154 metric cells differ from the English and French ERG2024.
  Isolation distances are the same; all 60 differences are protective-action distances.
  Examples (ES vs EN/FR):

  | Material | Container | Condition | ES (km) | EN/FR (km) |
  |---|---|---|---|---|
  | Chlorine | rail tank car | day, low wind | 10.1 | 9.6 |
  | Chlorine | multiple small cylinders | night, low wind | 2.9 | 2.4 |
  | Ammonia | rail tank car | night, low wind | 4.5 | 4.1 |
  | HCl | rail tank car | night, low wind | 10.1 | 9.7 |
  | SO2 | ton cylinders | night, low wind | 7.8 | 7.4 |

  PHMSA's ERG2024 Summary of Changes lists, under "Table 3", "Revised distances". Table 1
  *was* updated in the Spanish edition.
- **Direction:** all 60 differing metric values are larger in Spanish. Of the 46 differing
  imperial values, 45 are larger and one is smaller: HCl rail tank car, day, moderate wind,
  where ES prints 2.1 km (1.2 mi) and EN prints 2.0 km (1.3 mi).
- **Safety relevance:**
  - Every Spanish metric value is **larger** or equal, so Spanish-edition users are not
    under-protected relative to the 2024 model.
  - But the three countries' guidebooks give different numbers for the same chlorine or
    ammonia rail-car release. Mexican and other Spanish-language responders are not getting
    the 2024 revision.
  - The fix is editorial, but it affects the most commonly used table.
- **Lean:** `ERG.Table3.es_eq_en2020`, `es_differs_count` (= 60), `es_larger_where_different`,
  `fr_eq_en`.
- **Caveat:** checked on Transport Canada's Spanish PDF only. PHMSA's and SICT's copies were
  not reachable.

### Finding 2: four sulfur-dioxide cells of Table 3 cannot be one distance (moderate for one, minor for three)

- **Where:** p.343, UN1079.
- **The test:** for each printed pair (k km, m mi), does any distance d exist that rounds to
  both, under each of these models?
  - nearest 0.1 rounding;
  - the documented round-up convention (Argonne: "rounded up to the nearest 0.1 mi");
  - a lenient model allowing either unit to be off by a whole 0.1 step.
- **Result:** of all **1,555** km/mi pairs in Tables 1 and 3, exactly **four** fail even the
  lenient model, all of them here:

  | Container, condition | Printed | km → mi | mi → km | 2020 printed |
  |---|---|---|---|---|
  | Highway tank, day, high wind | 5.0 km (3.3 mi) | 3.11 mi | 5.31 km | 5.3 (3.3) |
  | Highway tank, night, moderate wind | 7.9 km (5.1 mi) | 4.91 mi | 8.21 km | 8.2 (5.1) |
  | Highway tank, night, high wind | 6.0 km (3.9 mi) | 3.73 mi | 6.28 km | 6.2 (3.9) |
  | Multiple ton cylinders, night, low wind | 7.4 km (4.3 mi) | 4.60 mi | 6.92 km | 7.8 (4.8) |

  - In the first three, the km value was revised in 2024 and the mile value left at its 2020
    value. In those three the miles are the larger, more protective number.
  - In the fourth, **the miles are 0.48 km (6.5 %) shorter than the km.** A U.S. reader of
    the imperial value would set a protective-action distance about 480 m smaller than a
    Canadian or Mexican reader of the metric value.

  The French metric-only edition prints 7.4, so the km value is probably the intended one.
  But this cannot be decided from the documents: Argonne's Table B.6 prints the same four
  pairs.
- **Stale miles beyond these four:** across Table 3, 16 cells changed km between 2020 and
  2024 without changing miles. In Table 1, by contrast, all 1,168 changed cells changed
  both.
- **Under the round-up model only:** one more pair fails (UN1040 rail, night, low wind:
  3.0 km / 1.8 mi = 2.897 km). It is off by 3 m, so it is negligible.
- **Lean:** `ERG.Distances.lenient_failures`, `ceiling_failures`, `so2_*`,
  `so2_ton_night_low_gap`.

### Finding 3: CFR/TDG TIH entries without highlight or Table 1 distance (low to moderate)

| ID | Name | CFR | TDG | ERG |
|---|---|---|---|---|
| UN1023 | Coal gas, compressed | 2.3 (2.1), SP 3 (Zone C) | SP 23 | 119, not highlighted, p.29 |
| UN1071 | Oil gas, compressed | 2.3 (2.1), SP 6 | SP 23 | 119, p.30 |
| UN3168 | Gas sample, non-pressurized, toxic, flammable, n.o.s. | 2.3, SP 6 | SP 23 | 119, p.69 |
| UN3169 | Gas sample, non-pressurized, toxic, n.o.s. | 2.3, SP 6 | SP 23 | 123, p.69 |
| NA9035 | Gas identification set | 2.3, SP 6 | n/a | 123, p.86 |
| UN3550 | Cobalt dihydroxide powder | 6.1 PG I, no PIH SP | SP 23 | 151, p.86 |

- **What responders get:** for these entries the guide sends them to "non-highlighted
  materials". They get the guide's generic isolation and no protective-action distance:
  100 m (330 ft) for guides 119 and 123 (printed pp. 168, 176), and 25 m (75 ft) for solids
  under guide 151 (p.232).
- **Likely reasons:**
  - 1023/1071/3168/3169/9035 are small-quantity or near-obsolete commodities (gas samples
    ≤ 1 L, identification kits, town gas), and are probably excluded on purpose. This was
    already so in ERG2020.
  - UN3550 is a new UN entry, toxic by inhalation of dust.
- **The point:** the exclusion is nowhere documented in the ERG. Its own definition of TIH,
  and the U.S. definition (every Div. 2.3 gas is PIH), would include them.
- **Lean:** `ERG.Coverage.cfr_pih_not_green`, `cfr_pih_no_table1`, `tdg_sp23_not_green`.

### Finding 4: SP 387 entries without the "P" (heuristic; low to moderate)

- **The data:** CFR special provision 387 marks materials stabilised against dangerous
  polymerisation. 56 IDs carry it, and 51 have a P guide. The five without are:
  - UN1545 allyl isothiocyanate, stabilized (131, p.38);
  - UN1589 cyanogen chloride, stabilized (125, p.39);
  - UN1614 hydrogen cyanide, stabilized (absorbed) (152, p.39);
  - UN1724 allyltrichlorosilane, stabilized (155, p.41);
  - UN1829 sulfur trioxide, stabilized (137, p.43).
- **Internal tension:** UN1051 hydrogen cyanide, stabilized, is 117**P**, while UN1614
  (absorbed HCN) is 152 with no P.
- **Why it matters:** the P suffix is the ERG's only flag for "may polymerize violently when
  heated or contaminated".
- **Lean:** `ERG.Coverage.sp387_without_P`.

### Minor items

- **M1.** p.343, UN1052 highway tank: **200 m (700 ft)**. Everywhere else, 200 m is printed
  as 600 ft (29 times). 200 m = 656 ft. The same value was printed in ERG2020.
  (`iso_200_two_values`.)
- **M2.** The cap **"11.0+ km (7.0+ mi)"** is not a conversion: 7.0 mi = 11.27 km. Entries
  like UN2195 tellurium hexafluoride (p.304) print a small-spill night value of
  11.1 km (6.9 mi), above the 11.0 km cap but below the 7.0 mi cap, next to a large-spill
  value of "11.0+". (`cap_not_conversion`.)
- **M3.** Prose conversions:
  - **100 m is "330 feet"** in 30 guides but "300 feet" on p.360 and in Table 1;
  - **50 m is "150 feet"** 34 times but "160 feet" once (Guide 170, p.270, large spill).

  The same appears in the Spanish edition. Cosmetic.
- **M4.** Rounding conventions in Table 1:
  - all 1,430 Table 1 km/mi pairs pass the lenient and round-up models;
  - 16 fail strict nearest rounding (e.g. 0.5 km / 0.4 mi);
  - so the pairs are consistent with the documented "round up" rule.
- **M5.** Table 3, HCl (p.342), night, high wind:
  - multiple **ton** cylinders: 0.1 km;
  - multiple small cylinders or a **single** ton cylinder: 0.2 km.

  The larger container has the smaller distance. In ERG2020 both were 0.2 km; the 2024 km
  value changed and the miles did not. Small.
- **M6.** Organometallic substances:
  - water-reactive UN3395 and UN3398 (Div. 4.3) → guide 135 (spontaneously combustible);
  - self-heating UN3400 (Div. 4.2) → guide 138 (water-reactive).

  This looks swapped, but both guides forbid water. It is heuristic only, and unchanged
  since 2020.
- **M7 (CFR, not ERG).** In the eCFR rendering of 172.101, the label column for UN1052
  hydrogen fluoride, anhydrous, reads "8.6.1" for "8, 6.1". Seen in both the 2024 and 2026
  point-in-time versions. Not checked against the annual print edition.
- **M8.** Table 3 vs Table 1 small spills. Each Table 3 large-spill row is at least the
  Table 1 small-spill value for isolation, and for the worst-wind PAD. Only some high-wind
  night cells are below the wind-averaged small-spill value, which is legitimate.

## E. Lean certificates

Files are in `lean/Formal/ERG/`. Each was checked on 2026-12-12 with
`lake env lean <file>` (Lean v4.36.0 toolchain of the `formal` project, with Mathlib), with no
errors or warnings. All theorems are proved by `decide +kernel` over the extracted
finite tables, or by `norm_num`/`linarith` over ℚ. There is no `sorry`.

- **`Coverage.lean`** (ID sets from ERG, CFR and TDG):
  - `green_eq_table1`, `table2_eq_table1_water`;
  - `cfr_nonexplosive_covered`, `tdg_nonexplosive_covered` (stated as ∀ i ∈ cfrIds,
    1000 ≤ i → i ∈ ergIds; computed by a linear merge `sdiff` whose soundness lemma
    `mem_sdiff` is proved for arbitrary inputs);
  - `cfr_pih_not_green`, `cfr_pih_no_table1`, `tdg_sp23_not_green`;
  - `sp387_without_P`, `counts`.
- **`Indexes.lean`** (coded yellow and blue lists in 3 languages):
  - `yellow_eq_blue_{en,fr,es}`, `sorted_all`, `langs_agree` (same set of 1,994 distinct
    codes in all three languages), `distinct_count`, `counts`.
- **`Table3.lean`**: `fr_eq_en`, `es_eq_en2020`, `es_differs_count`,
  `es_larger_where_different`.
- **`Distances.lean`** (all 1,555 km/mi pairs and the m/ft pairs):
  - `count`, `lenient_failures`, `ceiling_failures`, `nearest_failures`;
  - `so2_hwy_day_high`, `so2_hwy_night_mod`, `so2_hwy_night_high`, `so2_ton_night_low`;
  - `so2_ton_night_low_gap`, `iso_200_two_values`, `cap_not_conversion`.

Lean certifies the logic and arithmetic over the extracted tables. It does not certify the
extraction. The extraction was validated by:

- the exact yellow = blue and green = Table 1 agreement (an extraction error would almost
  surely break these);
- format checks on every Table 1 cell;
- visual checks of page renders for every value quoted above.

## F. Reproduction

```
.venv/bin/python -I src/extract_yb.py  dl/erg/tc_2024-emergency-response-guidebook.pdf work/en en   # also fr, es
.venv/bin/python -I src/extract_t1.py  <pdf> work/<lang> <first> <last> 2
.venv/bin/python -I src/extract_t3.py  work/<lang>/t3_layout.txt work/<lang>
.venv/bin/python -I src/extract_t2.py  work/en/t2_layout.txt work/en
.venv/bin/python -I src/parse_cfr.py   dl/cfr/ecfr_2026-12-10_172.101.xml work/cfr/hmt_2026-12-10.tsv
.venv/bin/python -I src/check_tables.py work/en ; src/check_cfr.py ; src/check_tdg.py ;
.venv/bin/python -I src/compare_editions.py work/en2020 work/en work/compare_2020_2024.json
.venv/bin/python -I src/compare_lang.py work work/compare_lang.json ; src/compare_lang_t1.py ; src/prose_units.py
.venv/bin/python -I src/gen_lean.py . ../../formal/Formal/ERG ; src/gen_lean_dist.py . ../../formal/Formal/ERG
```
