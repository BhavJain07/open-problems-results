# Novelty / status check (2026-12-12)

Question: does the government's own Social Security benefit machinery (software, operating manual, published
tables) compute the Primary Insurance Amount (PIA) and its parameters exactly as 42 U.S.C. 415 says?

## What already exists

| Source | What it does | Overlap with this project |
|---|---|---|
| SSA OIG audit A-07-18-50674 (incorrect OASDI benefit computations) | Samples *case* errors (manual processing, wrong inputs); estimates ~73,000 avoidable overpayments, >$368M | Case-processing errors, not formula/rounding semantics. No statute model. |
| SSA OIG WINDEX audits (widow(er) indexing skipped in manual cases; ~$50M) | Missed computation *path* in manual processing | Different layer (human workflow). |
| SSA OIG A-09-14-34103, A-02-17-50140, etc. | Recomputation / PIA-code issues on the Master Beneficiary Record | Data/workflow, not the formula. |
| paymentaccuracy.gov (SSA) | Computation errors averaging ~$392M OASI overpayments and ~$970M underpayments a year | Aggregate improper-payment accounting; no line-by-line statute check. |
| GAO HRD-88-10 and similar | Payment-accuracy *measurement* | Not formula semantics. |
| SSA OACT ANYPIA / Detailed Calculator (C++ source, public domain) | The official reimplementation | It is the object to test. ssa.gov returns HTTP 403 to automated clients, so it could not be downloaded here (see "Access" below). Per SSA's own description page (seen in a search result, not fetched) the calculator does not include the Social Security Fairness Act. |
| bslabs/anypiamac (GitHub) | Third-party Mac port of the 2015.1 ANYPIA source | Not official. Not downloaded (task rule: official materials only). |
| ssa.tools (Gregable/social-security-tools, MIT), Open Social Security (Mike Piper) | Community calculators. Open Social Security starts from the PIA. ssa.tools computes the PIA from an earnings record. | Floating-point JavaScript reimplementations; no machine-checked statute model, no audit of SSA's tables. |
| Catala (Merigoux et al.) | DSL for law; found bugs in French family-benefit software and in a model of US IRC section 121 | No US Social Security / PIA formalisation found (search 2026-12-12). |
| CRS reports (e.g. 94-803 EPW) | Explain the COLA computation, *including* the step that rounds the quarterly CPI average to one decimal | They describe the rounding as practice. No source found that compares it with the statute's "arithmetical mean" (415(i)(1)(G)) or counts the years where it changed the COLA. |

Searches run: SSA OIG and GAO computation-error audits; "formal verification" and Catala combined with Social Security;
open-source PIA calculators; "404.275 rounding arithmetical mean COLA"; "1998 COLA 1.3 percent rounding". None of them found:
(a) a machine-checked model of the PIA statute; (b) a systematic arithmetic audit of OACT/POMS/CFR/Federal Register
tables; (c) the observation that the regulatory rounding of the quarterly CPI mean (20 CFR 404.275(a)) changed the
statutory COLA in 1977, 1985, 1990, 1998 and 1999.

## Our angle
1. An exact-rational statute model (Python `fractions`, plus Lean 4 `decide`/`norm_num` certificates).
2. Differential testing of every official artefact we could get without special access: 35 Federal Register
   annual-determination notices (1995-2026), POMS RS 006xx charts (AIME-to-PIA chart, family-maximum chart, 46
   indexing-factor charts, special-minimum tables 1979-2026, reduction-percentage chart), the CFR Subpart C
   appendices and worked examples, and BLS CPI-W (1967=100 and 1982-84=100 bases) for 1973-2002.
3. A three-way comparison of the statute, the regulation and the operating manual, together with rounding-variant
   differential testing over generated earnings histories.

## Access notes
- www.ssa.gov (OACT tables, ANYPIA source, Detailed Calculator) answers HTTP 403 to non-browser clients. A
  web-archive copy was not used. ANYPIA differential testing is therefore **not done**: it needs a human to download
  `https://www.ssa.gov/oact/anypia/source.html` by hand.
- secure.ssa.gov (POMS), federalregister.gov, ecfr.gov, govinfo.gov and api.bls.gov were all reachable and were used.

Verdict: novel enough to proceed. The closest prior work (OIG audits) audits case handling, not formula semantics.
