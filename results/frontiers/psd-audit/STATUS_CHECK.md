# Novelty check: PSD audit of regulatory correlation matrices (2026-12-12)

**The question.** Is it already known that the *base* (medium-scenario) Basel FRTB GIRR delta tenor-correlation matrix (MAR21.46) is not positive semidefinite? And what is known about the other prescribed matrices?

**Method.**
- A research agent ran about 40 web searches and full-text greps of every machine-readable BCBS comment letter for d265, d305 and d436 (114 letters), the BCBS standards, the FAQ documents, EBA material, RiskTrace and Reshko.
- I added follow-up searches on Zhan 2021, the Solvency II nat-cat matrices and the FRTB vega kernel.
- Saved copies are in `sources/novelty/`.
- "Not found" means not found in what we could reach. It is not proof of absence.

## Verdict

| Claim | Status |
|---|---|
| Base GIRR delta tenor matrix (θ=3%, 40% floor) is not PSD (λmin = −0.165) | **Not found in any accessible source. One possible exception: Zhan (2021), SSRN 3934013, see below. It must be read before claiming priority.** |
| A plain 3-tenor butterfly (6m/3y/15y, WS = (−1,2,−1)) gets K_b = 0 in the base scenario | Not found |
| The cause is the unfloored kernel exp(−θ\|ΔT\|/min), which is indefinite for every θ ∈ (0, 0.139] (Lean: (0, 1/29]); the 40% floor plays no role | Not found. No triangle-inequality or "valid correlation function" analysis of the GIRR form was found. One informal course page (RiskHub) asserts the opposite: "a well-behaved function of distance produces a consistent matrix automatically". |
| GIRR high and low scenario matrices are not PSD (−0.361, −0.038); one integer witness is negative in all three | Not found for GIRR. That scenario transforms *can* break PSD is known in general: Reshko 2018 (BCBS d436 comment), RiskTrace 2026 (synthetic 3×3), ABA/AFMA 2014. |
| Vega option-maturity kernel (α = 1%, MAR21.93/94) is not PSD, so every vega bucket in every risk class is indefinite (medium −0.018, low −0.040; GIRR vega 25×25: −0.088 / −0.182 / −0.171) | Not found |
| CSR non-securitisation inter-bucket γ (BIS scope) is not PSD in the base scenario (−0.220); equity γ is not PSD in the high scenario (−0.231) | **Already stated informally.** GitHub `shreejitverma/The-Quant-Prep` PR #31 (merged 2026-10-16) says "the CSR non-securitisation matrix fails in the medium and high scenarios and the equity matrix in the high scenario". This is a code comment with no analysis. |
| With one risk factor per bucket, the MAR21.4(5)(b) "alternative S_b" fallback cannot repair a negative across-bucket sum, and the rule text then has no defined value | Not found |
| The high-scenario 100% cap breaks PSD in CSR, CTP, non-CTP, equity and commodity buckets (e.g. CSR index bucket −0.324, non-CTP −0.199) | The mechanism is noted generically in RiskTrace Remark 35 (3×3 toy). No concrete FRTB bucket was found. |
| ISDA SIMM v2.9 (and v2.8) matrices are all PSD (IR tenor λmin +0.0016) | No published check found. RiskTrace lists it as open. |
| Solvency II module matrices are PSD | Known: Milhaud, Poncelet & Saillard, *Risks* 6(2):36 (2018); RiskTrace Lemma 88. |
| Solvency II nat-cat **region** matrices are not PSD: windstorm 23×23 (−0.018), flood 14×14 (−0.095), flood 21×21 from 2027 (−0.120). So are 58 of 68 **zone** matrices (worst: Poland hail 99×99, −13.7) | Not found. RiskTrace Lemma 88 says the catastrophe quadratic forms are PSD, which seems to refer to the peril-level aggregation and not to these matrices. |
| ICS market matrix non-PSD | The 2016 ICS v1.0 market matrix was reported as having two negative eigenvalues by the Canadian Institute of Actuaries (IAIS comment file 161104, Q215). The **adopted Dec 2024** effective 6×6 matrices are PSD. Only the printed 7×7 (with both NDSR-up and NDSR-down rows) is not, and only one of those rows is ever nonzero. |
| Bermuda BSCR long-term Table E (8×8) not PSD (−0.168) | Not found. |

## Sources (most relevant first)

1. **J. Zhan, "Model Risk of FRTB Standardized Approach: I. Sensitivity Based Method"**, SSRN 3934013 (dated 2021-07-04, posted ~Nov 2021).
   - Abstract (from search snippets): "a risky portfolio with zero FRTB delta risk measure due to non Positive Semi-Definite (PSD) correlation matrix assigned for aggregation … an obvious capital arbitrage opportunity which may need attention to address."
   - **Full text not accessible** (SSRN 403 to automated fetch; no other copy found).
   - Assessment: "zero delta risk measure" fits the within-bucket floor max(0,·) in K_b. In our audit, the GIRR tenor matrix is the *only* base-scenario within-bucket delta matrix that is indefinite (the CSR γ failure is across buckets, where there is no zero floor). So there is a substantial chance that Zhan already exhibits the base GIRR matrix as non-PSD with a zero-capital portfolio.
   - **Treat the core GIRR observation as possibly anticipated until the paper is read by hand.** Even if it is, these are not in his abstract: the Lean certificate, the 3-tenor mechanism and its θ-range, the vega kernel, the across-bucket fallback gap, and the cross-framework audit.
