# Prior-art / novelty check: multilingual numeric audit of the EU dual-use list

Checked on 2026-12-11. Scope: corrections to Annex I of Reg. (EU) 2021/821 and to the delegated acts that replaced it;
prior audits comparing language versions or comparing EU, Wassenaar and US CCL parameters; legal background; formal-methods work.

**Headline: the baseline has moved.** Delegated Regulation **(EU) 2026/2288** (adopted 14.9.2026, OJ L 2026/2288 of
19.11.2026, **in force 20.11.2026**) replaced Annex I again. 2025/2003 + 2026/1405 is no longer the text in force.
EUR-Lex shows no corrigendum to 2026/2288 yet.
- https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX:32026R2288
- Commission news item of 14.9.2026: https://policy.trade.ec.europa.eu/news/2026-update-eu-control-list-dual-use-items-2026-09-14_en

**New finding (checked directly in the OJ texts, not found published anywhere):** 2026/2288 brings back in the NL, EL and SL
language versions the 2B510.b.2 comparison-direction error that 2026/1405 had corrected. Details are in section 2b.

## 1. Sources checked

| Source | Method | Result |
|---|---|---|
| EUR-Lex "ALL" pages for CELEX 32021R0821, 32022R0001, 32023R0066, 32023R0996, 32023R2616, 32024R2547, 32025R2003, 32026R1405, 32026R2288 | curl with a browser User-Agent | Full "Corrected by" and "Modified by" lists collected (section 2) |
| Text of every corrigendum (18 CELEX R(nn) documents) | EUR-Lex TXT/HTML in the affected language; after EUR-Lex began returning empty 202 responses (WAF throttle at about 40 requests), `https://publications.europa.eu/resource/celex/<CELEX>` with `Accept-Language: swe/nld/...` (parentheses URL-encoded as `%28`/`%29`) | All read |
| 2026/1405 in HU, LT, SK, SV, GA, EL, SL, NL; 2025/2003 and 2026/2288 in EN, SV, NL, EL, SL, HU, LT, SK, GA | Publications Office cellar | Used for the carry-over check in section 2b |
| Council ST 11938/26 (14.7.2026): Commission cover note and C(2026) 4374 final, i.e. the draft of 2026/1405 with explanatory memorandum, in EN/SV/NL | data.consilium.europa.eu PDF | Read |
| Commission dual-use page, 2026 update news, list of supporting tools | WebFetch | Read (section 3) |
| Web searches on: language-version errors in the dual-use list; EU vs Wassenaar vs CCL parameter comparison; SIPRI/EUNPDC; Journal of Strategic Trade Control / Strategic Trade Review; WorldECR; CRS/Stimson/Project Alpha; BAFA/IHK (DE) on translation errors; CJEU cases on dual-use and language versions; formal methods, Catala, rules-as-code, LLM ECCN classification; numeric-consistency checking of EUR-Lex language versions | WebSearch, about 20 queries | Weak negatives except where noted |

Not accessed: paywalled journals (Global Trade and Customs Journal, Strategic Trade Review full texts, WorldECR,
Export Compliance Manager) and the CIRCABC correlation-table Excel files (the direct link returned 404). So the negatives
for paywalled literature are **weak**.

## 2. Known corrections

### 2a. All corrigenda and correcting acts, per EUR-Lex

"Nature" uses these labels: **num** = number/threshold/comparator; **xref** = cross-reference; **word** = terminology/grammar;
**omit** = omitted text; **whole** = annex re-published.
Page numbers refer to the OJ of the act being corrected.

