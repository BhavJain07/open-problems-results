# Parameters used, with primary sources (checked 2026-12-08)

Each number below is encoded in `formal/Formal/CliffAtlas/Model.lean`.

## Poverty guidelines

- **2025 HHS guidelines, 48 states + DC:** $15,650, plus $5,500 for each extra person (1: 15,650; 2: 21,150; 3: 26,650; 4: 32,150).
  - Source: 90 FR 5917, Jan 17 2025, https://www.govinfo.gov/content/pkg/FR-2025-01-17/html/2025-01377.htm
  - Used for the 2026 §36B credit. Under 26 CFR 1.36B-1(h) the credit uses "the most recently published poverty guidelines" as of the first day of open enrollment (Nov 1 2025).
  - Also the basis of the SNAP FY2026 tables.
- **2026 HHS guidelines:** $15,960, plus $5,680 for each extra person (2: 21,640; 3: 27,320; 4: 33,000).
  - Source: 91 FR 1797, Jan 15 2026, https://www.govinfo.gov/content/pkg/FR-2026-01-15/html/2026-00755.htm
  - Used for Medicaid and CHIP. TX applies them from Apr 1 2026 (TWH C-131.1); PA CHIP from Mar 1 2026.

## Federal income tax, 2026

All from Rev. Proc. 2025-32, https://www.irs.gov/pub/irs-drop/rp-25-32.pdf.

- **Rate schedules, §4.01 Tables 1–3:**
  - Single: 10% up to 12,400; 12% to 50,400; 22% to 105,700; 24% to 201,775.
  - Head of household: 17,700 / 67,450 / 105,700 / 201,750.
  - Married filing jointly: 24,800 / 100,800 / 211,400 / 403,550.
- **Standard deduction, §4.14(1):** single $16,100; head of household $24,150; married filing jointly $32,200.
- **EITC, §4.06(1) and statute §32(b)(1):**

  | Qualifying children | Credit % | Earned income amount | Max credit | Phase-out % | Phase-out threshold (other / MFJ) |
  |---|---|---|---|---|---|
  | 0 | 7.65 | 8,680 | 664 | 7.65 | 10,860 / 18,140 |
  | 1 | 34 | 13,020 | 4,427 | 15.98 | 23,890 / 31,160 |
  | 2 | 40 | 18,290 | 7,316 | 21.06 | 23,890 / 31,160 |
  | 3+ | 45 | — | 8,231 | 21.06 | 23,890 / 31,160 |

- **Child tax credit** (§24 as amended by Pub. L. 119-21 §70104):
  - $2,200 per child (§4.05(1)).
  - Refundable portion: at most $1,700 per child (§4.05(2)), and at most 15% of earned income above $2,500 (§24(h)(6)).
- **FICA:** 6.2% + 1.45% (26 USC 3101). The 2026 wage base is $184,500 (IRS Topic 751).

## ACA premium tax credit, 2026

- **Applicable percentages:** Rev. Proc. 2025-25 §3.01, https://www.irs.gov/pub/irs-drop/rp-25-25.pdf.

  | Income (% of poverty line) | Applicable % |
  |---|---|
  | below 133 | 2.10 |
  | 133–150 | 3.14 → 4.19 |
  | 150–200 | 4.19 → 6.60 |
  | 200–250 | 6.60 → 8.44 |
  | 250–300 | 8.44 → 9.96 |
  | 300–400 | 9.96 |

  Within a band the percentage rises "on a sliding scale in a linear manner" (§36B(b)(3)(A)(i)).
- **400% cap restored:** §36B(c)(1)(A) requires income that "equals or exceeds 100 percent but does not exceed 400 percent". The enhanced table (§36B(b)(3)(A)(iii)) and the suspension of the cap (§36B(c)(1)(E)) apply only to years "beginning after December 31, 2020, and before January 1, 2026".
- **No extension enacted:** H.R. 1834 passed the House on Jan 8 2026 and has stalled in the Senate. This rests on secondary reporting; the Cornell §36B text shows no amendment.
- **Repayment of excess advance credit:** the cap is struck from 2026 (Pub. L. 119-21 §71305; Rev. Proc. 2025-32 §2.04). This is irrelevant here because we assume income is projected correctly.
- **Benchmark premiums:** KFF State Health Facts, "Average Marketplace Premiums by Metal Tier", 2026 benchmark (second-lowest-cost silver plan) for a 40-year-old:
  - TX $661/mo; PA $572/mo; US $625/mo.
  - https://www.kff.org/affordable-care-act/state-indicator/average-marketplace-premiums-by-metal-tier/
- **Age curve:** CMS federal default curve, which TX and PA use: 0–14: 0.765; 30: 1.135; 35: 1.222; 40: 1.278; 60: 2.714.
  - https://www.cms.gov/files/document/statespecagecrv042517pdf
  - https://www.cms.gov/CCIIO/Programs-and-Initiatives/Health-Insurance-Market-Reforms/state-rating
