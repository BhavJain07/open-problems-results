# Certified cliff atlas: Texas and Pennsylvania, tax year 2026

**Status (2026-12-08).** Milestone 1 (the KFF example) is done. Milestone 4 (all cliffs on [0, $150,000], with a completeness theorem) is done for **2 states × 5 household types**. Validation against PolicyEngine-US covers 17 points.

*This models statutory rules for stylised households. It is not individual advice, a benefit-eligibility determination, or a tax calculator. The proofs show that the conclusions follow from our encoding; they do not show that the encoding is the law. All assumptions are listed below.*

## What is proved (Lean 4 v4.36.0, `formal/Formal/CliffAtlas/`)

| File | Content | Proof method |
|---|---|---|
| `Model.lean` | Computable model over exact `Rat`, with every parameter cited. It covers federal income tax (brackets, standard deduction, CTC/ACTC, EITC), FICA, PA PIT (3.07%, Tax Forgiveness, Working Pennsylvanians Tax Credit), SNAP, Medicaid/CHIP and the §36B premium tax credit. | definitions |
| `KFF.lean` | **Milestone 1.** `kff_10389`: the KFF $10,389 is reproduced exactly. Also `kff_cliff400` and two state-level 400% cliffs. | `decide +kernel` (kernel-checked; axioms are only `propext`, `Classical.choice` and `Quot.sound`) |
| `Atlas.lean` | 10 `complete_*` theorems, plus 114 `cliff_*` and `recover_*` theorems (57 of each). | `complete_*`, `recover_*`: `native_decide`. `cliff_*`: `decide +kernel` |

### Milestone 1: KFF's $10,389

KFF's example is a 60-year-old earning $65,000, which is 415.3% of the 2025 poverty line. The US-average 2026 benchmark premium is $15,914.

- **2026 law:** the credit is $0 (`kff_ptc2026`).
- **Expired 2021–2025 rules:** the credit is 15,914 − 8.5% × 65,000 = **$10,389** (`kff_ptcEnhanced`, `kff_10389`).

KFF's number therefore measures the *policy change* at a fixed income. The corresponding *earnings* cliff under 2026 law is `kff_cliff400`. At $62,600 (exactly 400% FPL) the credit is 15,914 − 9.96% × 62,600 = **$9,679.04**. At $62,601 it is $0.

Using state benchmark premiums and the full model, a 60-year-old single adult who earns $62,601 instead of $62,600 loses:
- **$10,608.87 in Texas**, and recovers only at **$77,127**;
- **$8,340.87 in Pennsylvania**, and recovers only at **$74,419**.

### Shape of the completeness theorem

For each state S and household H:

```
theorem complete_S_H : ∀ e, e < 150000 →
    (net .S H (e+1) < net .S H e ↔ e ∈ [list])
```

So the listed points are **exactly** the whole-dollar steps on [0, $150,000] at which earning $1 more lowers net resources. Every cliff in this model is a **single-dollar jump** (a "notch").

**There is no stretch of earnings where the marginal effective tax rate exceeds 100%.** The highest-EMTR stretches stay at or below 100% at $1 resolution. Phase-out rates stack (FICA 7.65% + 12% bracket + EITC 21.06% + SNAP 24% + PTC contribution slope), but they stay below 100%.

The economically large losses come from the jumps, together with how long recovery takes. `recover_*` proves that after the cliff at `a`, net resources stay strictly below net(a) until earnings reach `r`.

## The cliff table

**Definitions.**
- **Net resources** = earnings − employee FICA − federal income tax after credits (refundable EITC/ACTC included) − PA income tax (PA only) + 12 × monthly SNAP − annual cost of covering every household member with benchmark-equivalent health coverage.
- **"Cliff at a"**: earning a+1 instead of a loses the stated amount.
- **"Break-even"**: the smallest earnings r > a with net(r) ≥ net(a).

### Texas (did not expand Medicaid; no state income tax; SNAP BBCE at 165% FPL)

