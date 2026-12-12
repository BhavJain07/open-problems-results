# RESULT: liblouis' Unified English Braille grade 2 is not injective

System under test: liblouis **3.40.0** (release of 2026-11-30, built from the tarball, UCS-4), table `en-ueb-g2.ctb`, display `unicode-without-blank.dis`. The tables are byte-identical to git HEAD f1aacd8 (2026-12-03). Rules: ICEB, *Rules of Unified English Braille*, 3rd ed. (2024).

## Answer

**No.** liblouis' forward translation into UEB grade 2 maps distinct print strings to identical braille. Almost all non-typographic collisions come from one gap. UEB Rules **10.9.7-10.9.9** require a grade 1 indicator before a letters-sequence that a reader would otherwise read as a shortform. liblouis implements this as a hand-made list of about 250 sequences rather than as a rule, so it misses nearly every sequence not on the list. Two further collisions are ambiguities in the *rules themselves*, not liblouis bugs.

## Experiments (all reproducible from `src/`)

| Search | Strings | Collision groups | of which typographic (’ vs ') | Rest |
|---|---|---|---|---|
| Dictionary (wordfreq-large ∪ /usr/share/dict/words ∪ liblouis harness, + lowercase) | 555,172 | 67 | 51 | 16 |
| Exhaustive a-z, length ≤ 5, pooled with the dictionary | 12,911,802 | 186 | 51 | 135 |
| Exhaustive over a-z 0-9 ' - . , space / ( ), length ≤ 4, pooled with the dictionary | 4,390,432 | 97 | 51 | 46 |
| Shortform substitution search over the dictionary (`collide_sf.py`) | — | **1,116 pairs** (11 with both sides dictionary entries) | — | — |

* **No collisions involve digits**: numeric mode was injective on everything we enumerated.
* Typographic collisions (curly vs. straight apostrophe, ✓/✔, μ/µ, Cyrillic ё/Latin ë, a braille character in the input vs. a contraction) are deliberate many-to-one mappings. They are excluded from the counts below.

### Collision classes (non-typographic)

1. **Shortform letters without a grade 1 indicator (Rules 10.9.7/10.9.8/10.9.9).** Real-word pairs: `bls`/`blinds`, `frs`/`friends`, `gds`/`goods`, `lrs`/`letters`, `lls`/`littles`, `aflight`/`afterlight` (both in Webster's), `grtcoats`/`greatcoats`, `wdas`/`wouldas`, `'twd`/`'twould`. Acronyms: **BLS** (Bureau of Labor Statistics) is shown as ⠠⠠⠃⠇⠎, which is exactly **BLINDS**, and liblouis back-translates "The BLS reported" to "The BLINDS reported". Likewise **FRS** = FRIENDS, **GDS** = GOODS, **LLS** = LITTLES, **LRS** = LETTERS, **QKS** = QUICKS, and `xss`/**XSS** = ⠭⠎⠎, which liblouis reads back as "itss". The class has 1,116 dictionary-scale pairs (e.g. `grter`/`greater`, `gdwin`/`goodwin`).
2. **Rule-level: `en's` and `enough's` → ⠢⠄⠎.** Rule 10.5.2 prescribes ⠢⠄⠎ for "enough's". "en" in "en's" is not "standing alone" (§2.6.3-2.6.4), so Rule 10.6.8 gives the groupsign and 10.6.9 does not apply. The letter of the rules therefore collides, although the stated purpose of 10.6.9 ("to prevent it from being misread as 'enough'") argues for ⠑⠝⠄⠎. liblouis follows the letter.
3. **Symbol vs. contraction:**
   * `○` (shape, ⠫⠿) vs. ed+for: **Bedford = B○d** = ⠠⠃⠫⠿⠙. The table gives `○` its grade 1 indicator only when it is a whole word (`contraction \x25cb`).
   * The private-use math markers U+F320/U+F321 (⠢⠣, ⠔⠣) vs. en+gh / in+gh: Benghazi, Genghis, Ingham, and the misspelling strenght. Back-translation emits the private-use code points.
   * Double prime ″ (⠶⠶) vs. gg+gg: `uggggh` = `u″h`.
   * Period and comma vs. the lower groupsigns dis and ea: `.,se` = `disease`. This is a sibling of the fixed issue #1239.
4. **Greek letters vs. final-letter groupsigns** (⠨⠑ ε/ance, ⠨⠝ ν/sion, ⠨⠎ σ/less, ⠨⠞ τ/ount, ⠨⠙ δ/ound): `δε` = `δance`, `την` = `τηsion`. §2.4.2 of the rulebook itself lists ⠨⠎ as both sigma and "less", and §10.8.1 allows a final groupsign after "a letter". This is a rule-level ambiguity for Greek-letter sequences in English context (§4.5.1). liblouis back-translates `δε` as "δance".

### Rule conformance (independent checker `src/rule10_9.py`)

Coverage of 10.9.7-10.9.9 by liblouis counts the strings whose braille, without the indicator, would be read as containing a shortform:

| Lowercase strings of length | At risk | Protected by liblouis | Violations |
|---|---|---|---|
| 2 | 23 | 23 | 0 |
| 3 | 156 | 42 | **114** |
| 4 | 3,266 | 35 | **3,231** |

The capital forms behave identically. In the dictionary there are 138 violating tokens, including **gdp/GDP** (read as "GOODp", Rule 10.9.8), blm, lrt, llm, gdpr, llvm, xbrl (10.9.9) and bldgs. Among ISO 3166/4217/639 codes, 65 of 8,775 violate, among them **BLR** (Belarus), **BLZ** (Belize), FRS, GDS and LLS. BANA's April 2026 report found the same defect class from two examples (`Bldg.`, which is handled, and `BLV`); see STATUS_CHECK.md.

### Round trips (back(fwd(w)) over 555,172 dictionary strings)

| Class | Count | Meaning |
|---|---|---|
| T typographic | 51 | ’ → ' |
| **C collision** | 370 | back gives t ≠ w with fwd(t) = fwd(w): the back-translator is not at fault. By cause: 253 shortform class (e.g. **Goodwin → "Gdwin"**, goodluck, littleton, Goodrich, quickbooks, **bls → "blinds"**), 36 private-use U+F320/F321, 19 ○ shape (**Bedford → "B○d"**), 32 symbol or Greek (μ/µ, δε → "δance"), 30 other (μm/µm, accents, shortform + 's, en's → "enough's") |
| B back-translation error | 2,744 | fwd(back(fwd(w))) ≠ fwd(w). 1,608 are undefined characters (emoji) that forward-translate to `'\x…'` escapes. 978 are a wordsign after a period (`e.g` → "e.go", `u.s` → "u.so"; known, #892). 69 are apostrophe forms (`int'l` → "int'like"). The rest are macron letters (`māori` → "moreāori") and ligatures. Only 9 are purely alphabetic. |

## Lean

`lean/Formal/Braille/UEBCollisions.lean`, checked with `lake env lean` (about 35 s, no `sorry`; `#print axioms` shows only propext, Classical.choice and Quot.sound):

* an executable model of the liblouis fragment (longest match; opcodes word, always, midword, endword, `match en`, the 10.9.3 `match` prefix rule, contraction; capital handling);
* 12 collision theorems by `decide`: gds/goods, bls/blinds, frs/friends, lrs/letters, lls/littles, qks/quicks, BLS/BLINDS, FRS/FRIENDS, GDP/GOODP, aflight/afterlight, grtcoats/greatcoats, en's/enough's;
* `uebRead`, the reading forced by Rules 10.9.1, 10.9.3(c), 10.9.5 for "good"; `violates_10_9_8_gdp` and `violates_10_9_7_gds`;
* **positive result**: `fixed_injective_on_domain` / `fixed_injective`. With the indicator rule of 10.9.7-10.9.8 added (`needsG1`, stated on print and cells, not via the reader), the UEB reading recovers every word of the 785-word domain {g,o,d,s,p}^≤4 ∪ {good·x}, so the corrected fragment is injective there. The unmodified fragment is not (`lou_not_injective_on_domain`);
* **fidelity**: `model_matches_liblouis_witnesses` and `model_matches_liblouis_domain` prove that the model's output equals the *real* liblouis 3.40.0 output (recorded by `src/lean_fidelity.py`) on all 29 witness strings and all 785 domain words.

## Limitations

* We test isolated tokens and a few sentences, without typeforms. NVDA, JAWS and other hosts may pass different modes (e.g. computer braille at the cursor).
* `rule10_9.py` models Rules 10.9.1, 10.9.3, 10.9.5 and 10.9.7-10.9.9, but not the Appendix 1 list in general (10.9.2(a)), so it under-reports.
* Rules 10.11 (bridging) and 10.12 were not audited; the open PR #2133 covers compound bridging.
* The Lean model covers only the fragment the witnesses use. Its correspondence to liblouis is established by the recorded outputs, not by verifying liblouis' C code.

## Files

`STATUS_CHECK.md`, `ISSUES.md` (draft bug reports, **not filed**), `paper/main.tex`, `src/*.py`, `data/*.json` (all raw results).