- **KFF example:** 60-year-old at $65,000 ("415% FPL"), US-average benchmark $15,914/yr, "pays $10,389 more annually".
  - https://www.kff.org/affordable-care-act/how-will-the-loss-of-enhanced-premium-tax-credits-affect-older-adults/

## SNAP, FY2026 (Oct 1 2025 – Sep 30 2026)

- **FNS COLA tables:**
  - Maximum allotments and deductions: https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-fy26maximumAllotments-deductions.pdf
  - Income eligibility standards: https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-fy26-incomeEligibilityStandards.pdf
  - Minimum allotments: https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-fy26MinimumAllotments.pdf
- **Maximum allotment:** 1: $298; 2: $546; 3: $785; 4: $994.
- **Standard deduction:** $209 for 1–3 people; $223 for 4.
- **Gross income limits:**
  - 165% FPL: 2,152 / 2,909 / 3,665 / 4,421 (FNS Table 3).
  - 200% FPL: 2,610 / 3,526 / 4,442 / 5,360. These are twice the FNS 100% table, as given in Wisconsin DHS Ops Memo 25-13, a secondary source.
- **Excess shelter cap:** $744. **Minimum benefit:** $24 for households of 1–2.
- **Rules:**
  - 7 CFR 273.9(d)(2): 20% earned income deduction.
  - 7 CFR 273.10(e)(1)(i)(H): excess shelter is the amount above 50% of income after other deductions.
  - 7 CFR 273.10(e)(2)(ii)(A): benefit = maximum allotment − 30% of net income.
  - 7 CFR 273.10(e)(2)(ii)(C): minimum benefit for 1–2 person households.
  - 7 CFR 273.10(e)(2)(iii): households of 3+ with zero benefit get nothing.
  - Source: https://www.law.cornell.edu/cfr/text/7/273.10
- **BBCE** (FNS chart, Nov 2026, https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-BBCEstatesChart-Nov2026.pdf):
  - TX: 165%, asset limit $5,000.
  - PA: 200%, no asset limit.
  - 7 CFR 273.9(a): categorically eligible households "do not have to meet either the gross or net income eligibility standards".
- **SUA, FY2026** (FNS table, https://fns-prod.azureedge.us/sites/default/files/resource-files/2026-05-21-SUA-Table-FY26.xlsx):
  - TX heating/cooling SUA: $445 (also in TX Bulletin 25-15).
  - PA heating/cooling SUA: $857.
  - Under Pub. L. 119-21, a household without an elderly or disabled member qualifies for the heating/cooling SUA by paying heating or cooling costs separately (TX Bulletin 25-20; PA DHS HSUA page).

## Medicaid / CHIP, 2026 (MAGI; 5-point disregard under 42 CFR 435.603(d)(4))

- **Sources:**
  - MACPAC MACStats Exhibits 35–36 (Feb 2026).
  - TX Texas Works Handbook C-131.1 (effective Apr 1 2026) and C-131.2: https://fhb.hhs.texas.gov/handbooks/texas-works-handbook/c-130-medical-programs
  - PA DHS CHIP Income Guidelines Chart (effective Mar 1 2026): https://www.pa.gov/content/dam/copapwp-pagov/en/dhs/documents/chip/eligibility-and-benefits/documents/chip-income-guideline-chart.pdf
- **Texas:**
  - Children: ages 1–5 to 144%; ages 6–18 to 133%; CHIP to 201%.
  - Parent/caretaker (TP 08): fixed $/month: size 2 $196; size 3 $230; size 4 $277 (one parent) or $285 (two parents).
  - No expansion: childless adults are not covered.
  - CHIP enrollment fee per household per year (TWH D-1820): $0 at or below 151%; $35 above 151% up to 186%; $50 above 186% up to 201%.
- **Pennsylvania:**
  - Expansion adults: 133% (138% with the disregard).
  - Children: ages 1–5 to 157%; ages 6–18 to 133%; CHIP to 314%.
  - CHIP premium per child per month (eff. Jan 1 2026): free up to 208%; $65 for 208–262%; $91 for 262–288%; $104 for 288–314%; full cost ("At Cost") $281 above 314%.

## Pennsylvania personal income tax

- **Rate:** 3.07%, with no standard deduction or personal exemption (72 P.S. §7302; PA DOR page https://www.pa.gov/agencies/revenue/resources/tax-types-and-information/personal-income-tax).
- **Tax Forgiveness** (72 P.S. §7304, Schedule SP; https://www.pa.gov/agencies/revenue/forms-and-publications/pa-personal-income-tax-guide/tax-forgiveness):
  - 100% forgiveness up to $6,500 (unmarried) or $13,000 (married), plus $9,500 for each dependent.
  - Each further $250 cuts forgiveness by 10 points.
- **Working Pennsylvanians Tax Credit:** refundable, 10% of the federal EITC (Act 45 of 2025).
  - https://www.pa.gov/agencies/revenue/resources/tax-types-and-information/personal-income-tax/working-pennsylvanians-tax-credit

## Texas

No state income tax (Tex. Const. art. 8, §24-a).