| Household | Cliff at $ | Loss $ | Break-even $ | Rule(s) responsible |
|---|---|---|---|---|
| Single, 40 | 20,814 | 215.95 | 21,277 | §36B applicable % jumps 2.10% → 3.14% at 133% FPL (Rev. Proc. 2025-25) |
| | 25,824 | 609.27 | 26,706 | SNAP BBCE gross limit 165% ($2,152/mo) |
| | 62,600 | 1,696.24 | 64,713 | §36B(c)(1)(A) 400% FPL cap |
| Single, 60 | 20,814 | 215.95 | 21,277 | §36B 133% step |
| | 25,824 | 609.27 | 26,706 | SNAP 165% |
| | **62,600** | **10,608.87** | **77,127** | §36B 400% cap |
| Single parent (30), child 4 | **3,434** | **7,043.05** | 8,418 | Parent loses TX parent Medicaid ($196/mo + 5% FPL); below 100% FPL there is no PTC (coverage gap) |
| | 28,129 | 292.21 | 29,148 | §36B 133% step |
| | 32,676 | 34.81 | 32,866 | CHIP enrollment fee $0 → $35 above 151% FPL |
| | 34,908 | 315.19 | 35,500 | SNAP 165% |
| | 40,250 | 14.49 | 40,280 | CHIP fee $35 → $50 above 186% |
| | 84,600 | 3,365.52 | 88,790 | §36B 400% cap |
| Single parent (30), children 4 & 8 | **4,126** | **7,042.99** | 8,907 | Parent loses TX parent Medicaid ($230/mo + 5%); coverage gap |
| | 35,444 | 368.44 | 38,217 | §36B 133% step |
| | 41,253 | 34.87 | 41,515 | CHIP fee 151% |
| | 50,815 | 14.56 | 50,850 | CHIP fee 186% |
| | 106,600 | 5,922.45 | 115,020 | §36B 400% cap |
| Married couple (35, 35, one earner), children 4 & 8 | **5,070** | **15,167.39** | 15,532 | Both parents lose TX parent Medicaid ($285/mo + 5%); coverage gap |
| | 42,759 | 444.51 | 46,105 | §36B 133% step |
| | 49,830 | 34.75 | 49,968 | CHIP fee 151% |
| | 61,380 | 14.56 | 61,415 | CHIP fee 186% |
| | **128,600** | **11,855.56** | **144,828** | §36B 400% cap |

### Pennsylvania (expansion state; PIT 3.07% with Tax Forgiveness; SNAP BBCE at 200% FPL)

| Household | Cliff at $ | Loss $ | Break-even $ | Rule(s) responsible |
|---|---|---|---|---|
| Single, 40 | 6,500, 6,750, …, 8,750 (10 notches) | 18.95 … 25.97 each | +20 to +31 | PA Tax Forgiveness: each $250 step cuts forgiveness by 10 points (72 P.S. §7304) |
| | 22,024 | 796.25 | 23,891 | Medicaid expansion limit 138% → Marketplace contribution |
| | 31,320 | 287.37 | 31,776 | SNAP BBCE gross limit 200% (loses the $24 minimum benefit) |
| | 62,600 | 628.27 | 63,414 | §36B 400% cap |
| Single, 60 | same first 12 as above | | | |
| | **62,600** | **8,340.87** | **74,419** | §36B 400% cap |
| Single parent, child 4 | 16,000 … 18,250 (10 notches) | 48.44 … 55.37 | | PA Tax Forgiveness |
| | **29,863** | **1,088.62** | **34,164** | Parent loses expansion Medicaid at 138% |
| | 42,312 | 287.54 | 42,944 | SNAP 200% |
| | 45,011 | 779.55 | 46,765 | CHIP premium $0 → $65/child/mo at 208% |
| | 56,696 | 311.40 | 57,216 | CHIP premium $65 → $91 at 262% |
| | 62,323 | 155.23 | 62,525 | CHIP premium $91 → $104 at 288% |
| | 84,600 | 1,041.03 | 85,949 | §36B 400% cap |
| Single parent, children 4 & 8 | 25,500 … 27,750 (10 notches) | 77.84 … 84.77 | | PA Tax Forgiveness |
| | **37,701** | **1,380.90** | **49,808** | Parent loses Medicaid at 138% (the 8-year-old moves to free CHIP) |
| | 56,825 | 1,559.61 | 60,021 | CHIP premiums at 208% (2 children) |
| | 71,578 | 623.23 | 72,386 | CHIP 262% |
| | 78,681 | 311.23 | 79,085 | CHIP 288% |
| | 87,150 | 87.50 | 87,281 | Children leave subsidised CHIP (above 314% + 5) and move to Marketplace |
| | 106,600 | 2,221.93 | 109,904 | §36B 400% cap |
| Married couple (one earner), children 4 & 8 | 32,000 … 34,250 (10 notches) | 97.79 … 104.73 | | PA Tax Forgiveness |
| | **45,540** | **1,673.14** | **57,327** | Both parents lose Medicaid at 138% |
| | 68,640 | 1,559.38 | 71,155 | CHIP 208% |
| | 86,460 | 623.40 | 87,501 | CHIP 262% |
| | 95,040 | 311.42 | 95,575 | CHIP 288% |
| | **128,600** | **7,061.13** | **138,443** | §36B 400% cap |

The exact rational sizes are in `atlas_raw.txt` and in the `cliff_*` theorems.

### Headline findings

