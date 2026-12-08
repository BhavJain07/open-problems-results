# RESULT: English/French consistency audit of Canadian federal statutes

Data: the official consolidated XML from Justice Laws (github.com/justicecanada/laws-lois-xml,
`main` branch, consolidation dated 2026-10/11). Run on 2026-12-08.
Pipeline: `src/` (Python standard library only). Prior art: `STATUS_CHECK.md`.
Lean: `lean/Formal/CanadaBilingual/*.lean`.

**Bottom line.** Across the 6 core Acts plus the Immigration and Refugee Protection Regulations
(IRPR), I hand-confirmed **18 substantive divergences**. In each, the EN and FR texts assert a
different checkable fact (a number, a date, a cross-reference target, a connective, a modal
verb or a formula). A further **12 clerical reference errors** point to provisions that do not
exist. A second pass over **all 973 federal Acts** (automated), with partial manual review,
added **8 confirmed divergences** in other Acts. Every item below was read in both languages.

The strongest live findings are:
- ITA 273(2)(f): CRS due diligence, AND vs OR;
- ITA 212(1)(r): Part XIII tax hits RESP payments in EN but SUB-plan payments in FR;
- ITA 122.51(2): a $21,663 vs $17,419 threshold, which Justice has annotated itself;
- the Global Minimum Tax Act s. 47(1) "qualified person";
- EI Act s. 19(1): "shall" vs "peut";
- ITA 260(6.1).

I found no prior systematic automated audit (see STATUS_CHECK.md). A focused search found no
court decision, correction notice or amending bill that addresses any of the 12 top findings.
The one exception is 122.51(2), which carries Justice's own "[devrait être ...]" note but has
not been corrected. That search is a weak negative: CanLII was not reachable by the agent.

---

## 1. Statistics

### 1a. Six core Acts + IRPR (full manual review of every deterministic candidate list except where noted)

| Instrument | aligned units |
|---|---|
| Income Tax Act (I-3.3) | 34,581 |
| Criminal Code (C-46) | 11,241 |
| Excise Tax Act (E-15) | 9,183 |
| IRPR (SOR/2002-227) | 3,855 |
| Canada Labour Code (L-2) | 2,768 |
| Employment Insurance Act (E-5.6) | 1,868 |
| IRPA (I-2.5) | 1,433 |
| **Total** | **64,929** |

A "unit" is one aligned provision text: the own text of a section, subsection, paragraph,
clause, definition or formula element. Where the two versions structure the children
differently, the whole subtree is compared instead; this happened for 789 restructured
subtrees.

| Check | Candidates (after deterministic filters) | Reviewed | Confirmed substantive | Clerical / nonexistent target | Probable (interpretive) |
|---|---|---|---|---|---|
| (a) numbers (amounts, %, periods, ages) | 569 (69 two-sided, 500 one-sided) | all 69 two-sided; about 330 of the one-sided | 2 | 0 | 0 |
| (a) dates (canonicalised: "after D" = "on or after D+1") | 118 | all | 2 | 0 | 2 |
| (a) comparators (≥ vs >) | 6 | all | 0 | 0 | 0 |
| (b) cross-references (conflicting target, ≥1 label differs) | 50 (+43 auto-dismissed: target provision restructured) | all 50 | 9 | 12 | 1 |
| (c) list connective and/or (EN conjunction vs FR "à la fois"/"selon le cas") | 96 of 4,444 decidable enumerations | all | 1 | 0 | 2 |
| (c) modal may/shall | 25 EN may/FR doit; 69 EN shall/FR peut | all 94 | 3 | 0 | 1 |
| (c) prohibition ("may not") with no FR negation | 105 | 40 sampled | 0 | 0 | 0 |
| (c) presence of negation | 5,682 | **not reviewed** (too noisy: "sauf", "seuls" ...) | n/a | n/a | n/a |
| (d) definition membership (term defined in one version only) | 27 sections | all | 0 (all tagging, "Version anglaise seulement" by design, or repealed) | 0 | 0 |
| (d) "includes" (open) vs exhaustive FR definition | 21 | all | 0 counted (see 2.6) | 0 | 13 (all Criminal Code s. 2/150/197/319/448) |
| (e) formulas (normalised FormulaText algebra) | 32 of 997 formula groups | all | 1 | 0 | 0 |
| **Total** | | | **18** | **12** | **19** |

