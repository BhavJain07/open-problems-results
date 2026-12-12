# RESULT: an exact audit of IRS Publication 15-T (2020–2027 editions)

## Bottom line

1. **The 2026 tables are right, and this is now proved.** All 17,939 wage-bracket cells of the
   2026 edition are reproduced exactly: 4,794 cells in Section 2 (Forms W-4 from 2020 or later)
   and 13,145 in Section 3 (Forms W-4 from 2019 or earlier, 0–10 allowances). The Lean kernel
   checks this with `decide`. We had to infer the derivation rule, because Pub. 15-T does not
   state it, and it is exact: take the row midpoint, annualise it, apply the Section 1 annual
   schedule, divide by the number of pay periods, and round half up to $1 ($0.10 for DAILY).
   The 20 + 211 exact .50 ties in 2026 confirm half-up rather than half-even rounding.
2. **The biggest real-world number is a design feature, not an error.** Employers may legally
   choose either method, and for the same employee and wage the choice moves withholding by up
   to **$8.82 a month** (Section 2, 2026). That is $105.87 a year for a monthly payroll and up to
   **$164.88 a year** for a daily payroll. For pre-2020 Forms W-4 (Section 3) the figure is
   $9.30 a month. Every defect found below is far smaller than this legal gap.
3. **Defects. All are real, and all are small.**
   - (D1) **The "Step 2 checkbox" schedules violate "base = tax at the bracket start", in every
     edition from 2020 to 2027.** The design thresholds `(standard deduction + bracket end)/2`
     are half-dollar amounts. The table rounds them up to the next dollar but keeps the
     unrounded base amounts. As a result the published annual schedule **jumps**, by -$0.17 to
     +$0.18 a year, at 2–4 thresholds per edition. At least one jump per edition is *negative*:
     withholding falls when wages rise. In 2026 (Single, checkbox), a monthly raise from
     $9,078.16 to $9,078.17 *lowers* withholding from $1,709.34 to $1,709.33, and a monthly
     raise from $27,362.49 to $27,362.50 *lowers net pay* by 1 cent. Not corrected in any
     edition. In 2027 the whole Head-of-Household checkbox schedule is also shifted by
     +$0.50 (7 thresholds).
   - (D2) **Some wage-bracket cells disagree with the published percentage method by $1 a
     pay period.** These are 10 cells in 2023 and 11 in 2024 (MONTHLY, Single, checkbox) and
     **1 cell in the current 2027 edition** (MONTHLY, Head of Household, checkbox, row
     $5,385–$5,455: printed $659; Section 1 at the midpoint gives $658.495, i.e. $658).
     Each such cell is $1 a month ($12 a year) above what the stated derivation gives from the
     printed Section 1 schedule. The cause is the same as
     D1: the IRS derives the wage-bracket tables from the *unrounded* design schedule
     ($658.504 → $659), not from the schedule it prints.
   - (D3) **2020 only: 55 Section 3 DAILY cells are $1 a day too high.** The percentage method
     gives, for example, exactly $8.45, which rounds to $8; the table prints $9. These cells
     are reproduced only by double rounding (first to $8.50, then to $9). The Section 2 DAILY
     tables of the same edition used single rounding. Fixed from 2021 on, when the DAILY
     tables switched to dimes.
4. **Everything else matches exactly in all 8 editions:**
   - every STANDARD threshold and rate equals the Rev. Proc. §1(j) bracket + standard deduction
     − line-1g amount ($12,900 / $8,600);
   - every checkbox row is the regular schedule halved, up to the rounding in D1;
   - every Rev. Proc. base amount is cumulative;
   - all 368 per-period thresholds are the exact annual design threshold divided by the number
     of periods, rounded to the nearest $1 ($0.10 DAILY);
   - every per-period base is the cumulative tax on its own thresholds, up to cent rounding;
     the per-period tables differ from the annualised Section 1 method by at most 13.4 cents
     a period (2026);
   - the nonresident-alien Tables 1/2 are (SD − $4,300)/n and SD/n, rounded to the nearest
     dime;
   - the allowance Table 7 is $4,300/n, rounded to the nearest dollar;
   - no wage-bracket table has a gap, an overlap, a decreasing column, a column increasing in
     allowances, or a row-to-row withholding increase larger than the row width.