| CELEX / act | OJ date | Lang. | What is corrected | Nature |
|---|---|---|---|---|
| 32021R0821R(01) | 12.8.2021 (L 289/56) | DA | Art. 2(20) "analysere"→"analyse"; Art. 32 entry into force "nittende"→"halvfemsindstyvende" dag (19th→90th day) | word; **num** (date, body of regulation) |
| 32021R0821R(02) | 11.11.2021 (L 398/55, 398/59) | DE, BG | DE: Annex I Note 4 "Chemical Abstract(s) Service"; definition "Kommunikationskanalsteuerung"; 1C450.b.1 word order; **Cat. 3 Note 2: "3A001.a.1.4."→"3A001.a.14."**; 5A001.g tech. note; 6C004.a; 9A116.b spacing; Annex II 1C450.b.1. BG: title typo; 9A004.h and 9A012 Note 2 "суборбитални плавателни съдове" (vessels)→"летателни апарати" (aircraft) | word; **xref**; word (BG) |
| 32021R0821R(03) | 27.10.2022 (L 277/315) | PL | Recitals 7, 18, Art. 2(21), 15(2), 23(2) ("ICP" term); **Annex I 9E003.a** (missing quote marks around "required"); Annex II G | word / defined-term markup |
| 32021R0821R(04) | 24.11.2023 | ES | Art. 2(3)(b): exporter is the party established "fuera de"→"en" the customs territory (meaning reversed) | word (substantive, body) |
| 32021R0821R(05) | 26.9.2024 | BG, EL | EL: title; BG: Art. 2(20) adds "dual-use" | word |
| 32021R0821R(06) | 2.4.2025 | GA, PT | GA: global terminology ("ítim"→"earra", ICP→CIC), Art. 2(22), 4(4)...; PT: Art. 5(1) | word |
| 32021R0821R(07) | 11.12.2025 | SK | Annex I (original OJ L 206, p. 75) 1A004 heading "určené"→"navrhnuté" | word (corrects an Annex I that was superseded in 2022) |
| 32021R0821R(08) | 19.10.2026 | EL | Term "είδη/προϊόντα διπλής χρήσης"→"αγαθά διττής χρήσης" throughout | word (global) |
| 32022R0001R(01) | 31.1.2022 (L 20/282) | all (EN incl.) | 3B001.f re-published in full. The HTML text matches the original, so the fix is presumably in the embedded MRF formula image (not verified) | formula/typesetting |
| 32022R0001R(02) | 5.1.2023 (L 3/19) | GA | Annex II (new Annex IV) re-published in full | whole |
| 32022R0001R(03) | 30.3.2023 (L 92/29) | IT | 1C351.d.4 and Annex IV: "ricino" (castor plant)→"ricina" (ricin) | word (substantive: toxin identity) |
| 32023R2616R(01) | 4.1.2024 | RO | Part IX, Category 7 re-published: the RO OJ had Category 7 **in English** | whole (category) |
| 32023R2616R(02) | 9.2.2024 | DA | Entire Annex (Annex I) re-published | whole |
| 32025R2003R(01) | 15.12.2025 | BG | 6A005.d: Technical Notes to 6A005.d.1 were omitted | omit |
| 32025R2003R(02) | 23.12.2025 | FI | 5A002.a heading had the **negation inverted** ("eivät käytä": "do not use" cryptography)→"käyttävät"; 5A002.b | word (**logical polarity**) |
| 32025R2003R(03) | 9.2.2026 | all (EN incl.) | **3B501.f.1.a "A light source wavelength shorter than 193 nm; or"→"Not used;"** | **num** (threshold deleted in all languages) |
| 32025R2003R(04) | 5.5.2026 | NL | EB-PVD and EDM terminology (acronym table, 2B001.d, 2B005.c, coating table); 3B001.a, 3B501.a "epitaxial growth"; 3B501.n.1.b, n.5; 9E003 | word |
| 32025R2003R(05) | 30.6.2026 | CS, SK, LT, SV | CS: "jaderný reaktor" definition; SK: 3B501.k tech. note 2 ("radical"); LT: 0A001.h tech. note; SV, about 25 items: **wavelength comparatives "större/mindre än"→"längre/kortare än"** in 1C001.b, 3B001.h, 3B001.j, 3B501.l, 3B501.m, 5A001.b.1.d, 6A005.d.1.d.1/.d.3, 6A005.f.3; singular/plural (2B001.e.1, 2B510.a.2, 3B001.f.3/f.4); 3A501.a.16; 3B501.k Note 2; 3B501.n.7.c.2; 4A506 "C-NOT" | word; comparator wording (the numeric meaning is unchanged) |
| **2026/1405** (correcting delegated reg., DG Translation; adopted 26.6.2026, OJ 1.9.2026, in force 21.9.2026; Council ST 11938/26) | 1.9.2026 | HU, LT, SK, SV; NL, EL, SL, SV; GA, SV; SV | Recitals call these errors that "affect the substance". (1) Part I definition of "nuclear reactor" (HU, LT, SK, SV; introduced by 2022/1). (2) **2B510.b.2 vacuum: correct text is "equal to or less than 100 Pa"** (NL, EL, SL, SV; introduced by 2025/2003). Before the fix NL said "gelijk aan of groter dan 100 Pa", EL "ίσου με μεγαλύτερου από 100 Pa", SL "100 Pa ali več", SV "lika med eller mer än 100 Pa", i.e. **≥ 100 Pa instead of ≤ 100 Pa**. (3) 3B501.n.4 metal type (GA, SV). (4) 3B501.n.7.b.1 filter type (SV). EN not affected | **num (comparator direction)**; word (substantive) |

