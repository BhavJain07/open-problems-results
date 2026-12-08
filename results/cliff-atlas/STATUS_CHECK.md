# Prior-art status check: certified cliff atlas (checked 2026-12-08)

**[V]** = checked directly (GitHub API, file contents, or a fetched page). **[I]** = inferred or only partly checked.

## Bottom line

I found no work, in any formal system, that proves cliff theorems across federal tax, ACA §36B, SNAP and Medicaid/CHIP. I also found none that proves a *complete* list of cliffs over an earnings range.

The nearest prior art is Lexifina. It has Lean 4 theorems about **tax-only** cliffs (2025 law) and a computable Lean model of the **2026 §36B** credit. It has no SNAP, Medicaid or CHIP model and no theorem that crosses programs. Lexifina publishes new repos and commits daily, so it is the main race risk.

## 1. Lexifina

- **[lexifina/lean-us-law](https://github.com/lexifina/lean-us-law)** (created 2026-12-05, last commit 2026-12-08). A structural model of the USC, CFR and Constitution. Its theorems are about cross-references, numbering and drafting faults. Rules are `Norm` values that quote the text; none is a computable benefit or tax function. [V]
- **[lexifina/global-law](https://github.com/lexifina/global-law)** (last commit 2026-12-07). Its tax Lean code in `lean-proofs/tax/` is marked as superseded by `lean-tax-models`. [V]
- **[lexifina/lean-tax-models](https://github.com/lexifina/lean-tax-models)** (created 2026-11-26, last commit 2026-12-06).
  - The US model has `EarnedIncome`, `ChildTaxCredit` and `PremiumTaxCredit` files. [V]
  - `UsGlobal/Y2026/Pit/TaxCode/Individual/D/PremiumTaxCredit.lean` defines `ptc2026`, with the Rev. Proc. 2025-25 table, the 400% cap and the 2025 poverty guidelines. It also defines `excessAptcTax2026` (the §71305 repayment cap is removed). [V]
  - Its **"Properties: 2026" section is empty**, so no 2026 PTC cliff theorem is published. [V]
- **Tax-only cliff theorems for 2025 law**, in `global-law/lean-proofs/tax/archive/us-tax/USTax/Cliffs.lean`, proved by `decide`: [V]
  - the EITC investment-income cliff (`investment_cliff_8045`);
  - the Saver's Credit tier cliff;
  - marriage penalties.
  - It has no completeness theorem over earnings and no benefit programs.
- **Searches across the Lexifina org** for SNAP, Medicaid, CHIP and 7 USC 2014 found only statute markdown in `lexifina/united-states-law`. [V]
- **Blog posts:**
  - [Formalizing the US tax code](https://lexifina.com/blog/formalizing-the-us-tax-code) (10 Nov 2026) covers tax year 2025 and gives cliff examples only for EITC and the Saver's Credit. It has no §36B, SNAP or Medicaid. [V]
  - [Logical errors in US law](https://lexifina.com/blog/logical-errors-in-us-law) (5 Dec 2026) is about drafting faults only. [V]

**Conclusion.** As of today, Lexifina still models no SNAP, Medicaid or CHIP benefit, and has no ACA *cliff* theorem. It does have a computable 2026 §36B, which we cite as the nearest prior work.

## 2. PolicyEngine-US

- **Repo:** [PolicyEngine/policyengine-us](https://github.com/PolicyEngine/policyengine-us) (last commit 2026-12-08). [V]
- **Coverage:** it models SNAP, Medicaid (PA expansion; TX none), CHIP with premiums, and the ACA PTC. [V]
- **Cliff variables:** `variables/household/cliff.py` defines `cliff_gap` and `is_on_cliff`. These are a **single finite difference at a $1,000 step**: a numerical check at one point, not an enumeration, and with no proof. [V]
- **Public API:** `api.policyengine.org` returned HTTP 403 to plain requests from here. [V] We therefore installed `policyengine-us` locally (in a temporary venv, about 540 MB) for validation; see `validation/`.
- **Formal verification:** none. It is Python/OpenFisca with YAML tests. [V]

## 3. Atlanta Fed: Policy Rules Database (PRD) and CLIFF tools

- **[Research-Division/policy-rules-database](https://github.com/Research-Division/policy-rules-database)** (GPL-3.0, last commit 2026-11-17). [V]
  - It is R code covering SNAP, Medicaid, ACA, EITC, CTC, federal and state income tax, FICA, SSI, WIC, Section 8, Head Start, TANF and CCDF.
  - Rules are carried forward from the last year with data (`forwardFillRuleYear`).
  - The next FPL, ACA and SNAP update is planned for January 2027.
  - It has no formal verification.
- **[CLIFF tools](https://www.atlantafed.org/economic-mobility-and-resilience/advancing-careers-for-low-income-families/cliff-tool)** (Snapshot, Dashboard, Planner) are simulation dashboards; five states adopted calculators based on them ([Aug 2026](https://www.atlantafed.org/research-and-data/publications/workforce-currents/2026/08/04/from-barrier-to-bridge-approaches-to-address-benefits-cliffs)). They give no proofs and sample on grids. [I]

## 4. Catala

- **[CatalaLang/catala-examples](https://github.com/CatalaLang/catala-examples)** (last commit 2026-11-26). Its `us_tax_code/` holds only §121 and §132. The rest is French benefits and tax, Polish tax and NSW. There is no US benefit program and no cross-program proof. [V]
- A third-party Catala SNAP module seems to exist (Nava, `lockpicks-xlator-plugin`). It is executable rules, not proofs. [I]

## 5. Other formal work

- **Merigoux (2019).** Used Z3 on a French tax and benefit model and found effective marginal rates above 100% as SMT witnesses ([blog](https://blog.merigoux.ovh/en/2019/12/20/taxes-formal-proofs.html)). This is the closest conceptual precedent, but it covers France only and gives no complete list of cliffs. [I]
- **GitHub and web searches** for "benefit cliff" together with Lean, Coq, Isabelle, SMT or Z3 found only calculators. Examples: VERSO-UVM/benefits-cliff, maryland-benefits-cliff, PolicyEngine/missouri-transitional-benefits, getpapi/cliffcheck. [V]