One divergence spans 2 provisions (EI 19(1) and 152.18(1)) and is counted once.

### 1b. All 973 federal Acts (deterministic pass; regulations other than IRPR not run)

- 251,823 aligned units.
- Raw candidates: ref 136, num 2,611, date 533, cmp 29, formula 39 of 1,366.
- The pass took about 100 s on 1 core. Downloads were streamed and deleted afterwards. The
  working directory is 252 MB; the 1 GB limit was respected.
- Manual review outside the core Acts covered the 88 cross-reference candidates (about 35 read
  in full) and all 7 formula candidates. It found **8 more confirmed divergences** (table 3).
  The other non-core lists (numbers and dates) are **not reviewed**.

Most residual false positives come from four sources:
- relative or "list-continuation" references that the parser resolves differently (for
  example, "paragraph (2)(a) and (c)(ii)");
- deliberate restructuring of a paragraph in one language;
- spelled-out vs digit forms combined with French restructuring;
- "and" closing a list of alternative cases (union semantics) vs "selon le cas".

---

## 2. Confirmed divergences: six core Acts + IRPR

Links follow the pattern `https://laws-lois.justice.gc.ca/eng/acts/<CODE>/section-<n>.html` and
`https://laws-lois.justice.gc.ca/fra/lois/<CODE>/article-<n>.html`. For IRPR the patterns are
`eng/regulations/SOR-2002-227/section-<n>.html` and `fra/reglements/DORS-2002-227/article-<n>.html`.

"Severity" ranks the concrete legal effect: **H** = live provision, outcome differs on ordinary
facts; **M** = live but narrow, or the error is obvious enough that a court would almost
certainly follow one version; **L** = spent or transitional provision.

### 2.1 Numbers, dates, formulas