1. **Texas coverage-gap notch.** In Texas, a parent loses Medicaid at about $3,400–$5,100 a year, because the TP 08 dollar limits have been frozen since 2015. Below 100% FPL there is no premium tax credit. Under our "cost of covering everyone" convention, the family's health cost jumps by about **$7,000 per adult**: $15,167 for a one-earner couple with two children. A one-earner couple must then earn about **$10,500 more** ($15,532) to break even.

   If uninsurance is instead valued at $0, this notch disappears. That is a convention, not a theorem, so we flag it.
2. **The 400% FPL cliff returned in 2026 and dominates above $60k.**
   - A one-earner couple with two children in Texas loses **$11,856** at $128,600 and does not recover until **$144,828**.
   - A 60-year-old single adult in Texas loses **$10,609** at $62,600 and does not recover until **$77,127**.
3. **The Pennsylvania Medicaid-to-Marketplace transition is small but long-lasting.** The notch at 138% FPL is only $1,089–$1,673. But the household then sits in a stretch where phase-outs stack, so break-even takes **$4,300–$12,100** of extra earnings. For example, a single parent of two who earns $37,702 instead of $37,701 is worse off at every earnings level up to **$49,808**.
4. **The PA Tax Forgiveness schedule produces 10 small notches per household**, of $19–$105 each.
5. **No EMTR above 100% on any interval.** Every point where net resources fall is a single-dollar notch: no continuous phase-out stack exceeds 100%. This is proved by the completeness theorems, not sampled.

## Validation against PolicyEngine-US

We ran PolicyEngine-US locally, from a wheel installed on 2026-12-08, in Harris County TX and Philadelphia County PA, on 17 points (`validation/`).

