# Child-support guidelines: statute vs official tables/calculators, with exact witnesses

**Status (2026-12-12).** Seven states audited: CA, TX, FL, NY, PA, IL, OH. The exact computation is in
`src/*.py` (Python `fractions`, integer cents; output in `work/results.txt`). There are 39 Lean theorems in
`formal/Formal/ChildSupport/{Texas,NewYork,Florida,Pennsylvania,Illinois,California,Ohio}.lean`.
There is no `sorry`. All are `decide +kernel` except one (`tx_calc_float`, `native_decide`, which evaluates IEEE
doubles). Each file was checked with `lake env lean`.

*These are claims about formulas and published tables. They are not claims about any family's case, and they
are not legal advice. Most of the amounts are rebuttable presumptions that a court may deviate from.*

## 1. Calculator / official table vs law

| State | Official artefact | Test | Result |
|---|---|---|---|
| NY | OTDA Child Support Standards Chart LDSS-4515 (03/2026) | all 9,500 cells ($10,000–$199,900, 1–5+ children) vs FCA §413(1)(c),(d) | **0 mismatches** |
| TX | OAG monthly calculator (JavaScript) | §154.128/129 percentages, 112 cells | 108 match; **4 low-income cells give 28.87 %/31.32 % where §154.129(b) prints 28.88 %/31.33 %** (exact half, rounded down by float arithmetic; ≤ $0.10/month) |
| TX | §154.129 tables vs §154.128 formula | 112 cells | all equal the formula rounded half-up |
| TX | OAG 2026 tax charts (employed + self-employed) | 352 rows recomputed from the documented method | 5 one-cent differences; row $16,800 (SE) prints $2,810.39, its own footnote example $2,810.40 |
| TX | calculator JS | bracket table | bracket floors are `12400.01` etc. (tax understated by ≤ $0.004/yr); no bracket above $1,000,000 taxable (globals left undefined/stale); `parseInt` truncates the state-tax deduction |
| PA | 15 worked examples in Rules 1910.16-2/16-4 | recomputation | all schedule look-ups correct; all amounts use an **unstated whole-percent rounding** of income shares (±$9.47/month vs literal rule). The $392 in 16-4(d)(1) Ex. 1 matches neither convention ($391.38 rounded, $395.33 exact) |
| PA | 231 Pa. Code online HTML of Rule 1910.16-3 | | omits the **shading** that Rule 1910.16-2(e)(1) depends on (only the PDF shows it) |
| IL | HFS 2026 conversion table + schedule | brackets, monotonicity | contiguous, monotone. Addendum p. 24 carries a leftover reviewer comment |
| FL, PA, IL | schedules | monotone in income and in children | yes (positive results) |

## 2. Internal pathologies (exact witnesses)

**New York (FCA §413(1)(d))**, 2026 values (poverty $15,960; SSR $21,546), annual:
- Five children: income $24,553.84 → obligation **$300**, keeps $24,253.84. Income $24,553.85 → obligation **$3,007.85**,
  keeps $21,546.00. The obligor keeps less at every income up to $37,313.59 and keeps exactly $21,546 from
  $24,553.85 to $33,147.69 (a 100 % marginal rate) [`ny_notch_k5`, `ny_k5_below`, `ny_flat_band`].
- **More children, lower order:** at $24,553.84 the order is $3,007.84 for 1, 2, 3 or 4 children and $300 for five.
  At $19,300 the order is $600 for one child and $300 for two. The official chart shows such reversals in 53 rows
  (e.g. row $24,500: 2,954 / 2,954 / 2,954 / 2,954 / 300) [`ny_children_reversal`, `ny_chart_row_24500`].
- One child: $19,228.91 → $300; $19,228.92 → $600 [`ny_notch_k1`].
- Scale: 27 % of NY orders are ≤ $50/month (Venohr et al. 2023). The reversal between 1 and 2 children affects
  obligors with income $19,228.92–$21,279.99, and 92 % of orders involve one or two children.

**Texas (§154.125(b),(c))**: net resources $999.99 → 15 %; $1,000.00 → 20 %. With one child, one cent more raises support by
**$50.0015/month**. The obligor keeps $849.99 before and $800 after, and does not recover until $1,062.49. The
same holds for 1–5 children (recovery by $1,083.33) [`tx_notch_k1..k5`, `tx_recover_k1`]. Full-time federal minimum
wage is $1,160.54 net on the OAG chart. Obligors at or near minimum wage are therefore in or near the notch.