| # | Provision | EN | FR | Effect | Sev. | Lean |
|---|---|---|---|---|---|---|
| N1 | **ITA 122.51(2)**, desc. of B ([EN](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-122.51.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/I-3.3/article-122.51.html)) | "B is 5% of the amount ... by which (a) ... adjusted income ... exceeds (b) $21,663." | "B 5 % de l'excédent éventuel, sur 17 419 $ [devrait être 21 663 $, voir 2006, ch. 4, art. 70(2)], du total ..." | Refundable medical expense supplement. For family income between $17,419 and $21,663 (base amounts, before indexation under s. 117.1), FR reduces the credit and EN does not. Justice annotates the error itself (positive control); it has been unfixed since 2006. | H | `ITA_122_51.lean` |
| N2 | **ETA 50.1(2)(c)** and **(1)(b)** ([EN](https://laws-lois.justice.gc.ca/eng/acts/E-15/section-50.1.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/E-15/article-50.1.html)) | (2)(c) "rounding ... to the nearest one-thousandth"; (1)(b) "... equidistant from two one-hundred-thousandths of a dollar, to the greater thereof" | (2)(c) "au cent millième le plus proche"; (1)(b) "... équidistant entre deux cent millièmes de dollar, au millième le plus élevé" | The precision of the indexation of gasoline and diesel excise rates (Sch. II.1) differs: 10⁻³ vs 10⁻⁵, and ties round up to 10⁻⁵ vs 10⁻³. The provision is still in the consolidation. Whether the indexation still operates was not verified. | L–M | – |
| N3 | **ITA 133(9)** "allowable refundable tax on hand", desc. of D ([EN](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-133.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/I-3.3/article-133.html)) | `0.25 × [L - (M + N)]` | `0,25 × [L - (M - N)]` | Sign of N flipped. FR D exceeds EN D by N/2, so FR ARTOH is lower by N/2. The regime (non-resident-owned investment corporations) is largely spent. | L | `ITA_133_9.lean` |
| D1 | **ITA 66.7(17)** | "Where in a particular taxation year and before June 6, 1987 a person disposed of ..." | "... et avant le 4 juin 1987, une personne dispose ..." | Dispositions made on June 4 or 5, 1987: EN denies later deductions; FR does not. | L | – |
| D2 | **ITA 47.1(26.1)** | "... subsections 47.1(1) to (26) of the [1952 ITA], as the latter subsections read on July 1, 1986" | "... dans leur version applicable au 1er janvier 1986" | Different reference date for incorporated definitions. Whether any definition changed between those dates was not checked. | L | – |

### 2.2 Cross-references (target differs; both targets checked in the XML)

| # | Provision | EN | FR | Which is right / effect | Sev. | Lean |
|---|---|---|---|---|---|---|
| R1 | **ITA 212(1)(r)(i)** ([EN](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-212.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/I-3.3/article-212.html)) | "required by paragraph 56(1)(q) to be included" | "est à inclure en application de l'alinéa 56(1)g)" | 56(1)(q) covers RESP amounts; 56(1)(g) covers supplementary unemployment benefit plans, which 212(1)(k) already taxes. FR literally imposes the 25% Part XIII tax on SUB-plan payments, not RESP payments. The FR is wrong (a g/q slip). | H | `ITA_212_1_r.lean` |
| R2 | **ITA 260(6.1)(a)** | "arrangement described in paragraph (b) of the definition dividend rental arrangement in subsection 248(1)" | "mécanisme visé aux alinéas c) et d) de la définition de mécanisme de transfert de dividendes" | In 248(1), (b) in both versions is the dividend/compensation-payment arrangement. (c) is synthetic equity arrangements and (d) is repealed. FR grants the deduction for a different arrangement, and the FR reference looks stale. | H | – |
| R3 | **ITA 112(2.4)(b)(i)** | "related ... if this Act were read without reference to paragraph 251(5)(b)" | "liée ... compte non tenu l'alinéa 251(1)b)" | 251(5)(b) is the deeming rule for rights to shares, which bears on relatedness. 251(1)(b) is about trust arm's-length status and is irrelevant here. FR is wrong, and the term-preferred-share test changes for corporations that are related only through 251(5)(b). | M | – |
| R4 | **ITA 160(1.2)(a)(ii)(C)** | "paragraphs (a) to (c) in the definition related business in subsection 120.4(1)" | "alinéas a) à c) de la définition de entreprise liée au paragraphe 120(1)" | 120(1) contains no definitions. Literally, FR condition (C) can never be met, so the joint liability for TOSI never arises under the FR text. FR is wrong. | M | – |
| R5 | **ETA 172.2(3)**, desc. of A, para. (b), inner A(iii) | "credit note referred to in subsection 232(3)" | "note de crédit visée au paragraphe 232(2)" | Credit notes are issued under 232(3)(a). 232(2) mentions none, so the FR exclusion is empty and the pension entity's A is larger. The 7 other FR occurrences say 232(3). FR is wrong. | M | – |
| R6 | **CLC 136(2)(b)** ([EN](https://laws-lois.justice.gc.ca/eng/acts/L-2/section-136.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/L-2/article-136.html)) | "subject to any regulations made under subsection (11)" | "sous réserve des règlements pris en vertu du paragraphe (9)" | 136(9) is about pay and authorises no regulations, so under FR the union's selection of the health-and-safety representative is not subject to the 136(11) regulations. The FR reference is stale (renumbering). | M | – |
| R7 | **IRPR 361(1)(d)** | "a self-employed person, in the case of a foreign national described in paragraph (2)(d)" (**361(2) has no (d)**) | "... dans le cas de l'étranger visé à l'alinéa (2)a)" | EN refers to a nonexistent provision. FR treats every (2)(a) applicant as meeting the self-employed points minimum. Transitional (2002). | L | – |
| R8 | **ITA 138(12)** "gross investment revenue", A(b) | "debt obligations to which subsection 142.3(1) applies" | "... le paragraphe 42.3(1) s'applique" (**no s. 42.3**) | FR exclusion empty, so an insurer's FR gross investment revenue is larger. FR typo. | M | – |
| R9 | **ITA 147.2(6)(a) and (b)** | "paragraph 147.2(4)(b) shall be read without reference to subparagraph 147.2(6)(a)(ii)"; "(4)(c) ... without reference to subparagraph 147.2(6)(b)(ii)" (**neither exists**) | "il n'est pas tenu compte du sous-alinéa b)(ii)" [= 147.2(4)(b)(ii)]; "... du sous-alinéa c)(ii)" | Year of death. Literally, EN keeps the $3,500 cap of 147.2(4)(b)(ii) and FR removes it. EN is wrong; the intent is obvious. | M | – |

### 2.3 Connectives and modals

| # | Provision | EN | FR | Effect | Sev. | Lean |
|---|---|---|---|---|---|---|
| C1 | **ITA 273(2)(f)** (CRS) ([EN](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-273.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/I-3.3/article-273.html)) | "... is not required to treat an account holder as a resident of a reportable jurisdiction if (i) both [address/phone/standing-instruction indicia + self-cert **and** documentary evidence], **or** (ii) both [power of attorney + self-cert **or** documentary evidence]" | "... si, **à la fois** : (i) les deux énoncés ci-après se vérifient ...; (ii) les deux énoncés ci-après se vérifient ..." | The two cures are alternatives in EN (as in OECD CRS III.B.6) and cumulative in FR. Common case: a mailing address in the jurisdiction, cured by self-cert + documents, with no power of attorney. EN: no reporting. FR: must be treated as resident and reported. All inner connectives agree. | H | `ITA_273_2_f.lean` |
| M1 | **EI Act 19(1)** and **152.18(1)** ([EN](https://laws-lois.justice.gc.ca/eng/acts/E-5.6/section-19.html) / [FR](https://laws-lois.justice.gc.ca/fra/lois/E-5.6/article-19.html)) | "an amount not exceeding those earnings **shall**, as prescribed, be deducted from the benefits" | "une somme ne dépassant pas cette rémunération **peut**, ainsi qu'il est prévu par règlement, être déduite" | Deducting waiting-period earnings is mandatory in EN and discretionary in FR. This is the same pattern as *Yellow Point Lodge*, 2020 FCA 195 (ITA 118.1(11)). | H | – |
| M2 | **EI Act 46.1(6)(b)** | "the director is entitled to an assignment of the certificate ... and the Commission **shall** make the assignment" | "il **peut exiger** que le certificat lui soit cédé ... et la Commission **est autorisée à** faire cette cession" | Duty (EN) vs authority (FR). | M | – |
| M3 | **ITA 164(1.2)** | "the judge **shall** order that the repayment ... not be made ... or make such other order as the judge considers reasonable" | "le juge saisi **peut** ... soit ordonner ..., soit rendre toute ordonnance ..." | Once the jeopardy test is met, an order is mandatory in EN and discretionary in FR. | M | – |

### 2.4 Clerical references to provisions that do not exist (verified absent in both XML trees)

These are typographical, and a court would read them as intended. They are still literal
divergences.
- ITA 60(l)(v)(B.1)(III): EN "60(**1**)(v)(B.1)(II)" (s. 60 has paragraphs only; it should be (l)).
- ITA 219(1)(f): EN "219(**219**)(l)".
- ITA 181.1(6) "unused surtax credit": FR "article **1990**)" (EN: s. 190).
- Criminal Code 207(4.01): EN "paragraph **4(c)**".
- Criminal Code 753(4.2): EN "paragraph **4(b)**".
- EI 10(9): EN "paragraph **8(d)**".
- Criminal Code 490(6): FR "alinéa **5a)**".
- ITA 20.1(3) and 212.3(7)(b)(i): FR "alinéa **2a)**".
- ETA 179(6): FR "alinéa **2d)**".
- ITA 204.2(1.2): FR "alinéas **60j**, j.1)".
- ITA 13(7)(e): FR "l'alinéab)" / "sous-alinéad)(i)".

Cosmetic but notable: FR ITA 162(7) has "pour chaque défaut **00** sauf"; FR ITA 247(1) and (5)
have "1 000000 $"; EN EI 99(a) has "152. 24"; EN ITA 110(1)(d.3) has "147 (10.4)"; FR ITA 16(2)
has "avant **let** 19 juin"; FR 125.7(1) has "au 20 novembre **au** 2021"; and repeal notes
disagree in CC 525(8),(9) (EN "s. 235" vs FR "art. 525") and IRPR 73(1) (EN "s. 3" vs
FR "art. 73").

### 2.5 Probable divergences (interpretive; listed, not counted above)

- **IRPA 87.4(1) and 87.5(1)**: EN "terminated if, **before** March 29, 2012 [Feb. 11, 2014],
  it has not been established" vs FR "si, **au** 29 mars 2012 [au 11 février 2014], un agent
  n'a pas statué". A decision made on the cut-off day itself saves the application under FR
  but not under EN. This is the mass termination of the FSW and investor backlogs (*Tabingo*,
  2014 FCA 191). Not checked: whether the court discussed this point.
- **IRPR 135(b)**: the sponsorship default ends when the sponsor reimburses **or** ceases to
  be in breach ("as the case may be") vs FR "dès que le répondant : (i) **d'une part** ...
  (ii) **d'autre part** ..." (both).
- **IRPA 98.2**: EN "The regulations **may** provide for ..." vs FR "Les règlements
  **régissent** ... et **portent notamment sur** l'obligation de se rapporter à un agent"
  (mandatory content).
- **ITA 110.6(1) "qualified small business corporation share" (d) and (f)**: EN uses bare
  relative references, "subparagraph (i)", "clause (B)", "subparagraph (ii)", "clause (A)".
  Under the federal convention these point inside (d) and (f) themselves. FR says explicitly
  c)(i), c)(ii)(B), c)(ii), c)(ii)(A).
- **Criminal Code s. 2 and others, "includes" vs exhaustive FR definitions** (13): "public
  place", "peace officer", "property", "valuable security", "military law", "municipality",
  "writing", "guardian", "theatre", "document of title to goods/lands", "territorial
  division", "testamentary instrument", "counterfeit money". EN definitions are open; FR
  definitions are closed. Under *Daoust*, the shared (narrower) FR meaning would govern.
- **ITA 127.491(1) "qualified verification firm" (c)**: EN "independent of ... (i) the
  taxpayer, or (ii) the qualified validation firm" vs FR "respecte les conditions suivantes"
  (both).
- **Bank Act 223(2) and 803(2)**: EN "other than a bank in respect of which the Minister has
  specified that subsection 378(1) no longer applies" vs FR "autre qu'une banque visée par le
  paragraphe 378(2)" (different classes of bank).

---

## 3. Confirmed divergences: other federal Acts (from the all-Acts pass)

| # | Provision | EN | FR | Which / effect |
|---|---|---|---|---|
| X1 | **Global Minimum Tax Act, s. 47(1) "qualified person", para. (b)** (G-3.3) | "... subject to a deductible dividend regime, a dividend recipient described in any of paragraphs **21(1)**(a) to (c)" | "... d'un bénéficiaire du dividende visé à l'un des alinéas **20(1)**a) à c)" | 21(1) is the deductible-dividend rule and 20(1) is the flow-through rule. FR is wrong. This is live Pillar Two law. |
| X2 | **Customs Tariff 26(1)(a)(i.9) and 27(1)(a.9)** (C-18.3) | "in the case of a complaint filed under subsection **23(1.093)**, the goods that are entitled to the **Iceland** Tariff ..." | "... plainte déposée en vertu du paragraphe **23(1.09)** ... tarif de l'Islande" | 23(1.093) is the **Peru** complaint provision and 23(1.09) is Iceland. EN is wrong. |
| X3 | **Accessible Canada Act 54(1)(a)** (A-0.6) | "for the purposes of subsection **5(1)**" (s. 5 has no subsections) | "pour l'application du paragraphe **51(1)**" | EN is wrong (51(1) is the accessibility-plan duty). |
| X4 | **Controlled Drugs and Substances Act 14(9)(b)** (C-38.8) | "order of forfeiture ... made under subsection 16(1) or **17(2)**" | "... en vertu des paragraphes 16(1) ou **17(1)**" | Orders are made under 17(2); 17(1) is the application. FR is wrong. |
| X5 | **Cooperative Credit Associations Act 355.1** (C-41.01) | "Notwithstanding section **355**" (approval of share registration) | "Par dérogation à l'article **378**" (ban on trust business) | FR is wrong. |
| X6 | **Canada–Nova Scotia Offshore Petroleum Resources Accord Implementation Act 183.26(1)(b) and 183.27(1)** (C-7.5) | "regulation made under section **183.25**"; "regulations made under ... subsection **183.3(3)**" | "article **188.25**" (does not exist); "paragraphe **183.3(2)**" (an order power, not a regulation power) | FR is wrong in both. |
| X7 | **Canada–Newfoundland and Labrador Atlantic Accord Implementation Act 72(2)** (C-7.8) | "Subject to subsection (3) and section **73**, the term of an exploration licence shall not exceed nine years ..." | "Sous réserve du paragraphe (3) et de l'article **70** ..." | s. 73 extends the licence while drilling continues; s. 70 sets terms and conditions. FR is wrong, and under FR the s. 73 extension is not expressly preserved. |
| X8 | **National Defence Act 202.162(3)** (N-5) | "sections **202.15** and 202.21 apply" | "les articles **205.15** et 202.21 s'appliquent" (205.15 does not exist) | FR typo. |

Probable (non-core): Insurance Companies Act 945(3), EN "contravenes subsection 927(4)" vs FR
"927(1)" (EN matches the major-shareholder fact pattern). Further clerical errors: EN "20(l)" in
E-3.1; EN "491.l" in S-14.5 9(1); EN formula in I-21.8 14.1(2) truncated ("Previous Year Nominal"). Not reviewed: about 50 further non-core reference
candidates and all non-core number and date candidates (files `work/all_candidates.jsonl`,
`work/all_ref.txt`).

---

## 4. Legal effect, and what courts and Justice have said

- **Legal rule.** Both versions are equally authoritative: Charter s. 18(1) and Official
  Languages Act s. 13 (s. 7 for regulations). Under *R. v. Daoust*, 2004 SCC 6, paras. 26-31,
  courts first look for a shared meaning: the plain version if one is ambiguous, otherwise
  normally the narrower. They then check it against Parliament's intent.
- **Clear errors.** For most items here (R1, R3–R9, X1–X8, and the clerical list), one version
  is internally incoherent: it cites an empty or nonexistent target, or the wrong program. A
  court would very likely adopt the coherent version as Parliament's intent. Even so, a
  taxpayer reading only the French text of ITA 212(1)(r) or 273(2)(f) reaches the opposite
  operative result. That is a live defect for the Legislative Services Branch (MSLA program,
  or s. 27(c) correction for pure typos).
- **Genuinely contestable items.** These are C1 (ITA 273(2)(f)), M1 (EI 19(1)), M3 (ITA
  164(1.2)), N1 (ITA 122.51(2)) and R2 (ITA 260(6.1)). Both readings are coherent, so *Daoust*
  step 1 could pick the narrower FR version (C1, M1, M3) or require resort to legislative
  history (N1: the 2006 amendment changed only the EN text).
- **Prior notice.**
  - Justice's own consolidation flags N1 ("[devrait être 21 663 $ ...]").
  - None of the 12 top items appears in the Justice Laws corrections report for 2015-2025,
    which was read in full.
  - I found no case law or amending bill for any of them. That search was limited (two
    targeted bill searches; CanLII was inaccessible to the agent), so it is a weak negative.
  - *Yellow Point Lodge*, 2020 FCA 195 dealt with the same "peut"/"shall" pattern in another
    ITA provision.
  - *Tabingo*, 2014 FCA 191 dealt with IRPA 87.4 but could not be checked for the
    "au"/"before" point.

---

## 5. Lean 4 formalisations

The files are in `lean/Formal/CanadaBilingual/`. Each one was checked
with `lake env lean <file>` and compiles with no errors and no `sorry`. Imports are minimal
(NormNum, Linarith, Ring, `Rat` order); two files are pure Lean core.

| File | Divergence | Main theorems |
|---|---|---|
| `ITA_273_2_f.lean` | C1, AND vs OR | `versions_disagree`: for a typical account (mailing address + self-cert + documents, no power of attorney), `mustTreatAsResidentEN = false` and `mustTreatAsResidentFR = true`. `fr_implies_en`. `disagree_iff`. `count_disagreements`: the versions disagree on 24 of the 64 fact patterns. |
| `ITA_212_1_r.lean` | R1, 56(1)(q) vs 56(1)(g) | A $10,000 RESP educational assistance payment to a non-resident: Part XIII tax under (r) is $2,500 (EN) vs $0 (FR). `disjoint`: no payment is caught by both versions. |
| `ITA_122_51.lean` | N1, $21,663 vs $17,419 | At adjusted income $20,000 with A = $1,000, the supplement is $1,000.00 (EN) vs $870.95 (FR). `B_differs_on_band`: for every income in (17,419, 21,663), EN B = 0 < FR B. `B_FR_ge_B_EN`. |
| `ITA_133_9.lean` | N3, formula sign | Concrete D = 17,500 (EN) vs 22,500 (FR). `gap`: D_FR − D_EN = N/2. `agree_iff`: the versions agree iff N = 0. `artoh_gap`. |

Modelling assumptions are stated in each file header: statutory base amounts (indexation not
modelled), the facts that the clauses test, and condition (ii) of 212(1)(r) taken as
satisfied. Per the Limits section of NONTECHNICAL.md, each theorem is a statement about the
encoded reading of the text, not a claim about how a court would rule.

---

## 6. Method and reproducibility

- **Data.** Individual raw files only, no clone: 7 core instruments × 2 languages = 58 MB in
  `data/`. The all-Acts pass streamed each file pair and deleted it after use.
- **`src/align.py`.** Aligns provisions by structural labels: section, subsection, paragraph,
  subparagraph, clause, subclause, then definitions keyed by the English term (the EN defined
  term, or the parenthetical EN equivalent in FR), then formula variables. Repealed
  definitions are skipped. Where child label sets differ, it compares the whole subtree and
  records the restructuring.
- **`src/facts.py`, `src/refs.py`.** Deterministic extraction:
  - numbers: EN/FR digit grouping, decimal comma, "$"/"%", spelled-out numbers including
    "quatre-vingt-dix", "vingt et un", ordinals and "million";
  - dates canonicalised so that "after D" ≡ "on or after D+1" (including FR
    "postérieur au", "antérieur au" and month-year forms);
  - comparators with narrow negation handling;
  - cross-references parsed as chains (`147(2)(k)(vi)` ≡ `147(2)k)(vi)`), with relative
    references resolved against the provision path and list continuations inherited.
- **`src/check.py`.** Emits candidates. A reference candidate requires an EN-only target and an
  FR-only target that differ in exactly one label. It is auto-dismissed when the parent of the
  differing label is a restructured provision (for example, EN 147(2)(k)(vi) = FR
  147(2)k)(iv)).
- **Other checks.** `src/conn.py` (and/or of enumerations), `src/modal.py` (may/shall,
  negation), `src/defcheck.py` and `src/defscope.py` (definitions), `src/formulas.py`.
- **Review helpers.** `src/review.py`, `src/numdump.py`, `src/datectx.py`, `src/show.py`,
  `src/jshow.py`.
- **Re-run.** `python3 -I src/align.py data/eng/X.xml data/fra/X.xml work/X.jsonl X`, then
  `python3 -I src/check.py work/X.jsonl`. For all Acts, run `src/batch.sh`, then
  `CAND_OUT=work/all_candidates.jsonl python3 -I src/check.py work/all/*.jsonl`.

**Caveats.**
- The XML is Justice's consolidation. Consolidations are evidence of the law (Legislation
  Revision and Consolidation Act, s. 31), but I did not check the original annual statutes,
  so some errors may be consolidation errors rather than enactment errors. Item N1's own note
  points to S.C. 2006, c. 4, s. 70(2).
- "Confirmed" means read and judged in both languages by this agent. A bilingual legal expert
  should review before any external claim (limit 8 in NONTECHNICAL.md).
- Justice Canada was not contacted, as instructed.