**Significance, stated plainly.** The defects are cents, or $1 a period in 22 cells over 8
years. They matter as *correctness* facts. A payroll engine that reproduces "the IRS tables"
cannot match Section 1 and Section 2 at the same time in those cells. They also violate a
mechanical identity that guarantees monotone withholding and monotone net pay (proved in Lean,
below). They do not matter as money. The substantive contributions are (i) a certificate that
the 2026 manual tables are exactly what the percentage method prescribes, (ii) the exact
derivation rule, which is undocumented, and (iii) the size of the legal method-choice gap.

## Per-edition results (exact, integer-cent)

| Edition | WB cells (S2 + S3) | WB ≠ published Sec. 1 | WB ≠ design schedule | Checkbox thresholds rounded | Base-identity jumps (annual, $) |
|---|---|---|---|---|---|
| 2020 | 4,710 + 12,606 | 0 + 55 (DAILY double rounding) | 0 + 55 | S: 3 | −0.05, +0.12 |
| 2021 | 4,806 + 13,035 | 0 | 0 | S: 4 | −0.06, +0.18 |
| 2022 | 4,806 + 13,024 | 0 | 0 | S: 3 | −0.05, +0.12 |
| 2023 | 4,698 + 13,255 | **10** | 0 | S: 3 | −0.06, +0.12, −0.17 |
| 2024 | 4,752 + 13,321 | **11** | 0 | S: 2 | −0.11, +0.12, −0.16, +0.18 |
| 2025 | 4,692 + 13,200 | 0 | 0 | S: 3 | −0.05, +0.11, −0.16, +0.18 |
| **2026** | 4,794 + 13,145 | **0** (Lean-certified) | 0 | S: 2 | −0.12, +0.18 |
| 2027 (current) | 4,686 + 13,123 | **1** | 0 | S: 4, HoH: 7 | −0.06, +0.16, −0.17 |

All D2 cells are $1 a month, 1 cent from the rounding boundary:

| Edition | Rows (MONTHLY, checkbox) | Printed | Section 1 at midpoint | Design at midpoint |
|---|---|---|---|---|
| 2023 (S) | 4,640–4,710; 4,990–5,060; …; 7,790–7,860 (10 rows, period $350) | 709 … 1,465 | x.49 | x.50 |
| 2024 (S) | 4,790–4,830; 4,900–4,970; …; 8,050–8,120 (11 rows) | 719 … 1,505 | x.494167 | x.504167 |
| 2027 (HoH) | 5,385–5,455 (p. 25) | 659 | 658.495 | 658.504167 |

### 2026 witnesses (Section 1, Single, Form W-4 Step 2 checkbox)

- Design: Rev. Proc. 2025-32 gives single SD $16,100 and bracket ends $201,775 and $256,225, so
  the thresholds should be $108,937.50 and $136,162.50. The table prints $108,938 and $136,163.
- At $108,938 the 24% row reaches $20,512.12, but the 32% row's base is $20,512.00 (jump −$0.12).
  Annual wages $108,937.99 → $20,512.1176; $108,938.00 → $20,512.00.
- At $328,350 the 35% row reaches $96,489.45, but the 37% row's base is $96,489.63 (jump +$0.18).
  One more cent of annual wages costs 18 cents of withholding.
- Payroll-level (Worksheet 1A, withholding rounded to the cent):
  - MONTHLY $9,078.16 → $1,709.34 and $9,078.17 → $1,709.33;
  - MONTHLY $27,362.49 → $8,040.78 and $27,362.50 → $8,040.80 (net pay −$0.01);
  - QUARTERLY and SEMIANNUAL witnesses are in data/audit2026.json.

### Method-choice gap, 2026 (wage bracket minus automated Section 1, per period)

| Period | Max over | Max under | Annualised (max abs) |
|---|---|---|---|
| WEEKLY | +$1.59 | −$1.68 | $87.38 |
| BIWEEKLY | +$4.05 | −$3.96 | $105.40 |
| SEMIMONTHLY | +$4.69 | −$4.69 | $112.54 |
| MONTHLY | +$8.82 | −$8.82 | $105.87 |
| DAILY | +$0.58 | −$0.63 | $164.88 |