| Component | Agreement | Notes |
|---|---|---|
| Federal income tax after all credits (incl. EITC, ACTC) | **17/17 exact** | |
| EITC | 17/17 exact | |
| CTC (total) | 17/17 exact | PE's `non_refundable_ctc` is reported before the tax-liability limit, so its split differs but the sum is the same |
| PA income tax (incl. forgiveness, WPTC) | **7/7 exact** | |
| Medicaid / CHIP eligibility, per person | **all 47 person-points agree** | |
| SNAP, January 2026 (FY2026 parameters) | **17/17 within $0.90/month** | The residual is SNAP rounding (7 CFR 273.10(e)(1)(ii) and (e)(2)(ii)(A)), which PE applies and our statute-level model does not |
| SNAP, calendar-year total | differs by 1–12% | PE applies FY2027 parameters for Oct–Dec 2026; we use FY2026 for all 12 months (simplification S5) |
| §36B credit (using PE's county SLCSP) | 5/13 nonzero points exact; others differ by $2–$19 | All differences are explained exactly by **Form 8962 practice**: PE truncates income/FPL to a whole percent before interpolating, while we follow the statute's linear scale (§36B(b)(3)(A)(i)). With truncation our formula reproduces PE to the cent at every nonzero point (`validation/pe_monthly.txt`). |
| Benchmark premium | differs | PE uses county SLCSPs (Harris $681.6/mo, Philadelphia $509.5/mo for a 40-year-old); we use KFF state averages ($661, $572) |

## Sensitivity to practice-layer readings (Python only, not proved; `sensitivity.txt`)

- **V1, Form 8962 truncation of FPL%.** Each whole-percent crossing between 133% and 400% raises the applicable percentage in a step, which adds about **167 micro-notches** per Marketplace household, each under $100. Every cliff of $100 or more stays at the same point, with a size within about $20 and a break-even point within about $160.
- **V2, SNAP rounding** (the 30% of net income rounded up to the next dollar, 7 CFR 273.10(e)(2)(ii)(A)(1)). Every crossing of a whole dollar costs $1/month ($12/yr), which adds **about 250–1,000 micro-notches** per household (251 for a TX single adult, 1,009 for a PA couple). Major cliffs change by less than $10.
- **V3, Texas applies the 100% net-income test to BBCE households** (one reading of TWH B-471). This adds two large cliffs:
  - single parent of two at **$39,795: −$1,423.92** (break-even $42,796);
  - one-earner couple with two children at **$44,595: −$2,279.51** (break-even $49,268).

  Which reading Texas actually applies is the most important open interpretive question for Texas.
- **V4, rent $0.** All cliffs of $100 or more are unchanged (`sensitivity.txt`).

## Assumptions (stated as hypotheses of every theorem: they are baked into `net`)

- **A1 Households.**
  - Single adult aged 40, and aged 60.
  - Head-of-household parent aged 30 with a child aged 4, or with children aged 4 and 8.
  - Married couple aged 35/35 filing jointly, with one earner and children aged 4 and 8.
  - All are US citizens with SSNs, not disabled, not pregnant, no other income, no assets above limits.
  - Children are qualifying children for the EITC and CTC.
- **A2 Earnings.** Wages only, whole dollars, steady over 12 months (monthly = annual/12). MAGI = AGI = household income = earnings.
- **A3 SNAP shelter.** Rent is $1,000/month and heating/cooling is billed separately, so the heating/cooling SUA applies (TX $445, PA $857). There are no dependent-care, child-support or medical deductions. The household meets work requirements, BBCE applies, and assets are under the limits.
- **A4 Take-up.** Every eligible member enrolls in Medicaid/CHIP, and every other member buys the benchmark silver plan. The §36B credit is reconciled at actual income, so there is no excess-APTC repayment. No offer of employer coverage. All credits are claimed. SNAP is taken up.
- **A5 Health-cost valuation.** Net resources subtract the cost of covering *every* member with benchmark-equivalent coverage:
  - Medicaid costs $0.
  - CHIP costs the state fee or premium.
  - Marketplace costs the benchmark premium minus the PTC.
  - If no subsidy is available (TX coverage gap, or above 400%), the full benchmark premium.
  - In PA above 314% FPL, the children take the cheaper of full-cost CHIP and the Marketplace.

  This undervalues Medicaid's lower cost-sharing and ignores the uninsured option.
- **A6 Benchmark premiums.** KFF 2026 state averages for a 40-year-old, scaled by the federal default age curve. Real premiums vary by county.
- **A7 Disregard.** The 5-point MAGI disregard is added to every Medicaid and CHIP *eligibility* limit. CHIP premium and fee tiers use the published % FPL without it.

## Simplifications (complete list)

1. **S1** Statute-level arithmetic with no rounding. This drops IRS tax tables and EITC tables ($50 bands), Form 8962 truncation, SNAP rounding, and PA's rounding to the cent. See V1 and V2 for the effect.
2. **S2** Earnings are whole dollars. The theorems quantify over integer e and the step e → e+1. A threshold at a non-integer value (for example 133% FPL = $20,814.50) is reported at the integer step that contains it.
3. **S3** Only these programs are modelled: federal income tax with EITC and CTC, employee FICA, PA PIT with forgiveness and WPTC, SNAP, Medicaid/CHIP, and §36B.
   - Left out: TANF, WIC, school meals, housing assistance, LIHEAP, CCDF and childcare subsidies, the CDCTC, Philadelphia and other local wage taxes, PA local EIT, Lifeline, the Saver's Credit, and cost-sharing reductions.
4. **S4** The 2026 poverty guidelines are used for Medicaid/CHIP all year, although TX switches on Apr 1 and PA on Mar 1.
5. **S5** FY2026 SNAP parameters are used all year; FY2027 parameters actually apply Oct–Dec 2026.
6. **S6** SNAP counts only the BBCE gross test, under the federal rule that categorically eligible households are exempt from the net test. Texas's handbook is ambiguous (see V3).
   - The $24 minimum benefit applies to 1–2 person households.
   - For households of 3+, a benefit of $0 or below means no benefit.
   - No initial-month proration.
7. **S7** The ABAWD time limit is ignored: the single adult is assumed compliant or exempt. Below about $6,960 a year, 80 hours a month at $7.25 is implausible.
8. **S8** Texas parent Medicaid uses the TP 08 dollar limits plus the 5-point disregard, read from a garbled HTML table header (flagged in SOURCES.md).
9. **S9** There are no Medicaid continuous-eligibility, CHIP 12-month continuous-enrollment or transitional-Medicaid rules, and no TMA after earnings rise. TMA in particular would delay the TX and PA Medicaid notches for up to 12 months. Our results are therefore **steady-state annual** comparisons.
10. **S10** Benchmark premiums are state averages (A6). Age curve factors are from the CMS default curve, which has not changed since 2018.
11. **S11** The Working Pennsylvanians Tax Credit is assumed to continue for tax year 2026.
12. **S12** The completeness theorems use `native_decide`, so they trust the Lean compiler. The per-cliff sizes and Milestone 1 are kernel-checked with `decide +kernel`. A kernel-only completeness proof would take about 7 CPU-hours at the measured 17 ms per point.

## Reproduce

```
cd formal
lake build Formal.CliffAtlas.Model            # builds only this module (mathlib not imported)
lake env lean Formal/CliffAtlas/KFF.lean      # ~5 s
lake env lean Formal/CliffAtlas/Atlas.lean    # ~2.5 min, 1 core
```

Files in `lean-frontiers/cliff-atlas/`:
- `model.py` is the Python mirror; it agrees with Lean at the sample points.
- `tools/gen_atlas.py` regenerates `Atlas.lean` from Lean's own evaluation (`atlas_raw.txt`).
- `tools/sensitivity.py` runs the variants.
- `validation/` holds the PolicyEngine harness. It needs `policyengine-us` installed in a separate venv, currently in `/tmp/pe/venv`, about 540 MB.