No corrigenda are listed for 2023/66, 2023/996, 2024/2547 or 2026/2288 as of 2026-12-11. The 2026/1405 correction is a
delegated act under Art. 17(1)(a), not an OJ corrigendum, so it shows up as "Modified by" rather than "Corrected by".
Summary on EUR-Lex: https://eur-lex.europa.eu/eli/reg_del/2026/1405/oj ; Danish secondary summary:
https://www.lovguiden.dk/en/det-offentlige/eur-lex-eu-tidende/2026-09-01-eu-retter-sprogversioner-af-forordning-om-dobbeltbrugsvarer

Corrigendum ELIs follow the pattern `http://data.europa.eu/eli/reg_del/2025/2003/corrigendum/2026-02-09/oj`, and
EUR-Lex text is at `https://eur-lex.europa.eu/legal-content/<LG>/TXT/HTML/?uri=CELEX:32025R2003R(03)`.

### 2b. Carry-over check: did the 2026/1405 fixes survive the 2026/2288 replacement?

Method: each corrected passage of 2026/1405 was searched as a string in the same language version of 2026/2288 (OJ
19.11.2026).

| 2026/1405 item | Language | In 2026/2288? |
|---|---|---|
| Nuclear reactor definition | HU, LT, SK, SV | corrected text present |
| 3B501.n.4 (tungsten, "bottom-up") | GA, SV | corrected text present |
| 3B501.n.7.b.1 (ion filter) | SV | corrected text present |
| 2B510.b.2 vacuum | SV | corrected ("lika med eller mindre än 100 Pa") |
| **2B510.b.2 vacuum** | **NL** | **error back: "een vacuüm (gelijk aan of groter dan 100 Pa)"** |
| **2B510.b.2 vacuum** | **EL** | **error back: "Κενού (ίσου με μεγαλύτερου από 100 Pa)"** |
| **2B510.b.2 vacuum** | **SL** | **error back: "vakuum (100 Pa ali več)"** |
| EN reference | EN | "Vacuum (equal to or less than 100 Pa)" |

So in the text in force since 20.11.2026, three of the 24 language versions state the comparator for 2B510.b.2 in the
opposite direction to EN, SV and the others, and do so less than two months after the Commission corrected exactly this
error. I found no publication or corrigendum reporting it (searched and found nothing, so a weak negative).
Spot checks show other 2025/2003 corrigenda did carry over: EN 3B501.f.1.a "Not used"; SV wavelength comparatives;
NL EB-PVD and epitaxy terms. The BG and FI corrigenda were not checked in 2026/2288. Before publishing, re-verify the
three strings on EUR-Lex. Repro: fetch `https://publications.europa.eu/resource/celex/32026R2288` with
`Accept: application/xhtml+xml` and `Accept-Language: nld|ell|slv` and search for `2B510`.

## 3. Prior audits and official tools