- Section 4 (manual percentage) vs Section 1 differs by at most $0.078 a period (2026).
- Section 3 vs Section 1 (2019-or-earlier Forms W-4) differs by at most ±$9.30 a month.
- The optional rounding rules in Pub. 15-T add to these gaps: tax rounded to the nearest dollar
  (±$0.50), and wages rounded to the dollar or with "the last digit reduced to zero".

## Lean (Formal/IRSWithholding/, each file checked alone with `lake env lean`; no sorry)

- `Schedule.lean` (8 theorems) — the general lemma:
  - `eval_mono`: cumulative bases (base = tax at the bracket start) and rates ≥ 0 give monotone
    withholding;
  - `net_mono`: if in addition rates are ≤ 1, net pay is monotone too;
  - `not_mono_of_drop`: conversely, a base below the cumulative value makes withholding fall
    for some raise;
  - `net_not_mono_of_rise`: a base above the cumulative value makes net pay fall for some
    raise.
- `Witnesses.lean` (15 theorems): the 2026 D1 jumps and the monthly cent witnesses; the 2027
  and 2023 D2 cells (published and design values); the 2020 D3 double rounding.
- `Tables2026.lean` (15 theorems, generated by `scripts/gen_lean.py`): all 17,939 cells of the
  2026 Section 2 and 3 tables, checked by the kernel with `decide` in `Nat` arithmetic (about
  12 s). A perturbed cell makes it fail (tested).

## Method and validation

- **Sources.** Official PDFs from irs.gov: `irs-prior/p15t--2020..2026.pdf` and
  `irs-pdf/p15t.pdf` (2027, byte-identical to `irs-prior/p15t--2027.pdf`). The eight Rev. Procs
  are from `irs-drop`. SHA-256 hashes are in `data/SHA256SUMS.txt` and
  `revproc/SHA256SUMS.txt`. irs.gov allowed automated access.
- **Extraction.** `scripts/extract.py` (pdfplumber, in the project `.venv`). Validation:
  `scripts/crossval.py` compares every cell, page by page, with an independent engine (poppler
  `pdftotext -layout`), about 24,000 numeric cells per edition, with 0 differences in all 8
  editions. It also checks that rows are contiguous from $0 with no gaps or overlaps, and the
  row counts (8 rows per schedule; wage-bracket row counts in `data/extract_log.txt`).
- **Arithmetic.** Exact `fractions.Fraction` over integer cents throughout (`scripts/check.py`).
- **Derivation rule.** Inferred by testing candidate rules on every cell:
  - midpoint vs. Section 4 period tables: 120 mismatches in 2026;
  - Section 5 with the Table 7 allowance: 2,092 mismatches;
  - Section 5 with the exact allowance: 265 mismatches;
  - annualised Section 1: 0 mismatches.
- **Rev. Proc. parsing.** `scripts/revproc.py`. The Rev. Proc. base amounts themselves are
  verified to be cumulative.
- **Reproduce:**
  - `scripts/extract_all.sh` (re-extract and cross-validate);
  - `scripts/check_all.sh` (writes `data/summaryYYYY.json`; for the full item lists run
    `python3 scripts/check.py YYYY --json data/auditYYYY.json`);
  - `python3 scripts/gen_lean.py 2026 …/Tables2026.lean`.

## Limitations

- 2025: the edition was built on Rev. Proc. 2024-40. P.L. 119-21 later raised the 2025
  standard deduction, and the 2025 tables were not reissued. This is a policy choice, not a
  table error, and is not counted.
- "Design schedule" means the 1g/standard-deduction/halving construction described in
  Worksheet 1A and in the Form W-4 instructions. The IRS's internal generator is not public;
  our rule is inferred, but it fits every cell of 7 editions exactly.
- The witnesses round per-period withholding half up to the cent; Pub. 15-T does not say how
  automated systems round.
- Section 7 (Indian gaming) tables and the pension Worksheet 1B Part II were not audited.
- Not found is not proof of absence: we found no public report of D1–D3, but the IRS may know
  about them internally.

## Files

- `STATUS_CHECK.md` (novelty check);
- `NOTIFY.md` (draft to the IRS; **not sent**);
- `paper/main.tex` and `paper/main.pdf`;
- `scripts/`;
- `data/` (`tYYYY.json` extractions, `auditYYYY.json` full results, `revproc.json`);
- Lean files in `lean/Formal/IRSWithholding/`.