**Illinois (§505(a)(3.3))**: $40/child minimum (max $120) at gross ≤ 75 % FPG = $997.50/month (2026). At $997.51
the one-child order is the schedule amount, **$207** (3 children: $120 → $382). From **2027-01-01 (P.A. 104-733)**
the threshold is 100 % FPG = $1,330. On 2026 tables the order goes $40 → **$265** (3 children $120 → $488)
[`il_notch_2026`, `il_notch_2027`].

**Illinois P.A. 104-733 shared care (eff. 2027-01-01)**: the new 110-night threshold and Adjustment Table include a cap
("may not be greater than the amount that would have been ordered under the basic support guidelines"). The cap has two
readings. With B = $1,000, equal incomes and 110 nights, they give **$273.97 vs $350.34/month**. Either way the order drops from
$500 at 109 nights [`il_cap_ambiguity`, `il_2027_cliff`].

**Ohio R.C. 3119.021(B)(1)**: each bracket's base rate should equal the previous bracket's average rate. For **three
children** the printed **16.541 %** at $177,417.24 is inconsistent. The implied rate is 16.5137 %, so this looks like a
transposition of 16.514 %. It inflates the formula by $48.43 across $177,417.24–$193,489.32, and the formula **drops
$47.42** when income passes $193,489.32. With 16.514 % both jumps are under $0.53, like the other rounding
jumps. Two children: 25.776 % at $39,044.16 (implied 25.766 %) gives +$3.81 then −$3.97 [`oh3_*`, `oh2_jumps`].
The statutory formula is therefore non-monotone in income at two points. We could not obtain JFS 07767 to see whether the
promulgated schedule inherits this. R.C. 3119.05(G)(2) also lets a court use the higher row, the lower row, or interpolate,
so there are three lawful answers between $600 rows. The 90-night 10 % cliff is known [`oh_cliff90`].

**California §4055 (SB 343 bands, operative 2024-09-01)**: the bands "$0–2,900 / $2,901–5,000 / $5,001–10,000 / $10,001–15,000"
leave TN in (2,900, 2,901), (5,000, 5,001) and (10,000, 10,001) **undefined**. TN is rarely a whole dollar [`ca_gaps`].
Support *decreases* from TN $10,000 to $10,001 ($2,500 → $2,499.10, one child, H% = 0) and from $2,900 to $2,901
[`ca_nonmono_*`]. The two lowest fractions would meet at TN ≈ $2,916.86, not $2,900. Low-income adjustment: with 4 or more
children, an obligor's remaining income falls as net income rises over $2,901–$2,929. With 10 children it falls over $2,447–$2,929 [`ca_lia_k4`].

**Florida §61.30(11)(b)**: at 73 overnights (20 %) the transfer becomes 1.5·B·(s − t). Crossing the threshold changes
support by B(0.5 s − 0.3). For an obligor with a share above 60 %, one more overnight **raises** support. Example: sole earner, B = $1,000: 72 nights $1,000, 73 nights **$1,200**. 73 nights is 20 % in 365-day years but not in 2028
[`fl_*`]. The 20 % cliff itself is known (FSU 2026 review).

**Pennsylvania 1910.16-4**: the 40 % cliff (145 → 146 nights: −$196 in Example 1). Part D yields a **negative**
obligation when the obligor's share is below t − 30 % (e.g. $2,000 vs $18,000, 164 nights). The worksheet's
÷365 conflicts with "40 % of the annual overnights" in leap years [`pa_*`].

**Gaps between schedule rows**: FL ($50 points), PA ($50 rows) and NY (chart lower bound) are tabulated at points, and
FL and PA give no rule for incomes in between. Ohio's statute explicitly allows three answers.

## 3. Novelty (honest)

Cliffs at shared-parenting thresholds and 100 % SSR bands are well documented. The NY reversal, the TX and IL
minimum/low-income notches as exact witnesses, the IL 2027 cap ambiguity, the Ohio coefficient anomaly, the CA band gaps under
SB 343, and the calculator-level discrepancies were not found in the literature we searched. See `STATUS_CHECK.md`.

## Files
- `src/{tx,ny,fl,pa,il,ca,oh}.py`, `work/results.txt`, `dl/` (official sources, 34 MB)
- `paper/main.tex`, `paper/main.pdf` (6 pp.; copied to `~/Downloads/New results (drafts)/child-support-guidelines-audit.pdf`)
- `NOTIFY.md` (draft letters, **not sent**)
