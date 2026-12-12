# RESULT: numeric consistency audit of the EU dual-use list across its 24 language versions

Run 2026-12-11/12. Pipeline: `src/` (Python standard library only). Prior art: `STATUS_CHECK.md`.
Readings log: `work/readings.md`. Machine-readable findings: `work/findings.json`.
Lean: `lean/Formal/ExportControl/AnnexI.lean`.

## Bottom line

- **Baseline.** The text audited is the one in force: Annex I as replaced by **Commission
  Delegated Regulation (EU) 2026/2288** (OJ L, 19.11.2026; in force 20.11.2026). It replaced the
  2025/2003 text that the task named. EUR-Lex has no consolidation that includes 2026/2288 yet.
  The 2026-09-21 consolidation (2025/2003 as corrected by 2026/1405) was used as the historical
  layer.
- **Hand-confirmed: 48 substantive divergences** in which one language version states a different
  control parameter from EN and the large majority of the other versions. Every one was read in
  both versions (log in `work/readings.md`):
  - 8 number or omitted-item errors;
  - 23 comparator-direction or range errors;
  - 17 cross-reference errors that move an exclusion note or a scope reference to another entry.
  - A further **7 confirmed boundary (strictness) divergences** ("exceeding" vs "equal to or
    exceeding") are listed separately. About 230 further strictness candidates are unreviewed.
- **10 of the 48 were introduced by the 2026/2288 replacement itself.** In each case the
  2025/2003 text, as corrected, was right. These are:
  - the **2B510.b.2 vacuum comparator in NL/EL/SL**, an error the Commission had corrected by
    Delegated Regulation 2026/1405 only two months earlier;
  - four **Bulgarian** numeric errors (1 000 → 1, 2 000 → 2, 1 500 → 500, a dropped item);
  - **CS 2B201.b.1** (4 μm → 6 μm);
  - **LV 1C350 Note 3** (two chemicals dropped from the mixture exclusion);
  - **PT 3B001.g/.j** (reference to a nonexistent 3A001.a.16).
- **Wassenaar / CCL cross-check.** For every finding in a Wassenaar-derived entry, the EN text
  equals the Wassenaar 2025 list (string-checked), so the divergent version is the outlier.
  One finding, CS 5A002 Note 2.g ("16 or fewer concurrent users"), matches the **US CCL** (also
  16) but not Wassenaar 2025 or EU-EN (32). So the CS text is a stale translation of an older
  Wassenaar text.
- **The scout's CAS lead (151 to 164 CAS numbers by language) is a formatting artefact.**
  - Every language version of 2026/2288 contains the same 178 distinct CAS numbers in the same
    entries.
  - All CAS check digits are valid.
  - The count differences come from en dashes and malformed separators. These are 12 malformed
    CAS strings in GA, HU and SK in 2026/2288, and 6 in PT and 1 in FR in the 2025 text.
- **Novelty.**
  - No published corrigendum, Commission statement, NGO or academic source covers any of the 48
    items (`STATUS_CHECK.md`; the negatives for paywalled journals are weak).
  - The 2B510.b.2 regression was first noticed in this project's own prior-art step on
    2026-12-11 and confirmed here. The original 2025 error is public (2026/1405 corrected it),
    but its re-introduction is not.
- **Lean.** `AnnexI.lean` compiles with `lake env lean` (no errors, no `sorry`). For every
  confirmed comparator, number and cross-reference divergence it gives a concrete item
  specification controlled (or excluded) under one version and not under the other, over ℚ.
  For the BG 1C107.a.1 omission it proves the opposite: the omission is legally inert.

## 1. Data

| Text | Source | Use |
|---|---|---|
| Delegated Reg. (EU) 2026/2288, OJ XHTML, 24 languages (6.6–7.3 MB each) | EUR-Lex TXT/HTML (BG, ES, CS, DA, EN); Publications Office cellar `publications.europa.eu/resource/celex/32026R2288` with `Accept-Language` (other 19; EUR-Lex throttled with HTTP 202) | primary |
| Reg. 2021/821 consolidated 02021R0821-20260921, 24 languages | EUR-Lex | historical layer (2025/2003 + 2026/1405) |
| Delegated Reg. 2026/1405 (EN) | EUR-Lex | positive control |
| Wassenaar List of Dual-Use Goods and Technologies 2025 Corr. (WA-DOC-25-PUB-002) | wassenaar.org | cross-check |
| 15 CFR Part 774 incl. Supp. 1 (CCL), eCFR 2026-12-01 | ecfr.gov API | cross-check |

Disk use: 344 MB in total, under the 2 GB limit. All runs were sequential and niced, with at most
2 processes. Nothing was sent, uploaded or committed.

## 2. Method

1. **Parsing.** `src/parse_oj.py` handles the OJ format (each list item and Note is a borderless
   table with a label cell); `src/parse_eurlex.py` handles the consolidated format. Each entry
   ("3A001") is split into **units**, one per list item or Note, identified by a *positional*
   path ("3A001/1/10" is the 10th item under the 1st item). This path is language independent,
   which matters because EL uses α, β, γ, BG mixes Cyrillic, SK uses "a)" and DE writes
   "3A001a7".
   - 2026/2288 gives 5,145 units per language and 400 entry keys.
   - **All 24 versions have identical structure**, except the alphabetically sorted Part I
     definitions in DE, IT and PT, which are compared pooled.
2. **Facts** (`src/facts.py`):
   - numbers as exact rationals (EU style "1 000,5", "×10^n" with sign variants, superscripts
     and subscripts separated, units);
   - CAS numbers, with checksum validation;
   - control-code references, normalised for Greek and Cyrillic homoglyphs and labels.

   In total: 94,179 numeric facts, 56,201 references and 4,499 CAS occurrences over the 24
   versions.
3. **Cross-language consensus** (`src/compare.py`, `src/triage.py`). Each unit's multiset of
   facts in each language is compared with the 24-language majority. Candidates are then put in
   tiers: A (two-sided numeric substitution), B (one-sided, value > 12), C (one-sided small
   integer, usually a spelled-out numeral), R (reference target differs), X (CAS) and S (sign).
4. **Comparators without 23 hand-written lexicons** (`src/comparators.py`).
   - EN comparators are classified by rules into gt, ge, lt and le.
   - For each other language, the classifier learns which *immediate-context* word n-grams
     predict each class over the aligned (unit, value) occurrences (≥ 6 occurrences, ≥ 90 %
     purity).
   - An occurrence is flagged if its own features vote unanimously for a class whose
     *direction* (up/down) differs from the ≥ 75 % cross-language consensus (DIRECTION), or
     whose strictness differs (STRICTNESS).
   - Positive control: NL and SL 2B510.b.2 are flagged. EL is missed, so recall is below
     100 % and unmeasured.
5. **Arithmetic check** (`src/check_temps.py`). Every "T K (t °C)" pair in every language is
   tested for t = T − 273,15, allowing for rounding.
6. **Version diff** (`src/verdiff.py`, `src/findings.py`, `src/hist.py`). Each confirmed item is
   compared with the same unit in the 2026-09-21 consolidation, to decide whether it is new in
   2026/2288.
7. **Hand confirmation.** Every item below was read in the divergent version, in EN and in at
   least one more version (usually DE, plus FR or CS). The reading is in `work/readings.md`.

Review coverage:

| list | candidates | reviewed |
|---|---|---|
| A (two-sided numeric) | 76 unit×language | all |
| B (one-sided numeric > 12) | 147 | all scanned, about 45 read in full |
| C (one-sided ≤ 12) | 604 | **not reviewed** (dominated by spelled-out numerals) |
| R (two-sided references) | 159 | the 48 non-prefix ones read; prefix-type parser artefacts sampled |
| R1 (one-sided references) | 147 | **not reviewed** |
| X (CAS) | 13 | all |
| S (sign) | 150 | replaced by the K/°C arithmetic check over all pairs |
| comparator DIRECTION | 129 | all scanned, about 45 read in full |
| comparator STRICTNESS | 235 | scanned; 7 confirmed examples, the rest **not reviewed** |

## 3. Confirmed substantive divergences (text in force, 2026/2288)

"EN" is the reading shared by EN and the large majority of the other versions. **NEW** means
introduced by 2026/2288 (the 2025/2003 text as corrected was right). For Wassenaar-derived
entries, EN = Wassenaar 2025.

### 3.1 Numbers and omitted items

| # | Entry | Lang | EN | Divergent text | Effect | New? |
|---|---|---|---|---|---|---|
| N1 | 0B001.c.4 (rotary shaft seals) | BG | buffer-gas in-leakage "less than 1 000 cm³/min" | "по-малък от 1 сm³/min" | BG controls only seals leaking < 1 cm³/min; seals at 1–999 cm³/min are controlled in EN and not in BG | **NEW** |
| N2 | 1C001.b (NIR absorbers) | BG | wavelength "exceeding 810 nm but less than 2 000 nm" | "... по-малка от 2 nm" | The BG wavelength interval is empty (the parenthetical frequency range is unchanged) | **NEW** |
| N3 | 8E002.c.4.b (hull technology) | BG | displacement "exceeding 1 500 tonnes" | "над 500 t" | BG controls technology for 500–1 500 t fast vessels | **NEW** |
| N4 | 2B201.b.1 (grinding machines, NSG) | CS | accuracy "≤ 4 μm" | "≤ 6 μm" | CS controls 4–6 μm grinders | **NEW** |
| N5 | 5A002 Note 2.g (RAN exclusion) | CS | "32 or fewer concurrent users" | "16 nebo méně" | 17–32-user RAN equipment is excluded in EN and controlled in CS. **The US CCL also says 16**; Wassenaar 2025 says 32 | pre-existing |
| N6 | 3C507.b, 3C508.b, 3C509.b (isotopic Ge) | ES | impurity counts isotopes "other than Ge-70, -72, -74, -76" | "germanio-70, germanio-72, germanio72 o germanio-76" | Under ES, Ge-74 counts as impurity; a Ge-72/Ge-74 layer with 0,01 % Ge-73 is controlled in EN and not in ES | pre-existing |
| N7 | 1C350 Note 3 (mixtures ≤ 30 %) | LV | 62 listed entries incl. .9 (thionyl chloride) and .51 (sulphur monochloride) | list lacks .9 and .51 | ≤ 30 % mixtures of these two CWC precursors are excluded in EN and controlled in LV | **NEW** |
| N8 | 1C107.a.1 (graphite) | BG | "Cylinders having a diameter of 120 mm or greater and a length of 50 mm or greater" | replaced by the lead-in "При машинна обработка може да се получат следните продукти:" | **Legally inert**: any stock that yields such a cylinder also yields the a.2 tube (Lean `1C107a1_BG_inert`) | **NEW** |

### 3.2 Comparator direction and ranges

| # | Entry | Lang | EN | Divergent | New? |
|---|---|---|---|---|---|
| C1–C3 | 2B510.b.2 (AM equipment vacuum) | NL, EL, SL | "equal to or less than 100 Pa" | "gelijk aan of groter dan" / "ίσου με μεγαλύτερου από" / "100 Pa ali več" (≥ 100 Pa) | **NEW (regression of the 2026/1405 fix)** |
| C4 | 1C001.c (conductive polymers) | DA | sheet resistivity "less than 100 ohms/square" | "på mere end 100" | pre-existing |
| C5 | 1C003.a (magnetic alloys) | EL | thickness "0,05 mm or less" | "0,05 mm και άνω" (and above) | pre-existing |
| C6 | 2B230.b (pressure transducer seals) | ET | Ni alloy "more than 60 %" | "kuni 60 %" (up to) | pre-existing |
| C7 | 5A001.a.4 (hardened telecom) | GA | "designed to operate above 397 K" | "faoi bhun 397 K" (below) | pre-existing |
| C8 | 6A004.c.1 (lightweight mirrors) | SK | "less than 20 % equivalent density" | "viac ako 20 %" | pre-existing |
| C9 | 6A005.d.1.a.1 (lasers) | DA | wavelength "equal to or less than 1 570 nm" | "mindst 1 570 nm" (at least) | pre-existing |
| C10 | 1B001.b Technical Note (tape-laying machines) | NL | band widths "greater than 25,4 mm" and ≤ 304,8 mm | "ten hoogste 25,4 mm en ten hoogste 304,8 mm" | pre-existing |
| C11 | 6A005.a.10 | MT | wavelength "exceeding 2 100 nm" | "inqas minn 2 100 nm" (less) | pre-existing |
| C12 | 1C010.c Note d (ceramic fibres exclusion) | SK | melting point "lower than 2 043 K" | "nad 2 043 K" (above) | pre-existing |
| C13 | 6A001.a.1.a.2.b.3.a (sonar) | SK | "below 350 kHz" | "nad 350 kHz" | pre-existing |
| C14 | 6A001.a.2.g.4 (hydro-acoustic sensors) | SK | "below 20 kHz" | "nad 20 kHz" | pre-existing |
| C15 | 6A001.a.1.c.1 (acoustic projectors) | FI | "below 10 kHz" | "yli 10 kHz" (above) | pre-existing |
| C16–C17 | 6A004.f.1 (wavefront sensors) | HR, MT | frame rates "equal to or more than 1 kHz" | "1 kHz ili manja" / "1 kHz jew inqas" | pre-existing |
| C18 | 6A005.a.1 | GA | output power "exceeding 1 W" | "ar lú í ná 1 W" (less) | pre-existing |
| C19–C20 | 6A005.d.1.d.3.b | DA, MT | power "greater than 10 W" | "mindre end" / "inqas minn" | pre-existing |
| C21 | 6A008.k.2 Note b (radar exclusion) | GA | pulse width "greater than 30 ns" | "ar lú é ná 30 ns" | pre-existing |
| C22 | 6A005.c.1 Note 1 (laser exclusion) | ET | peak power "less than 20 W" | "üle 20 W" (above) | pre-existing |
| C23 | 9B106.a.1.b (MTCR environmental chambers) | CS | "from below 223 K to above 398 K" | "od 223 K do 398 K" | pre-existing |

### 3.3 Cross-references (exclusion notes or scopes moved to another entry)

| # | Entry | Lang | EN | Divergent | Effect | New? |
|---|---|---|---|---|---|---|
| R1 | 4D004 Note (update software) | PL | "4D004 does not control ..." | "Pozycja 4A004 nie obejmuje ..." | The software exclusion is attached to a hardware entry, so in PL the software stays under 4D004 | pre-existing |
| R2 | 6A005 Note 5 (ruby < 20 J, N₂, Kr lasers) | GA | "6A005 does not control" | "Ní rialaítear le 6A001" | The exclusion is inert in GA | pre-existing |
| R3–R4 | 7D004 Note (common source code) | IT, LT | "7D004 does not control" | "7E004 ..." | The source-code exclusion is lost | pre-existing |
| R5–R6 | 7E004.b Note | ET, GA | "7E004.b does not control" | "7D004.b" / "7D004" | The technology exclusion is lost | pre-existing |
| R7 | 5E002.a Note | HU | "5A004.b., 5D002.a.3.b. or 5D002.c.3.b." | "5D002.c.3.b. vagy 5D002.c.3.b." | The exclusion for 5D002.a.3.b technology is lost | pre-existing |
| R8 | 6A002.a.2.c.3 Note (photocathodes) | LV | "6A002.a.2.c.3. does not control" | "6A002.a.2.b.3." | The exclusion is moved to another item | pre-existing |
| R9 | 6A003.b.1.b.2 | LV | "optical control equipment specified in 6A004.d" | "6A004.a" (mirrors) | Different scope | pre-existing |
| R10 | 3B001.g (masks), 3B001.j | PT | "3A001, 3A501.a.15. or 3A501.a.16." | "... ou 3A001.a.16" (does not exist) | Masks for 3A501.a.16 ICs are not covered in PT | **NEW** |
| R11 | 9B002.b and 9D004.b | EL | "9E003.h. or 9E003.i." | "9A003.θ" (does not exist) | Narrower in EL | pre-existing |
| R12 | 9A004.d (spacecraft mission equipment) | EL | "... 6A008.k., 6A008.l. or 9A010.c." | "6A008.κβ" (= .v, does not exist) | 6A008.l payloads drop out of the EL list | pre-existing |
| R13–R14 | 1C010.d.1.b | ET, FR | "1C008.d. to 1C008.f." | "1C008.b–1C008.f" | Broader in ET and FR | pre-existing |
| R15 | 6A005.b.2.b Note (argon ≤ 50 W) | GA | "6A005.b.2.b. does not control" | "6A005.a.2." | The exclusion is moved | pre-existing |
| R16–R17 | 2B201.a Note (large milling machines, NSG) | FR, SL | "2B201.a. does not control milling machines [X > 2 m, accuracy > 30 μm]" | "2B201.b ne vise pas les machines de rectification" / "Točka 2B201.b ne vključuje ... strojev za brušenje" | The milling-machine exclusion is lost in FR and SL | pre-existing |

Also confirmed but lower impact (definitional or informative):
- GA 'missile' Technical Notes in 1C101, 1C116, 1C117, 3A102, 5A101 and 6B108 all say "In 9B105";
- EL 0B001.b Technical Note says "0A001.b";
- DA 1B001.g Technical Note says "1B001.b";
- RO 5D001.e Technical Note says "5A001.d";
- SK 6E003.a.1 Technical Note says "6D003.a.1";
- EL 9A108 Note says "9C108";
- ET 9E003.a.2 Technical Note says "a.2.d and a.2.d";
- N.B. pointers: HR 2D101 "9A004" (for 9D004), SK 5D002 "7A005" (for 7D005), DA and LV 6A203 "6D203" (for 6E203).

### 3.4 Boundary (strictness) divergences: confirmed examples

These differ only at the threshold value itself:
- "space-qualified" (Part I): EN "greater than 100 km", ES and HU "100 km or more";
- Part I "corrosion resistant to UF₆": EN "60 % or more nickel", SV "mer än 60";
- 1C006.d.2: EN "1,5 g/ml or more", EL "άνω του";
- 1C111.a.2.b: EN "85 % or more", NL "meer dan 85";
- 1C118.a.2: EN "greater than 0,10 %", DA "mindst";
- 1C010.c.1.a: EN "50 % or more", FI "yli 50".

There are 235 strictness candidates in `work/cmp_r2288.tsv`, mostly classifier noise. Apart from
these examples they are **unreviewed**.

### 3.5 Clerical and typographic (not counted)

- **Lost superscripts**: "12,7 × 106 m" for 10⁶ and similar. 24 unit×language cases (CS, ES,
  GA, SK, MT, HU, DE, ET).
- **Lost decimal comma**: "0 005 J", "0 130 μm", "99 999 %". 17 cases (LV, SK, CS, LT, FI, BG, PL).
- **K/°C sign missing**: SK 1B228.a, 1B231.b.1, 3A001.a.3.c, 3A229.c.6 ("23 K (250 °C)"); PT 1B228.c.2.
- **Malformed CAS**: GA 2, HU 4, SK 6. All CAS check digits are valid.
- **Formula garbled**: LT 3A002.d.4.a ("20log_(10–2)0log"); FI 6C004.c.2 ("3,3×10-1^(1)").
- **Reference typos**: BG "3A1901.a.15", GA "7A1203.a", ES 3A501 "Tera (^12)", HR "B.36.10",
  CS 2B201 "ISO 230-2:7".

## 4. Wassenaar and CCL

- **Targeted check.** For every finding in a Wassenaar-derived entry, the EN phrase appears
  verbatim in the Wassenaar 2025 list:
  - comparators: C4, C5, C7–C22;
  - numbers: N2, N3, N5;
  - references: R1–R9, R11–R15.

  The EN text is therefore correct and the divergent version is the outlier.
- **Entries outside Wassenaar.** 0B001, 2B201, 2B230 (C6; NSG), 1C107, 9B106 (MTCR), 1C350 (AG),
  2B510, 3B001.g's 3A501 reference and 3C507 (EU-only) are not in Wassenaar. For these, EN agrees
  with the other ~20 language versions.
- **US CCL.** The EN number and comparator phrases of N2, N3, N5, C4, C5, C7–C22 were searched
  in 15 CFR 774 Supp. 1 (eCFR 2026-12-01). All are present (modulo spacing such as "1W")
  except 5A002 Note 2.g, where the **CCL says "16 or fewer concurrent users"** (the
  same as CS) while Wassenaar 2025 and EU-EN say 32. This is probably a US lag in implementing
  the Wassenaar change. The CS text is a stale EU translation.
- **Systematic EU-EN vs Wassenaar comparison** (`src/wassenaar.py`, 144 common entries). It is
  **inconclusive**. pdftotext loses superscripts and page furniture leaks into the text, so the
  per-entry numeric diff is dominated by artefacts. No genuine EU/WA numeric difference was
  identified in the entries read.

## 5. Novelty per finding

- **2B510.b.2 (C1–C3).** The 2025 error is public: it is corrected by 2026/1405, recital 2.
  That it came back in NL, EL and SL in 2026/2288 is found nowhere else; the prior-art step
  found it independently on 2026-12-11. New.
- **All other 45 items.** None appears among the 18 OJ corrigenda or in 2026/1405 (table 2a of
  `STATUS_CHECK.md`). No NGO, academic or Commission source mentions them. New, with a weak
  negative for paywalled journals.
- **Method.** No systematic, machine-checked multilingual audit of the dual-use list, and no
  formal-methods treatment of any export-control list, was found. New, with a weak negative.

## 6. Lean

File: `formal/Formal/ExportControl/AnnexI.lean`. It is self-contained and imports only
Mathlib NormNum, Linarith and the `Rat` order. `lake env lean` reports no errors, warnings or
`sorry`.

The model has three parts:
- `Cmp` (gt, ge, lt, le) with a decidable `holds` over ℚ;
- `Threshold`;
- general lemmas: `flip_separates` (opposite directions always have a separating value),
  `ge_gt_differ_at_bound` and `le_lt_differ_at_bound`.

Per-finding theorems:
- `2B510_vacuum_10Pa`, `2B510_atmosphere`, `2B510_agree_iff`: without inert gas, the EN and
  NL/EL/SL readings agree only at exactly 100 Pa.
- `0B001c4_BG`, `1C001b_BG_witness`, `1C001b_BG_empty`, `8E002c4b_BG`, `2B201b1_CS`,
  `5A002_note2g_CS`, `3C507b_ES` (an explicit isotopic composition), `1C350_note3_LV`,
  `1C350_note3_LV_count`.
- `1C107a1_BG_inert`: the BG omission has no effect under the containment reading.
- `all_flips_separate`: all 17 listed comparator flips C4–C22 are separated by their witnesses.
- `9B106_CS`, `misattached_note`, `2B201a_note_FR_SL`, and the strictness examples.

Limits: each theorem is about the encoded reading of one criterion. Other criteria of the entry
are identical across versions and are not modelled.

## 7. Caveats

- **Authentic text.** The audited text is the OJ XHTML produced from the Formex master
  (Publications Office). The signed PDF was not compared: EUR-Lex throttled the PDF requests.
  Re-check the 10 NEW items against the authentic PDF before any notification.
- **Recall is unknown.** The comparator classifier missed EL 2B510.b.2, and lists C, R1 and most
  STRICTNESS candidates are unreviewed. The 48 items are a lower bound.
- **Legal effect.** Under CJEU case law (Stauder, CILFIT, Lubella, EMU Tabac) a divergent
  version cannot be read in isolation, and a court would most likely follow the shared
  meaning. In practice, customs officers, licensing authorities and exporters work from their
  own language version. So the items are real sources of legal uncertainty, not settled
  differences in the law.
- **Expert review.** "Confirmed" means read and judged by this agent. A native-speaker lawyer
  for each language should confirm before any external claim, especially for GA, MT, HR and ET.
