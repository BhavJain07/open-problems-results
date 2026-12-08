# Status / prior-art check: exact certificates for thermochemical-table inconsistencies

Date: 2026-12-08. Searches were web searches plus the NIST-JANAF site itself. They were not exhaustive.

## What exists

- **Active Thermochemical Tables (ATcT; Ruscic et al., Argonne).** ATcT builds a thermochemical network from experimental and theoretical determinations: 3350+ species and about 35,000 determinations (Faraday Discuss. 256, 2025, doi:10.1039/D4FD00110A). Its iterative *statistical* analysis ranks "offenders", meaning determinations whose stated error bars are too optimistic, and either widens their uncertainties or removes them. Overview: Ruscic et al., J. Phys. Chem. A 108 (2004) 9979 and J. Phys.: Conf. Ser. 16 (2005) 561. This is the closest prior art for *cross-determination* (Hess-law network) consistency. It is statistical (weighted least squares plus a "worst offender" heuristic), not certificate-based, and it works on the raw determinations, not on the published compiled tables.
- **NIST-JANAF.** The site (janaf.nist.gov) calls itself a "historic archive" of the printed 4th edition (Chase 1998, J. Phys. Chem. Ref. Data Monograph 9). It points users to ATcT for current values. The 4th edition says it "contains numerous corrections to errors (both typographical and numerical)" that arose in the 3rd edition. I found **no public errata list** for the 4th edition or for the online text/HTML renditions. The JANAF supplements (1974, 1978) note that changes of convention can leave "minor internal inconsistencies".
- **Single-row self-consistency tools.** The CHNOSZ R package (`check.GHS`, `check.EOS`) tests G against H − TS at 25 °C for the OBIGT aqueous database, using a float tolerance (default 100 cal/mol). CHEMThermo (Galway) compares two CHEMKIN/NASA-polynomial databases. NIST TDE applies thermodynamic consistency tests to *raw experimental* data (for example VLE, Herington). None of these checks published tables against their defining identities across all columns, all temperatures and the cross-table formation identities. None reasons about the *printed rounding* exactly.
- **Error-cancelling balanced reactions** (NTU group, Ti species) flag inconsistent reference ΔfH values by iterative exclusion. This is statistical, not certified.
- **Proof assistants and chemistry data.** I found nothing applying Lean, Coq or Isabelle to thermochemical tables, and no work that uses Farkas certificates on thermochemical data. The Josephson lab's Lean work formalises textbook laws, not data audits.

## How this project differs

1. **Exact certificates, not statistics.** An inconsistency is reported only when *no* assignment of true values inside the printed rounding intervals satisfies the defining identity or identities. The witness is a rational Farkas multiplier vector, checked in exact arithmetic (Python `fractions`) and again by the Lean 4 kernel.
2. **We audit the published intervals at face value.** "Published interval" means the rounding interval of each printed digit string, plus, where relevant, conservative ranges for the physical constants (R, ln 10). So a finding is never "outside 2σ". It is an arithmetic contradiction in the published numbers.
3. **We audit the compiled table, not the raw measurements.** ATcT asks which measurement is wrong. We ask whether the published table is consistent with itself and with its own reference-element tables. These questions are complementary. Our findings are things ATcT's network analysis would not see: transcription errors, sign losses, and stale reference data inside a compiled table.

## Novelty risk

Low for the "certified audit of JANAF's own identities" framing. Note that the NIST online text and HTML renditions are known to be transcriptions of a scanned printed book (the PDFs on janaf.nist.gov are page images). Some transcription errors may be known informally to heavy users, for example the Cantera and NASA-CEA communities. I found no list of them.
