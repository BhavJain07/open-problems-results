# STATUS_CHECK: auditing IRS Publication 15-T withholding tables (novelty check)

Date: 2026-12-12. Searches were run before any analysis and repeated at the end, including the
last 30 days.

## Question

Do the Pub. 15-T wage-bracket tables compute exactly what the percentage method says? Are the
percentage-method schedules consistent with IRC §1(j) (as adjusted by the Rev. Proc.), the
standard deduction and the documented Form W-4 design? Are the per-period tables consistent with
the annual ones? Are there pathologies (non-monotone withholding or net pay, gaps or overlaps)?

## What exists

| Source | What it covers | Overlap with this work |
|---|---|---|
| IRS Pub. 15-T editions 2020–2027 (irs.gov/pub/irs-pdf, irs-prior) | The tables themselves. "Future Developments" points to IRS.gov/Pub15T. | No errata page or correction notice for any wage-bracket or percentage table, 2020–2027. Pub. 15-T does not state how the wage-bracket tables are derived. |
| IRS.gov/Pub15T, Bloomberg Tax ("IRS Releases Final 2026 Withholding Tables"), PayrollOrg news (draft 2027 Pub. 15-T, 2026-11-13) | Release notes: draft vs. final, P.L. 119-21 changes, tip/overtime. | Release mechanics only. No cell-level consistency checks. |
| Idaho State Tax Commission, "Withholding table correction for 2023" | A *state* wage-bracket table error (Monthly, Married). | Shows such errors happen; not federal. |
| Payroll vendor explainers (Symmetry, QuickBooks, Patriot, eintime) | Wage-bracket vs percentage method, qualitatively. | None quantify the gap between the methods or check cells. |
| python-taxes (PyPI/GitHub) and similar libraries | Re-implement the Section 1 annual percentage method. | Implement it; they do not audit the tables against it or against the Rev. Proc. No GitHub issue found about a 15-T cell discrepancy. |
| Jones (2012, AEJ: Policy; NBER w15963), Highfill, Thorson & Weber (1998) | Behavioural over-withholding: inertia, precautionary motives. | About taxpayer behaviour, not about whether the published tables are internally exact. |
| GAO-18-548 (withholding tables after TCJA) | Accuracy of withholding *policy* against liability. | Policy level. No cell-level arithmetic. |

Searches run: "Publication 15-T errata wage bracket table error correction"; "2026 Publication
15-T correction OR revised OR errata"; the exact threshold "108,938" with "Step 2 checkbox"
(this returns only reproductions of the table: USDA NFC bulletin, Halfpricesoft, the Maryland
Comptroller memo); GitHub payroll libraries reimplementing 15-T; academic withholding accuracy
(Jones; Highfill); PayrollOrg 2027 coverage; and searches limited to the last 30 days (Dec 2026).

## Assessment

I found no public cell-by-cell audit of Pub. 15-T. I also found no statement, from the IRS or
anyone else, of the exact derivation rule for the wage-bracket tables, and no report of the
checkbox-schedule rounding defects or the wage-bracket cells that disagree with Section 1. The
facts here are elementary arithmetic that anyone holding the PDFs could recompute, so the risk
that the IRS knows about them internally is real. They are small: cents in the schedules, $1 a
pay period in a few cells. Novelty of the *method* (a full extraction, an exact rational
recomputation and a kernel-checked certificate of all 17,939 cells of 2026) is moderate. Novelty
of the *defects* is probable but low-stakes.

## Data provenance

- Pub. 15-T 2020–2026 from https://www.irs.gov/pub/irs-prior/p15t--YYYY.pdf.
- The 2027 edition from https://www.irs.gov/pub/irs-pdf/p15t.pdf (cover date Dec 2, 2026). It is
  byte-identical (same SHA-256) to irs-prior/p15t--2027.pdf.
- Rev. Procs. 2019-44, 2020-45, 2021-45, 2022-38, 2023-34, 2024-40, 2025-32 and 2026-35 from
  https://www.irs.gov/pub/irs-drop/.
- irs.gov did not block automated access. SHA-256 hashes are in data/SHA256SUMS.txt and
  revproc/SHA256SUMS.txt.
