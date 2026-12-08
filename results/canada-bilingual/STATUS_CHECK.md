# STATUS_CHECK: prior art on automated EN/FR divergence detection in Canadian federal law

Checked 2026-12-08 by web search (secondary-agent survey plus spot checks). "Not found" does not
prove that nothing exists: internal Justice Canada tooling, for example inside LIMS, cannot be
ruled out.

## Conclusion

I found **no published, systematic, automated audit of English vs French divergences across
Canadian federal statutes and regulations**. The search covered academic work, Justice Canada,
companies and hobbyists. The work that does exist falls into five groups:

- manual jurilinguistic review at drafting time, with after-the-fact fixes (MSLA bills and
  s. 27(c) corrections);
- parallel corpora built for machine translation;
- one tool-assisted corpus study of **Quebec** (provincial) statutes;
- conceptual papers on contradiction detection;
- monolingual formal-flag projects (Lexifina) that have not been run on Canada.

## Details

### Academic / computational
- **Cadlaws** (Solé-Mauri, Sánchez-Gijón, Oliver, *Mutatis Mutandis* 14(2), 2021). This is an
  EN-FR parallel corpus of co-drafted Canadian legal texts (more than 16M words per language)
  built for machine translation. It does not detect discrepancies.
  https://revistas.udea.edu.co/index.php/mutatismutandis/article/view/345121
- **Poirier et al., *Meta* 68(1), 2023.** A tool-assisted study of informational gaps in the
  English translation of the consolidated **Quebec** statutes. It is the closest prior art, but
  it is provincial, and the Quebec English text is a translation, not co-drafted. The method
  is unverified because the full text was behind an anti-bot wall.
  https://www.erudit.org/fr/revues/meta/2023-v68-n1-meta08782/1106325ar.pdf
- **Sannier, Adedjouma, Sabetzadeh, Briand et al.** Automated cross-reference detection,
  evaluated on the EN and FR versions of Ontario's PHIPA. It notes the "subsection" =
  "paragraphe" mapping. It detects references and does not audit divergence.
  https://people.svv.lu/sabetzadeh/pub/REJ16.pdf
- **"Detecting Contradictions in Bilingual Legislation: A Systematic Review and Conceptual
  Architecture"**, MDPI *Information* 17(9):931 (2026). It says the area "remains largely
  unexplored" and proposes an architecture. I could not verify whether a system was built or
  for which jurisdiction (the page returned HTTP 500). https://doi.org/10.3390/info17090931
