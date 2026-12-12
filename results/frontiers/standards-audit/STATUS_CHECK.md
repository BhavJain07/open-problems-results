# Status / prior-art check: machine-checked audit of public engineering standards

Date: 2026-12-11. Searches were web searches plus the publishers' own pages. They were not exhaustive.

## Candidate documents and access

| Document | Access | Text layer | Known errata |
|---|---|---|---|
| MIL-HDBK-217F + Notice 1 (1992) + Notice 2 (1995), *Reliability Prediction of Electronic Equipment* | assist.dla.mil quicksearch and navsea.navy.mil **reject automated requests** (WAF "Request Rejected" and HTTP 403). The document is Distribution Statement A (public release). Copies used: university mirror (dinfo.unifi.it) of the base document and both notices. | Scanned, poor OCR. All checks were transcribed by eye from page images. | Notice 1 was itself a typo-correction notice. Notice 2 replaced sections 9–17. No errata list after Notice 2. The handbook has been frozen since 1995. |
| MIL-HDBK-5 / MMPDS | MMPDS is sold by Battelle. MIL-HDBK-5J (2003) mirrors exist, but the data are allowables, not formula-generated tables. | — | Not pursued. Low ratio of checkable formulas to data. |
| MIL-STD-1472H | assist.dla.mil (blocked to scripts) | — | Not pursued. Anthropometric tables are survey data, not formula output. |
| U.S. Standard Atmosphere 1976 (NOAA-S/T 76-1562, NASA-TM-X-74335) | NASA NTRS 19770009539 (downloaded). The DTIC copy returns 403. | Scanned. The text layer is unusable for tables. Audited via tesseract and by eye (separate workstream, `ussa1976/`). | NTRS appended a reader letter (Y. Gursel) to the PDF: R* is off by 10⁶ in Table 2, r0 by 10³, S is 110 not 110.4, σ is off by 10⁹, and the Table III kt column is 10³ too small. PDAS (Carmichael) and the Python packages `ambiance` and `fluids` reproduce the 0–86 km tables. |
| NIST SP 811 (2008), Appendix B conversion factors | nvlpubs.nist.gov (digital PDF) and the NIST web edition (updated 2025-08-18) | Born-digital. Bold (= exact) recoverable from font data. | A 1991-edition errata sheet exists (typos such as "tor"→"torr"). **No errata list for the 2008 edition or the web edition was found.** |
| NIST Handbook 44 (2026), Appendix C (and the identical HB 133 (2027) Appendix E) | nist.gov (PDF and Word) | Word source. Table structure and underlines (= exact) are recoverable. | NIST publishes yearly "Amendments/Editorial changes" lists. The 2026 list concerns new SI prefixes (ronna, quetta, ronto, quecto). No list mentions the entries below. |
| FAA AC 25-series, NASA-STD-5001/5002/7001 | faa.gov / standards.nasa.gov | — | Not pursued in this round (time). NASA-STD-5001 factor-of-safety tables are short and policy-like, not generated. |

## Prior audits

- **MIL-HDBK-217F.** Critiques are of the *method*: Pecht & Nash, Proc. IEEE 1994; Jais et al. 2013; Aerospace Corp. ATR-2024-02067; VITA "Revamping MIL-HDBK-217". Practitioner notes concern πQ for commercial microcircuits and πE overrides for plastic parts (NAVSEA). **I found no published arithmetic audit of the handbook's π-factor tables against its own formulas**, and no mention that the PIN-diode π_R formula goes negative.
- **SP 811.** Many third-party converters copy Appendix B. I found no report of the B.9 "thermal resistivity, Btu_th" exponent typo (E+04 for E+00), searching both the PDF and the web edition. The 15 °C calorie: most sources (CIPM 1950, IUPAC Gold Book, ISO 80000-5) give 4.1855 J. SP 811 (since its ANSI/IEEE 268 / Mechtly NASA SP-7012 lineage) gives 4.185 80 J. I found no published note of the difference.
- **HB 44 / HB 133 Appendix C/E.** Third-party converters give the water ton as 269.012 78 U.S. gal (= 224 imperial gal), not 270.91. **I found no report of the HB 44 entries 270.91, "6 451 6 cm²", or "0.569 661 5".**
- **US Standard Atmosphere 1976.** See `ussa1976/NOTES.md`. The constants errata are known (NTRS reader letter).
- **Proof assistants.** I found no use of Lean, Coq or Isabelle on conversion tables or reliability handbooks. Units-of-measure type systems exist (F# units of measure, Haskell `dimensional`, Lean `SciLean` / physlib units). They are used for software, not for auditing published tables.

## Selection (best ratio of importance to the chance of new, checkable errors)

1. **NIST SP 811 Appendix B.** Federal reference for conversion factors. Born-digital, so every row can be checked exactly and dimensionally.
2. **NIST HB 44 Appendix C** (legally adopted by U.S. states for weights and measures; shared with HB 133). Exact definitions, Word source with exactness markup. Added after the first two targets turned up few errors in a frozen document.
3. **MIL-HDBK-217F Notice 2.** The defense reliability handbook named in the brief. It is formula-generated, so it is fully checkable, but scanned. Audited by eye-transcription.
4. **US Standard Atmosphere 1976.** Tables against equations. Separate OCR workstream.
