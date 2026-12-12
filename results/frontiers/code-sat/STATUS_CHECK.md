# Status / prior-art check: satisfiability of accessibility codes

Date: 2026-12-12. The searches were web searches only (Access Board, ada.gov, DOJ archive, Google Scholar-style queries, up.codes). They were not exhaustive. Items marked [memory] were not re-verified this session.

## 1. Automated code compliance checking (ACC)

All of this work checks a **design** against the code. None of it checks the **code** against itself.

- **Fenves's decision tables and SASE (1966–1987).**
  - Fenves, Gaylord & Goel, *Decision Table Formulation of the 1969 AISC Specification* (Univ. Illinois SRS-347, 1969): https://www.ideals.illinois.edu/items/14301
  - Fenves & Wright, NBS TN 940 (1977).
  - Fenves, Wright, Stahl & Reed, *Introduction to SASE*, NBSIR 87-3513 (1987).
  - SASE checks standards for *completeness* (every combination of conditions is covered) and *uniqueness* (no two rules fire at once) of decision tables, plus connectivity and acyclicity of the provision network.
  - **This is genuine prior art for "consistency of the code itself"**, and our work is in its tradition. The difference is that SASE's logic is finite propositional logic over condition stubs. It never asks whether a set of *geometric* requirements can be met by any physical layout, and I found no SASE treatment of accessibility standards.
- **BIM rule checking.**
  - Eastman, Lee, Jeong & Lee, "Automatic rule-based checking of building designs", *Autom. Constr.* 18 (2009). This is a survey of CORENET ePlanCheck, Solibri, SMARTcodes and DesignCheck.
  - Dimyadi & Amor (2013) [memory]; Zhang & El-Gohary's NLP rule extraction (2016–17) [memory]; LegalRuleML for building codes (Dimyadi et al.) [memory]; KBIM [memory].
  - Lee et al., BIM accessibility and visibility checking (LSU repository).
  - Arias, Törmä, Carro & Gupta, constraint ASP over BIM (TPLP 2022, arXiv:2205.08572).
  - Li & Schultz, Clingo-based spatial code checking (*Spatial Cognition & Computation* 2025).
  - All of these check designs.
- **Text-level contradiction detection in codes (2025–26).** None of this work is geometric.
  - LLM plus ontology on Scottish fire clauses (DeCCAR, Strathclyde 2026).
  - Numeric-mismatch and duplicate detection in Kazakh codes (*Frontiers in Built Environment* 2025).
  - Stanford REGNET (Lau, Law & Wiederhold, 2003–06) measured similarity between ADAAG, UFAS and IBC-11 provisions.

## 2. Accessibility, solvers and legal formalisation

- **Han, Law, Latombe & Kunz (Stanford CIFE TR-123, 2000; *Adv. Eng. Informatics* 2002).** They encoded ADAAG intent and used motion planning to simulate wheelchair routes in IFC models. This checks designs.
- **Purdue (AHFE 2025).** A* search on BIM for ADA 180° turns.
- **Legal formalisation.**
  - Catala (Merigoux et al., ICFP 2021).
  - Lawsky's logic for statutes (2017) [memory].
  - Morris, s(CASP) for legislative drafting (ICAIL 2021).
  - C. Bailey (ProLaLa 2022) used Lean to find a tax-form/statute discrepancy. This is the nearest "proof assistant finds a bug in a legal text" precedent, and it is not geometric.
- **Lean, Coq or Isabelle on building codes:** none found.

## 3. Formal analysis of the ADA Standards

None found.

The closest object is the DOJ's 2008 NPRM set of hand-drawn "minimum" single-user toilet-room plans (archive.ada.gov/archive/NPRM2008/longdesc/plan1b.html etc.):

| Plan | Size | Area |
|---|---|---|
| 1B (2004 rules, out-swing) | 7'0"×5'0" | 35 ft² |
| 2B (in-swing using 603.2.3 Exc. 2) | 7'0"×6'6" | 45.5 ft² |

These plans come with no proof of minimality, and the readings they rely on are not stated.

## 4. Official guidance on the specific questions (decides "known" vs "new")

Source: U.S. Access Board, *Guide to the ADA Accessibility Standards* (non-binding), chapters 3, 4, 5 and 6.

- **Maneuvering clearance inside toilet compartments.**
  - Guide: "All other applicable door criteria, including maneuvering clearances, must be met" (ambulatory compartments).
  - Guide: "spring and gravity hinges … are not 'closers' for purposes of specifying door maneuvering clearance."
  - ICC A117.1-2017 §604.10.3 Exc. 2 (via up.codes): "Within the ambulatory accessible toilet compartment, maneuvering clearances at the door shall not be required to comply with Section 404."
  - **So the drafting problem is known by implication:** A117.1 added an exception that the 2010 ADA text lacks.
  - Not found anywhere:
    - a proof that the 2010 ADA text is unsatisfiable for these compartments;
    - the observation that it stays unsatisfiable *at the 60-in minimum depth* even under the Guide's hinge interpretation.
- **Door maneuvering clearance overlapping the WC clearance.**
  - The text is silent: the overlap lists in 603.2.2 and 604.3.2 omit door maneuvering clearance.
  - Advisory 604.3.2 forbids the *water closet* (the fixture) in the clearance.
  - The Guide (ch. 3) says clear floor spaces may overlap door maneuvering clearances. The Guide (ch. 6) says "No elements can overlap door maneuvering clearances."
  - I found **no published statement of what the strict reading would cost**, and no analysis showing that the DOJ minimum plans depend on the permissive reading.
- **Stair bottom extension height (505.10.3 vs 505.4).**
  - The Guide's figure measures height "above nosing".
  - I found no guidance on the sloped extension over the landing, and no note that the literal text is unsatisfiable. **Likely new; practically harmless.**
- **Dispenser above the grab bar.** **Known.** The Guide: "If the grab bar is 36" high … outlet at exactly 48" high." This is used as a sanity check.
- **Exactly 1/4 in change in level (303.2/303.3).** No resolution found. Trivial boundary overlap.
- **404.2.6 "width of doors".** Leaf width versus clear width is not resolved in any guide found. Practitioners use the leaf width [memory].
- **104.3** "figures are provided for informational purposes only". So a figure cannot resolve a textual ambiguity in law, although the Guide's figures show the intended reading.

## Positioning

- To my knowledge, this is the first machine-checked (SMT plus Lean) *satisfiability* analysis of an accessibility code's geometric requirements.
- It descends from SASE's completeness/uniqueness checks, lifted from propositional decision tables to quantified linear and nonlinear real geometry.
- Individual findings are graded in RESULT.md as **known** (documented by the Board or A117.1), **known by implication** (an exception added elsewhere), or **apparently new**.