2. **M. Reshko**, comment on BCBS d436 (Mar 2018), https://www.bis.org/2026-07/michaelreshko.pdf.
   - "The approach proposed … to generate correlation parameters for the three scenarios … fails to ensure that the resulting correlation matrices are positive-semidefinite."
   - It explicitly *assumes* the base matrices "are positive semi-definite by construction", which the GIRR result contradicts.
   - Its proposed convex-combination repair would therefore not fix GIRR.
3. **RiskTrace**, Sui & Tang, arXiv 2609.32238 (v2 2026-12-01).
   - Synthetic 3×3 example where min(1.25R, 1) is indefinite (Remark 35).
   - Open Problem 1 asks to settle PSD "for all published high- and low-scenario correlation matrices of ISDA SIMM v2.9 and later and of FRTB-SA". It treats the MAR21 tables as unformalised and the medium matrices as unproblematic.
4. **ABA/AFMA comment on BCBS d265** (31 Jan 2014): picking correlations from two matrices "may lead to an illegal correlation matrix (not positive semi-definite)". This concerns the 2013 sign-dependent design.
5. **ISDA letter of 31 Jul 2014 on SBA negative variance** (QIS).
   - Inaccessible (403). From snippets: it says a valid K_b "requires that the two correlation matrices … meet the conditions for positive semi-definiteness", and that a signed K_b fixes the across-bucket problem "as long as the underlying correlation matrix … is positive semi-definite".
   - No specific matrix is named as failing.
6. **Hong Xu**, LinkedIn (2017-10-22): "in many cases, FRTB's 'correlation' matrix is not PSD". A general claim with no specific matrix.
7. **GitHub The-Quant-Prep PR #31** (2026-10-16): the CSR NS γ (medium and high) and equity γ (high) claims above. It does not check the GIRR intra-bucket matrix.
8. **BCBS texts** (d265, d305, d352, d436, d457, the FAQs, MAR21 as of 2026-03-23): no occurrence of "semi-definite", "positive definite", "eigen" or "PSD". The only treatment is the zero floor in K_b, and in d305 the bracketed sentence "[In instances where the number under the square root is negative, it should be floored at 0.]"
9. **Milhaud, Poncelet & Saillard** (2018), *Risks* 6(2):36: Solvency II module matrices are PSD.
10. **Canadian Institute of Actuaries**, ICS v1.0 consultation comment (2016), Q215: "The 6x6 matrix excluding assets concentration is not a correlation matrix since it has two negative eigenvalues".
11. **Fed Global Market Shock documentation**, fn. 54: "this method does not guarantee that Σ is positive definite. In practice, the Board does not encounter issues…" This is an estimated matrix, not a prescribed one.
12. **Solvency II Annex XVIII C(3)(d)**, DR 2015/35: requires Σ Corr(i,j)·x_i·x_j ≥ 0 for every assignment of reals. This is a PSD requirement on *undertaking-chosen* integration matrices, not on the standard-formula tables.

## Searches that returned nothing relevant

- "FRTB correlation matrix not positive semidefinite"; "GIRR correlation PSD"; "GIRR correlation matrix eigenvalue negative"; "FRTB negative eigenvalue"; "sensitivities based method negative variance"; "FRTB nearest correlation matrix (Higham)"; "FRTB correlation scenarios positive definite"; "40% floor correlation GIRR"; "max(exp(-θ…), 40%)"
- Triangle-inequality and angle queries for tenor correlations; "valid correlation function relative tenor distance"; "FRTB butterfly negative variance"; "FRTB vega correlation option maturity positive semidefinite"
- "SIMM correlation not PSD"; "Solvency II natural catastrophe region correlation not positive semi-definite"; "NAIC RBC covariance PSD"; EBA Q&A on 325ae/325af/325ay
- Risk.net (paywalled; only "Crowd trouble" on basis risk surfaced); Chinese and French queries

## Not accessible

- SSRN (Zhan; Schulze 3265320 not tried)
- ISDA site (2014 letter; SIMM 2016 principles document via fetch)
- Risk.net full text
- 17 scanned comment letters that could not be text-searched (listed in the agent log: HSBC, Nomura, Goldman Sachs, Credit Suisse, Barclays, UBS, RBS, DBS, …)
- EBA DP/2017/04 responses

## Recommendation before any public claim

1. Read Zhan (2021) in full by hand.
2. Spot-check the scanned d436 letters from HSBC and Nomura.
3. Phrase the GIRR result as "we give a short, machine-checked certificate and the mechanism". Do not phrase it as "first to observe" unless step 1 clears it.