- Generic cross-lingual semantic-divergence NLP (Briakou & Carpuat,
  https://arxiv.org/abs/2010.03662) uses Wikipedia, not law.
- Other jurisdictions:
  - EU: the JRC-Acquis and DGT-TM corpora. The JRC mentions "translation consistency" as a
    possible use, but I found no system.
  - Switzerland: the CHEU-lex DE/FR/IT corpus documents divergences, but it is a research
    corpus.
  - Hong Kong: EN-ZH alignment and term banks, plus doctrinal work on discrepancies under
    s. 10B of the Interpretation and General Clauses Ordinance.
  - None of these is an automated audit of a whole statute book.
- Doctrinal work in Canada:
  - Salembier, *Ottawa L. Rev.* 35:1 (the demise of the shared meaning rule);
  - Sullivan, *Ottawa L. Rev.* 42:1;
  - Bastarache et al., *The Law of Bilingual Interpretation* (2008).

### Justice Canada's own process and tools
- **Co-drafting** (two drafters since 1978), with jurilinguists who check that the two versions
  correspond: https://www.justice.gc.ca/eng/rp-pr/csj-sjc/harmonization/hfl-hlf/b1-f1/bf1e.html
- **LIMS** (the Legislative Information Management System) covers drafting, consolidation and
  publication. I found no published feature that diffs the two language versions.
- **Legislation Revision and Consolidation Act**, R.S.C. 1985, c. S-20:
  - s. 6(f): a statute revision may "make the form of expression ... in one of the official
    languages more compatible with its expression in the other";
  - s. 27(c): the consolidation may be corrected for typographical and grammatical errors.
  - The public **corrections log** (https://laws-lois.justice.gc.ca/eng/Corrections/fullreport.html)
    has about 300 entries since 2009, some of which fix EN/FR alignment.
- **Miscellaneous Statute Law Amendment (MSLA) program** (since 1975). It explicitly fixes
  "discrepancies between the English version and the French version":
  - Bill S-17 (44-1, 2023) passed the Senate but died on prorogation;
  - S.C. 2017, c. 26 and S.C. 2015, c. 3 contain French-version fixes.
  - The fixes are found by hand and fixed piecemeal.
- Justice's own consolidation flags at least one known divergence inline: the French text of
  **ITA s. 122.51(2)** reads "17 419 $ [devrait être 21 663 $, voir 2006, ch. 4, art. 70(2)]".
  This pipeline rediscovers it (see RESULT.md), which serves as a positive control.

### Lexifina
- Hub repository: https://github.com/lexifina/global-law. Canada sub-repository:
  https://github.com/lexifina/canada-law.
- The Canada repository holds the law text with one commit per law taking effect. It has no
  Lean files and no bilingual comparison.
- Lexifina's flag taxonomy (`vulnerabilities/TAXONOMY.md`, 18 categories) has **no category for
  differences between language versions**.
- `COUNTRIES.md` lists Canada as a "placeholder" jurisdiction where the detectors "have not been
  run yet".

### Companies / hobbyists
- I found no bilingual-consistency product from Blue J, Alexsei, Jurisage or Lexum/CanLII.
  CanLII's "Legislation Comparison" compares points in time, not languages.
- Known reusers of the XML (the Refugee Law Lab bulk dataset and an offline Android app) do no
  discrepancy checking.

### Legal basis (verified)
- Charter s. 18(1): "both language versions are equally authoritative" (the statutes of
  Parliament). https://justice.gc.ca/eng/csj-sjc/rfc-dlc/ccrf-ccdl/check/art18.html
- Official Languages Act, R.S.C. 1985, c. 31 (4th Supp.), s. 13: Acts are enacted, printed and
  published in both languages, and both versions are equally authoritative. Regulations are
  covered by OLA s. 7.
- *R. v. Daoust*, 2004 SCC 6, [2004] 1 S.C.R. 217, paras. 26-31. It sets out a two-step test:
  (1) find the shared meaning (where one version is ambiguous, the plain one; otherwise
  normally the narrower); (2) check that the shared meaning is consistent with Parliament's
  intent.
- *Schreiber v. Canada (A.G.)*, 2002 SCC 62, para. 56, quoted in Daoust.
- The Interpretation Act (R.S.C. 1985, c. I-21) contains **no** bilingual-interpretation rule.

### Known judicial notice of EN/FR discrepancies in the 6 core Acts (secondary sources)
These are listed for context; none overlaps with the findings in RESULT.md, as far as checked.
- Criminal Code: *Daoust* (s. 462.31(1)); *R. v. Mac*, 2002 SCC 24 (s. 369(b)).
- ITA:
  - *Yellow Point Lodge*, 2020 FCA 195: s. 118.1(11), "peut" vs "shall" (the same kind of
    finding as the EI s. 19(1) item in RESULT.md, but a different provision);
  - *Agazarian*, 2004 FCA 32 (s. 152(4)(b)(i));
  - *Hughes*, 2017 TCC 95 (s. 162(2));
  - *Rio Tinto Alcan*, 2016 TCC 172 (s. 20(1)(bb));
  - *Genex*, 2010 FCA 353 (s. 80(1)).
- ETA: *Bolduc*, 2013 TCC 77 (s. 304(5)(b)); *Alexander College*, 2016 FCA 269 ("university").
- Canada Labour Code: *Slaight Communications v. Davidson*, [1989] 1 S.C.R. 1038 (s. 61.5(9)(c)).
- IRPA: *Medovarski*, 2005 SCC 51 (s. 196).
