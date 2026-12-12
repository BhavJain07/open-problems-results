# Status / prior-art check: is UEB, as implemented in liblouis, unambiguous?

Date: 2026-12-12. Sources: the liblouis GitHub tracker (read with `gh`, 288 issues and PRs mention "UEB"), the liblouis test suite at HEAD (f73a… of 2026-12-03; its tables are identical to release 3.40.0, 2026-11-30), web searches, the BANA GCEBT status report, and the ICEB rulebook (*Rules of Unified English Braille*, 3rd ed. 2024). The searches were not exhaustive. Journal databases (JVIB, ICCHP proceedings) were searched only through general web search.

## liblouis tracker

- **#1239 (closed 2022-08-29)**, "Punctuation/contraction ambiguaties in the UEB grade 2 tables": `.count` and `discount` both gave `⠲⠉⠨⠞`. This is the only tracker report I found that uses a forward collision (two print strings, one braille string) as a bug criterion. It was a single ad hoc example and was fixed.
- **#892 (open since 2020)**, back-translation: a period before a letter makes the back-translator use a wordsign (`e.g` → "e.go"), and a semicolon after blocks one. This is our class B1 below; it is known.
- **#1606 (open, 2024)**, engine back-translation problems around two-cell punctuation (`:)` → "con)", `https://` → "httpscc//"). BANA cites the same case.
- **#2133 (open PR, 2026-10)**, "UEB Compound Bridging" (Rule 10.11.1). It adds 49 `sufword` exceptions found by scanning a Wiktionary compound dataset. Systematic work on contractions across compound or syllable boundaries is therefore **already under way**, so we do not pursue that class.
- **#2181 (open PR, 2026-11)** makes the curly-apostrophe rules forward-only, because back-translation picked between duplicated rules by definition order (motivated by louis-rs, a Rust reimplementation). This bears on our "typographic" class T, which is a deliberate many-to-one mapping.
- **#2038 (closed 2026-07)** replaced redundant shortform match rules. **#1996 (closed 2026-05)** "Fixed grade 2 letter combinations expanding in the middle of words".
- Searches for "shortform", "10.9.7", "10.9.8", "grade 1 indicator", "ambiguous", "collision", "round trip", "BLS", "FRS", "blinds" and "enough's" found **no issue about the missing grade 1 indicators for shortform letter sequences**, and none about `en's`/`enough's`, the `○` shape colliding with ed+for, or Greek letters colliding with final-letter groupsigns.

## liblouis test suite

- `tests/braille-specs/en-ueb.yaml` (4,733 lines) holds the rulebook examples, with **254 `xfail`** entries (known non-conformance). The 10.9.7-10.9.8 examples there (`gd`, `lr`, `Blvd`, `LLC`, `Grtsamada`, `BLCUP`, the text-message example) **pass**. They pass because each sequence is listed individually as a `contraction` rule in `en-ueb-g2.ctb` (about 250 such entries), not because a general rule implements 10.9.7-10.9.9.
- `en-ueb-g2-dictionary_harness.yaml` holds 106,596 words with expected braille in both directions. 101 entries are `xfail`, among them **Bedford, Benghazi and Genghis (backward)**, i.e. known round-trip failures. The cause of those failures (the `○` shape sign and the private-use math markers U+F320/F321 share cells with ed+for and en+gh) is not stated anywhere we found.

## BANA (most important prior art)

**BANA General Committee on Electronic Braille Translation, "Summary of Progress and Remaining Challenges in UEB Electronic Braille Translation" (April 2026)**, section "Shortforms in Longer Words". It reports "incomplete application of UEB §10.9.8" in liblouis-based screen readers (JAWS, NVDA, TalkBack). Its two examples are `Bldg.` (handled, "because this specific symbols-sequence has been programmed") and `Selvas BLV` (shown as `⠠⠠⠃⠇⠧` without the grade 1 indicator). It recommends "a global fix to follow UEB §10.9.3C and §10.9.8 … rather than trying to correct for each potential new affected sequence."

**So the existence of this defect class is known to BANA, from two examples.** What we add:
1. an exhaustive measurement of it (every lowercase or capital letter string of length ≤ 4, the dictionary, and ISO codes);
2. the stronger fact that it makes liblouis' forward map **non-injective**, with 1,116 dictionary-scale collision pairs and real-word pairs (`aflight`/`afterlight`, `BLS`/`BLINDS`, `FRS`/`FRIENDS`, `GDS`/`GOODS`);
3. rule-level ambiguities in UEB itself (`en's`/`enough's`; Greek letters vs. final-letter groupsigns), which are not liblouis bugs;
4. a Lean model that proves the collisions and proves that a 10.9.7-10.9.8 indicator rule restores injectivity on a finite domain.

## Literature

- No published exhaustive or dictionary-scale collision (non-injectivity) search over liblouis tables, in any language, was found. OSS-Fuzz and the tracker's sanitizer reports (#1763, #2218, #2221) are about memory safety, not translation correctness.
- Back-translation accuracy: no controlled quantitative study of liblouis UEB back-translation was found. BrailleBench (arXiv 2608.27268, 2026) uses liblouis back-translation only as a diagnostic and notes that it is context-sensitive. BrailleLLM (arXiv 2510.18288) and the Korean evaluation (arXiv 2607.11893) are neural-model papers.
- Formal and automata treatments: Millen (1970), *Finite-State Syntax-Directed Braille Translation* (DOTSYS II); Cleave (1955, MT journal) on mechanical contraction; a 1985 City University thesis that uses ATNs; Sullivan and Duxbury histories. None states or tests injectivity of a contracted code. A W3C list post (1998) notes the `/` vs. "st" overlap as a theoretical ambiguity. The UEB rulebook itself lists dual meanings (e.g. §2.4.2: `⠨⠎` is sigma or "less") and says position settles them (§2.4.3).
- Proof assistants: no Coq, Isabelle or Lean work on braille translation was found.

## Positioning

The class "liblouis omits 10.9.8 grade 1 indicators" is **known** (BANA 2026, two examples), and the bridging work (#2133) is active. Not found in the sources we searched:
(a) liblouis UEB grade 2 framed and measured as a non-injective map, with a census of collision classes;
(b) exhaustive coverage numbers for 10.9.7-10.9.9 (of the letter strings whose braille would otherwise be misread as containing a shortform, liblouis protects all 23 of length 2, 42 of 156 of length 3 and 35 of 3,266 of length 4);
(c) the specific real-word and acronym collisions (BLS, FRS, GDS, LLS, LRS, QKS, aflight, Goodwin→"Gdwin" round trip, XSS→"itss" reading);
(d) the UEB-level ambiguity `en's`/`enough's` (§10.5.2 vs. §10.6.8-10.6.9 with §2.6.4) and the Greek-letter vs. final-groupsign overlap;
(e) the symbol-vs-contraction collisions `○` vs. ed+for (Bedford/B○d) and U+F320/F321 vs. en+gh/in+gh as the cause of known `xfail`s;
(f) machine-checked proofs.
These look new as far as we could find, but the practitioner community (BANA GCEBT, liblouis maintainers) is close to this area.