**Systematic multilingual comparisons of the dual-use list: none found** (weak negative: searched SIPRI, EUNPDC,
STR/JSTC, WorldECR, IHK/BAFA in German). The only systematic multilingual "audits" are the Commission/OJ corrections themselves
(section 2). Germany's BAFA and IHK guidance treats keyword indexes and its Umschlüsselungsverzeichnis as non-binding and
says nothing about translation errors (e.g. https://www.ihk.de/rhein-neckar/international/export-import/ausfuhr-eu/exportkontrolle/bafa-umschluesselungsverzeichnis-5842188).

**EU vs Wassenaar vs CCL parameter-level comparisons: none found** (weak negative). What exists:
- National Academies (2009), *Beyond "Fortress America"*, appendix mapping CCL ECCNs to WA/MTCR/AG/NSG/EU lists by
  entry (overlap counts, 2007 CCL, not parameter-level): https://nap.nationalacademies.org/read/12567/chapter/17
- DIGITALEUROPE (21.12.2021), TTC export-control priorities: notes the EU lags the US by about a year in adopting WA
  changes and points to Cat. 5 part 2 interpretation differences (5x991/5x992 vs EU non-listed):
  https://www.digitaleurope.org/resources/digitaleurope-priorities-for-the-ttc-working-group-on-export-controls-cooperation/
- SIPRI/EUNPDC Non-Proliferation Paper No. 77 (2021, recast); SIPRI 2017 good-practices study; Bromley & Brockmann
  (IAI 2024) on EU–US alignment. These are policy-level, not parameter-level:
  https://www.sipri.org/sites/default/files/2021-09/eunpdc_no_77.pdf ; https://iai.it/sites/default/files/iaip2415.pdf
- Practitioner overviews (learnexportcompliance.com, Visual Compliance) describe the EU list as "roughly a subset" of
  the CCL. They make no numeric comparison.

**Commission and official tools:**
- The Commission publishes an Excel "List of dual use items in Annex I" (December 2026 version). The Commission says it
  "is a supporting tool for information purposes only and has no force in law". It also publishes a "Comprehensive Change
  Note Summary – Update 2026" and similar summaries in earlier years (e.g. 2024, 2025 PDFs mirrored by universities).
  https://policy.trade.ec.europa.eu/help-exporters-and-importers/exporting-dual-use-items_en
- The "Dual-use correlation table" (CIRCABC group 0e5f18c2…, TAXUD) correlates Annex I entries with **customs (CN) codes**,
  per secondary sources (vatupdate.com 2020). **No official EU↔ECCN or EU↔Wassenaar correlation table was found.**
  EU and WA numbering are identical by construction, except the EU-only x5xx entries (e.g. 3B501, 2B510, 4A506), which
  have no WA counterpart. Commercial classification databases keep proprietary EU↔ECCN mappings (not examined).
- No Dual-Use Coordination Group note or FAQ on language-version divergence was found (weak negative).

**CJEU (dual-use specific):**
- C-538/25 *Flugzeugherstellerin* (ref. Austrian BVwG, 7.8.2025): interpretation of Art. 2(1) (the "dual-use" concept)
  for items **not** in Annex I. AG Ćapeta's Opinion of 24.9.2026 favours a broad reading; judgment pending. EUR-Lex tags
  it "annex I", but the case is not about language versions.
  https://www.mtrlegal.com/en/cjeu-case-c-538-25-dual-use-concept/ ; https://cms.law/en/aut/legal-updates/how-a-trouser-button-becomes-a-dual-use-item-before-the-cjeu
- C-760/26 (Council doc 14257/26, 7.10.2026): validity of Reg. 2021/821 and Art. 351 TFEU, concerning Arts 2(19), 4, 7.
  https://www.parlament.gv.at/gegenstand/XXVIII/EU/96632
- **No CJEU case on divergent language versions of the dual-use list was found** (weak negative). Older dual-use cases
  (C-70/94 Werner, C-83/94 Leifer, C-124/95 Centro-Com) concern competence and the scope of trade policy, not wording.

## 4. Legal background (for citation)

Verified by search snippets unless marked [memory: verify].
- C-29/69 *Stauder* [1969]; 283/81 *CILFIT* [1982] ECR 3415, para. 18: all language versions are equally authentic, so
  interpretation involves comparing them [memory: verify paragraph].
- C-449/93 *Rockfon* (7.12.1995) [1995] ECR I-4291: "establishment" rendered differently across versions; resolved by
  purpose and context (snippet: https://isap.vlada.cz/Dul/JUDIKATY.nsf/012158a9b9f7a38380256dd00033eec6/4c5f5ac478b3bde08025679e003523ba).
- C-64/95 *Lubella* (17.10.1996) [1996] ECR I-5105: one language version cannot be read in isolation. Uniform
  interpretation requires reading it in light of all versions and of the purpose (https://dejure.org/dienste/vernetzung/rechtsprechung?Text=C-64%2F95).
- C-296/95 *EMU Tabac* [1998] ECR I-1605 (divergent DA/EL wording; no single version prevails) [memory: verify].
- M. Bobek, "Corrigenda in the Official Journal of the European Union: Community Law as Quicksand", (2009) 34 E.L.Rev.
  950–962. This is the main critique of the OJ corrigendum practice, especially substantive "corrigenda" with no
  legislative procedure. Bibliographic record: https://www.europeansources.info/record/corrigenda-in-the-official-journal-of-the-european-union-community-law-as-quicksand/
- Monographs [memory: verify editions]: M. Derlén, *Multilingual Interpretation of European Union Law* (Kluwer 2009);
  C.J.W. Baaij, *Legal Integration and Language Diversity* (OUP 2018); S. Šarčević (ed.), *Language and Culture in EU Law*
  (Ashgate 2015); C. Robertson, *Multilingual Law* (Routledge 2016). Survey: German Law Journal, "Multilingualism and
  multijuralism: assets of EU legislation and adjudication?" https://cambridge.org/core/journals/german-law-journal/article/multilingualism-and-multijuralism-assets-of-eu-legislation-and-adjudication/76AC41B1BEDADE9BC8743CF5F6BAB068
- Process: corrections to Commission delegated acts that "affect the substance" go through a correcting delegated
  regulation drafted by DG Translation and transmitted to Council and EP (2026/1405 is a live example: C(2026) 4374,
  ST 11938/26). Purely formal errors go through OJ corrigenda.
- Language resources: JRC-Acquis / DGT-TM parallel corpora exist, but no work found that checks numbers or comparators
  across language versions (weak negative): https://joint-research-centre.ec.europa.eu/language-technology-resources/dgt-translation-memory_en

## 5. Formal methods and automated treatment of export-control lists

- **No Lean, Coq, Isabelle, SMT or logic-programming formalisation of any export-control list was found** (weak negative,
  several queries).
- Adjacent work:
  - Catala (Merigoux, Chataing, Protzenko, ICFP 2021; https://arxiv.org/abs/2103.03198) and CUTECat (https://arxiv.org/pdf/2410.18212), on tax and benefits law.
  - Vernie & Grabmair, arXiv:2605.25186 (May/Sep 2026): SAT-based comparison of LLM formalisations of 10 EU provisions (GDPR, AI Act, DMA). It does not cover export control, multilingual versions or numeric thresholds.
  - LLM ECCN and commodity classification: IAPS, https://www.iaps.ai/research/evaluating-llm-capabilities-for-commodity-classification ; FedCSIS 2025, https://annals-csis.org/Volume_43/drp/2314.html ; NLPAICS 2026, https://aclanthology.org/2026.nlpaics-1.26.pdf
  - Commercial ECCN classifiers (marketing only).
  None of these machine-check list parameters.

## 6. Conclusion: already known vs new

**Already known and public:**
- The EU corrects language-version errors in Annex I regularly: 18 OJ corrigenda plus the correcting act 2026/1405, all
  listed in section 2a.
- The Commission has itself flagged comparator-direction errors (2B510.b.2, ≥ vs ≤ 100 Pa, in NL/EL/SL/SV), a deleted
  threshold (3B501.f.1.a, all languages), a broken cross-reference (DE 3A001.a.1.4), an inverted negation (FI 5A002.a), a
  substance mix-up (IT ricino/ricina) and untranslated or omitted text (RO Cat. 7 in English, BG 6A005.d.1 notes).
  So "numeric and comparator errors exist across language versions" is an established fact, and the paper must cite
  these corrections. It cannot claim the phenomenon as a discovery.
- The CJEU doctrine that all language versions are equal and divergences are resolved by purpose (CILFIT, Rockfon,
  Lubella, EMU Tabac) is standard.

**Apparently new (no prior source found; negatives are weak where noted):**
1. A **systematic, machine-checked** audit of all 24 versions of the current Annex I for thresholds, units, comparators
   ("exceeding" vs "equal to or exceeding"), CAS numbers and cross-references. All existing corrections are ad hoc and
   come from lawyer-linguists. No academic or NGO audit was found.
2. The **regression** described in section 2b: 2026/2288 (in force 20.11.2026) brings back in NL, EL and SL the 2B510.b.2
   comparator error that 2026/1405 fixed on 21.9.2026. This is a concrete, checkable result, and evidence that whole-annex
   replacement can re-introduce already-corrected errors. It argues for regression testing of each annual replacement.
   It should be re-verified on EUR-Lex and then, under the project's "publish verified results immediately" practice,
   timestamped.
3. A **parameter-level** EU ↔ Wassenaar ↔ CCL consistency comparison. Only entry-level overlap mappings (NAS 2009)
   and policy-level analyses exist.
4. Any **formal-methods (Lean) treatment** of export-control lists. None found.

**Practical notes for the project:**
- Re-base the audit on 2026/2288, and keep 2025/2003 + corrigenda + 2026/1405 as a historical layer for regression
  checks.
- Watch for corrigenda to 2026/2288 (CELEX 32026R2288R(01)…).
- EUR-Lex throttles after about 40 requests (empty HTTP 202). The Publications Office cellar endpoint is a reliable
  fallback for full OJ XHTML per language: `publications.europa.eu/resource/celex/<CELEX>` with a 3-letter
  `Accept-Language`.
