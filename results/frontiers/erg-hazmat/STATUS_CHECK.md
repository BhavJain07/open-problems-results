# STATUS_CHECK: prior work on the internal and regulatory consistency of ERG2024

Checked 2026-12-12 by web search (including the last 30 days), by reading the official
correction/change pages, and by reading the primary documents listed below. "Not found" does
not prove that nothing exists. Paywalled journals and Google Scholar were not searched
systematically. PHMSA's own web server (phmsa.dot.gov) refuses automated requests (HTTP 403,
Akamai), so PHMSA pages were seen only through search-engine snippets and through mirrors on
other U.S./Canadian government servers.

## Conclusion

I found **no published cross-check** of ERG2024 that does any of the following:

- reconciles its yellow, blue and green sections mechanically;
- compares its highlighting with the PIH entries of 49 CFR 172.101 or the TIH entries
  (special provision 23) of the Canadian TDG Schedule 1;
- tests the metric/imperial pairs of Tables 1 and 3;
- compares the English, French and Spanish editions value by value.

Nor did I find any errata for ERG2024: CANUTEC's corrections page says "There are currently no
corrections listed for the ERG2024".

Two of the findings in RESULT.md are, as far as I can tell, not reported anywhere:

- the Spanish GRE2024 Table 3 is the ERG2020 table;
- four UN1079 cells of Table 3 are internally inconsistent.

Everything else is either a heuristic flag or a small editorial point. Several of the
"discrepancies" are deliberate trilateral or methodological choices. RESULT.md says so for
each one.

## 1. Official corrections and change lists

- **CANUTEC, "Corrections to the Emergency Response Guidebook"**
  (tc.canada.ca/en/dangerous-goods/canutec/emergency-response-guidebook/corrections):
  - ERG2024: "There are currently no corrections listed for the ERG2024."
  - Earlier editions do have corrections. ERG2020 (French p.20, two hazard identification
    numbers). ERG2016:
    - English p.296: the UN1051 Table 1 large-spill day distance should be 1.1 km, not 3.7 km;
    - p.13: the guide number for a tube trailer;
    - Spanish p.13: a pressure value;
    - Spanish p.383: a compatibility-group letter.

  This shows that Table 1 value errors and language-specific errors have happened before, and
  that the agencies correct them when told.
- **PHMSA "ERG2024 Summary of Changes"** (PHH50-0207-0224; copy obtained from the DOT National
  Transportation Library, ROSAP dot:74109 DS2). For the green section:
  - Table 1: chemical warfare agents moved out, "Revised the distances", "No new entries
    resulting from new UN numbers".
  - Table 3: "Revised distances."

  The Spanish "Resumen de Cambios" (seen only via search snippet) says the same: Table 3
  distances were revised. This matters for Finding 1, because the Spanish Table 3 was **not**
  revised.
- **PHMSA ERG page.** Not reachable (403). Search snippets show no errata notice. PHMSA has
  published "ERG 2020 Data Files". I could not check whether an ERG2024 data file exists.
- **PHMSA 2024 ERG HMEP Grants Conference slides.** Snippet only: an agenda item "Editorial
  corrections", with no details.

## 2. Methodology literature

- **Argonne National Laboratory, ANL/SSS-25/11 (OSTI 2569588, June 2025)**, "Development of
  the Table of Initial Isolation and Protective Action Distances for the 2024 ERG". I
  downloaded and read the relevant parts.
  - PADs are 90th-percentile distances, "rounded up to the nearest 0.1 mi (100 ft for Initial
    Isolation Zones)". This is the rounding convention used in our tests.
  - Appendix B reproduces Table 3 as images, and they contain **the same four inconsistent
    UN1079 cells** as the guidebook (rendered and checked: Table B.6). So the inconsistency is
    in the source table, not only in the typesetting.
  - The report does not discuss unit conversion or the Spanish edition.
- Earlier Argonne reports (ERG2000/2016/2020) and the NTSB 1985 letter (Murdock, IL) concern
  model adequacy, not internal consistency.

## 3. Software and data projects

- I found no GitHub or other open project that parses the ERG2024 PDF and cross-checks it
  against the CFR or TDG.
- Several sites republish ERG content:
  - NOAA CAMEO Chemicals (UN/NA datasheets with ERG2024 Table 1/3 rows; Spanish guide PDFs);
  - environmentalchemistry.com;
  - an Esri community web tool built on Table 1;
  - D4H's "HAZMAT ERG 2024 extension pack".

  None reports discrepancies. CAMEO/WISER are consumers of the ERG data, not audits.
- Mobile ERG apps: not inspected.

## 4. Searches with no relevant hits (2026-12-12)

- "ERG 2024 errata", "ERG2024 correction known issue", "ERG2028";
- "GRE2024 tabla 3 fe de erratas";
- "Emergency Response Guidebook 2024 error discrepancy table 3 sulfur dioxide miles";
- "github ERG 2024 parser Table 1 json";
- "NTSB Emergency Response Guidebook accuracy critique";
- "GRE2024 Table 3 differences English edition".

None of these found anything about the findings below. Nothing relevant appeared in the last
30 days.

## 5. Source files used (hashes in RESULT.md)

- **English ERG2024.** Transport Canada PDF and the DOT NTL (ROSAP dot:74109 DS1) PDF, which
  are byte-identical (SHA-256 180eb92e…). PHMSA's own "ERG2024-Eng-Web-a.pdf" (April 2024) could
  not be fetched (403). It may be a slightly different build: its archived size is 9.6–10.2 MB,
  against 11.6 MB for the TC/NTL copy. **This is the main limitation of the novelty and
  correctness claims.** A finding below could already be fixed in that file.
- **French GMU2024 and Spanish GRE2024.** Transport Canada PDFs. I did not find a separate
  SICT (Mexico) copy online, and PHMSA's Spanish copy was not reachable.
- **ERG2020 (for edition comparison).** Copy on the U.S. National Interagency Fire Center
  server (gacc.nifc.gov), 396 pages.
- **49 CFR 172.101 / 172.102.** eCFR API, point-in-time 2026-12-10 and 2024-03-01.
- **TDG Regulations SOR/2001-286.** Justice Canada XML (GitHub mirror justicecanada/laws-lois-xml;
  the laws-lois.justice.gc.ca XML endpoint returned 403). Current to 2026-07-21.
- **Mexican NOM lists.** Not checked: no easily accessible machine-readable NOM-002-SCT list
  was found.

## 6. Honest novelty assessment

- **Most likely new.** Finding 1 (the Spanish Table 3 is the ERG2020 table) and Finding 2 (the
  four UN1079 Table 3 cells cannot come from a single distance under any rounding). Finding 2
  is also present in Argonne's own report, so the error is upstream of typesetting.
- **New as stated, but probably known to the editors as policy:**
  - the five CFR PIH entries and the TDG TIH entry UN3550 that are not highlighted;
  - the five SP 387 entries without a P suffix.
- **Minor and editorial:**
  - 200 m printed as 700 ft once;
  - 100 m printed as 330 ft or 300 ft, and 50 m as 150 ft or 160 ft;
  - the "11.0+ km (7.0+ mi)" cap;
  - an HCl container reversal of 0.1 km;
  - the eCFR typo "8.6.1".
- **Negative results** are worth recording. The yellow, blue, green, Table 1 and Table 2
  sections agree exactly, in all three languages. Table 1 is numerically identical across the
  three languages.
