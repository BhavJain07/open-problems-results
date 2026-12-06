# Referee report on main.tex (version 2, 5 Dec 2026)

Reviewer: adversarial internal review (AI-assisted, 6 Dec 2026). The paper was not edited.

## Verdict

**Mathematically sound. Recommend minor revision, with two major items to fix before submission.**

- I found no error in any hand proof and no missing case in the reduction.
- The three generators match the paper's stated constraints.
- Every number I checked matches the logs.
- I confirmed the literature values from the primary sources: Boza v1 and v2 TeX sources, DS1.18 Table IVa, and Wu–Sun–Radziszowski (WuSR) Table 2.

The two major items:
- **Verifiability (finding 1).** For n=49, about 71,800 sub-claims rest on streamed `lrat-check` verdicts, and no proof artefact survives.
- **Novelty sourcing for R(C4,K_{1,39}) (finding 2).** Boza's table cell literally reads as an upper bound of 46. The paper's footnote resolves this, but from the wrong sources.

The rest is citation, overclaim wording and exposition.

## What was checked

**1. Hand proofs, line by line.**

| Item | Verdict |
|---|---|
| Lemma fact0 (i)–(iii) | correct |
| Lemma count (n=46): 6d−2t ≤ 45−d with 2t ≤ d gives d=7, t ∈ {2,3}; equality case when t=2 | correct |
| Lemma t2: neighbour count 1+1+0+5; perfect matching on the 5-set A_{u1} is impossible | correct |
| Derivation of M and the 46 triangles (161−23=138=3·46) | correct |
| Lemma nf (N1)–(N4), including 0 and p(u) having no neighbour in A_u, and the matching of A_7 | correct |
| Lemma inv (pair moves, D swap, 15 in-block moves) | correct |
| Lex encoding (1+400+2·399 = 1199 clauses); Prop. sound (descent) | correct |
| Lemma 49count: d ≤ 8; Δ=8 by parity; t=4 and tightness; s odd since 343+s is even | correct |
| Lemma 49cons (a)–(d) and the slot bound | correct |
| Lemma 49A, steps 1–5 (P is transitive on blocks; step 4 permutes the d-vectors; step 5 touches only B_1) | correct |
| Orbit count: {0,1,2}^8 under P, 126 = C(9,4) | correct; recomputed, and the reps equal `mvec_reps.txt` |
| Lemma 49B, Lemma 49inv, Prop. 49sound | correct |
| \|L_m\| = stab−1 + Σ{10,11,7}: min 69 (22212020), max 471 (11111111), 463 (00000000), 439 (22222222) | correct; recomputed over all 126 |
| Lemma 1.3 (μ(n) argument, both directions) | correct |
| Corollary 1.4 | correct (see minor 13); recomputed f(3..53) from the r-table: the only decreases are n=3 and n=48 |

Brute force confirms f(3..6) = 3, 2, 3, 3, and r(1)=r(2)=4.

**2. Whether the hand lemmas and the SAT encodings prove the theorems.**
- The case split is complete:
  - n=46: 7-regular, then t_v=3, then normal form.
  - n=49: s is odd, so s=1 or s≥3.
  - Case A needs only one more degree-8 vertex, and uses deg ≥ 7 only, which is a sound weakening.
  - Case B uses exact degree 7, which is justified because s=1 and Δ=8.
- Vertex 0 is chosen without loss of generality in both n=49 cases.
- The encoders match the paper:
  - `gen46.py --sym`: F1–F5 exact; 407 fixed pairs; 110 permutations.
  - `gen.py 49 7 --mode rigid --symbreak --s3 --slots`: S1, S3, S4, W, S5; S2 is skipped; atleast-7 only.
  - `gen49.py --mvec m --sym`: fixed rows, block units, slot clauses, L_m, and the variable order are all as stated.
  - The `--extra-rand` and `--emin` options are unused: every recorded invocation is `--mvec $m --sym`.
- Hashes I regenerated match the paper and records: n46v2s `9931f1ed…`, F_A `6323c9d2…f51e`, F_22212020 and F_22222222. Header counts match: 56,328/774,807, 204,328/1,218,437 and 28,728/692,076.
- `adapt2.py` accepts a node only on CaDiCaL exit 20 and an exact `c VERIFIED` line. `lrat-check.c` prints that only if it found the empty clause and no error.
- A failed coverage leads to a retry. Its children stay in `children.txt`, which only enlarges the set that must be resolved, so this is sound.

**3. Numbers.**
- `stats49.py` (read-only) reproduces every entry of Table 2 and its caption: 126/126, 95/27/4, 72,235, 1,162, 4,707/2,978, depth 7, 289.2/8.0/1.6/99.0 h, 72,241 (6 DRAT), 1,188 splits, 5,916 s.
- The audit TSVs tally as follows, with 0 failures:
  - step 7: 1,642 records (95 direct-root, 1,162+4 coverage, 288+60+16 LRAT leaves, 17 CNC leaves);
  - step 7b: 2,961;
  - step 8: 27;
  - step 10: 144 (95+30+15+4).
- The seed 3032150907 = sha256("AUDIT49-step7|ec344d31…")[:8] reproduces.
- The n=46 logs match: 216 s, 279,552 KB, 369 s, core 71,803 / 1,690,279 / 3,104,637; cake_lpr 339 s, 1,392,960 KB, 69 s.
- The witness `G_48_3-0.txt` is C4-free and 7-regular on 48 vertices.
- Literature values:
  - Boza v2: r(40)=47, r(41)=49, r(42) "/50", r(43)=51.
  - Remark 12 is quoted correctly, and its number is 12 in v2.
  - DS1.18 (24 Apr 2026): r(39) = 46–47 [WuSR/DyDz2]; r(40)=47; r(41)=49 [Boza8].
  - WuSR Table 2: R(C4,W_m) ∈ {m+6, m+7} for 38 ≤ m ≤ 43 (so 46/47 for K_{1,39}), and R(C4,W_44)=51 (Thm 3), i.e. r(43)=51.

## Findings

**1. MAJOR: the n=49 certificate cannot be re-checked without about 300 CPU-h, and 97.7% of its leaf claims rest on an unverified checker with no artefact** (abstract; §7.3, §7.5).
- The disclosure is honest and complete.
- But a referee cannot check anything: about 71,800 of the 72,235 LRAT leaves are attested only by a log line saying that a streamed `lrat-check` printed VERIFIED.
- The cubes are recorded, so the claims can be reproduced but have not been.
- *Fix (before submission):*
  - Run `recheck49_cake.py` on all remaining leaves (about 290 CPU-h, estimated in AUDIT49_REPORT.md).
  - Archive at least the compressed LRAT for the coverage statements and direct roots.
  - Then state "every record re-checked by cake_lpr". This also collapses most of §7.5.

**2. MAJOR (novelty sourcing): the m=39 cell in Boza's table literally asserts R ≤ 46** (footnote 1; sentence after Thm 1.1).
- In Boza **v1** the cell reads `\le 46`. In the same table, "≤50", "≤52", "≤54" and "≤65" are upper bounds.
- In **v2** it reads "/46", and in v2's own convention "/50", "/52", "/54" and "/65" are also upper bounds.
- Read literally, together with the lower bound 46, this says r(39)=46 was already known.
- The footnote's reading {46,47} is correct, but it is justified with Boza's abstract (which says nothing about m=39 being open) and Remark 12.
- The decisive sources are:
  - WuSR Table 2, the source Boza cites for this cell: R(C4,W_40) ∈ {46,47}, with lower bound from Construction 5 (H_45) and upper bound from [7];
  - DS1.18 Table IVa, "46–47", whose survey author is a co-author of WuSR.
- *Fix:*
  - Cite WuSR (Discrete Appl. Math. 186 (2015) 260–271) directly.
  - Say that Boza's cell (v1 "≤46", v2 "/46") appears to be a typo for a lower bound, contradicted by its own cited source.
  - Credit the lower bound 46 to WuSR (H_45), not to Boza's Remark 12.

**3. MAJOR (overclaim): the Acknowledgements say "all claims were independently re-verified by separately written code."** This is false as written:
- about 71,800 leaves were not re-verified;
- the hand lemmas are not machine-checked;
- the literature values were not checked by the audit (AUDIT49_REPORT "What remains open" 3);
- for n=46 there is no independent encoder (`gen_general.py` "mirrors gen46.py line by line").

*Fix:* "Key computational claims were re-checked by separately written code, as described in §7.4; the remaining trust is listed in §7.5."

**4. Minor (overclaim): "audit" is unqualified in several places.**
- §5 Trust base says "re-read line by line in an **independent** audit". The n=46 audit (`audit2/`) was also an AI-assisted internal session.
- The abstract, §1 and "Changes" say "audit" with no qualifier. Only §7.4 discloses that it was a separate AI-assisted session.
- *Fix:* say "internal (AI-assisted) audit" in the abstract, §1 and §5, and drop "independent".
- Also, in §7.4, "the authors did not choose it":
  - there is a single author;
  - the commit hash is author-controlled, so the seed is fixed in advance, not unchoosable.
  - Reword as "fixed in advance by a stated rule".

**5. Minor (citation): R(C4,K_{1,43})=51 is cited to [Boza24, Radz]** (§7, first paragraph).
- DS1.18 Table IVa stops at n=41 and does not state this value.
- The source is WuSR Thm 3 (R(C4,W_44)=51).
- Similarly, r(40)=47 is due to ZhaCC2 (Zhang–Chen–Cheng 2017), and r(41)=49 is attributed to Boza8 in DS1.18.
- *Fix:* cite the primary sources, and add WuSR, ZhaCC2 and DyDz2 to refs.bib.

**6. Minor (gap in exposition): Theorem 1.1, "the first sentence gives the second."**
- This yields R=46 and f(46) ≤ 7.
- f(46) ≥ 7 additionally needs r(40)=47 > 46, i.e. a C4-free 46-vertex graph with δ ≥ 6 (WuSR H_46).
- §7 does the analogous step for n=49 (k=6 fails via r(43)).
- *Fix:* add one sentence.

**7. Minor: the trust base of `cake_lpr` is slightly understated** (§5, §7.4).
- It was built locally from the release's generated assembly plus `basis_ffi.c`.
- The FFI C code, the assembler and the linker are outside the CakeML proof.
- *Fix:* state this in one clause.

**8. Minor: "a random sample of 364 adaptive-tree leaves"** (§7.5). The 16 slowest leaves are not random. *Fix:* say "348 random and 16 slowest".

**9. Minor: "60 stratified LRAT leaves (two per non-direct case)"** (§7.4). 31 cases × 2 = 62 stratified leaves, of which 60 are LRAT and 2 are CNC DRAT leaves. *Fix:* reword.

**10. Minor: the Table 2 caption says "Restarts produced 72,241 node records".** All 72,235 LRAT VERIFIED records are used. The only unused ones are the 6 DRAT records of the aborted run, plus 26 unused split records. *Fix:* reword so it does not suggest restart duplicates among the leaves.

**11. Minor (data availability):**
- The public repo `BhavJain07/open-problems-results/results/erdos-85` currently lacks `AUDIT49_REPORT.md`, `results/audit49/` and the new audit scripts. They are committed locally but not pushed.
- `10.5281/zenodo.24763264` is a concept DOI. It resolves to the latest version (record 24801640, v1.4), not to a "snapshot taken for version 1".
- *Fix:* push before submitting, and cite the version DOI.

**12. Minor: §6, "Without symmetry breaking, the formula was not solved within 54 minutes. So the certificate does depend on (F5)."** This is a non sequitur. The certificate refutes F, which contains F5, so soundness depends on Prop. sound regardless of timings. *Fix:* delete "So …" or rephrase.

**13. Minor: Corollary 1.4 proof, "Since r(42)=49, this forces m+1 ≤ 41."**
- This is correct, but r(41)=49 already forces m+1 ≤ 40, which is more direct.
- Also, "r(2) < … < r(39)" comes from the values in Boza's table, not from Remark 12, which states the inequality as a consequence.

**14. Minor (literature): missing related work.**
- Primary sources for f(n) = (1+o(1))√n (Parsons; Füredi), instead of the website.
- Erdős's original sources [Er93–Er96], which the website asks users to cite.
- [ChenZZ7] (2025 survey of C4 results, cited in DS1.18).
- SAT-based graph-search and symmetry-breaking work (e.g. Codish et al.; SAT modulo symmetries, Kirchweger–Szeider).

**15. Minor (exposition): notation clashes.**
- H means a graph in 𝒮/𝒮_m and also V∖N[0] (§7.1).
- s means the number of degree-8 vertices and also an index in B_b[s] (Lemma 49inv).
- t means an edge count and also an index B_b[t].
- m means the star size in r(m) and also the m-vector.
- F means the n=46 formula and also a generic formula (§7.3).
- *Fix:* rename, e.g. W for V∖N[0], σ/τ for indices, **m** bold for vectors.

**16. Minor (exposition):**
- §7.2 lists (S1), (S3), (S4), (W), (S5) with no (S2). Explain the gap there; (S2) is only mentioned later, in §7.6.
- In §1, "Equivalently, f(n)−1 is the largest minimum degree…" follows the monotonicity question, so it reads as if the question were equivalent to it. Move the sentence before the question.
- In footnote 1, "Boza's abstract states that the values are determined only for m ≤ 38" over-paraphrases. The abstract says he determined the eight unknown values for n ≤ 38. The same applies to "Boza … determined all values for m ≤ 38" in §1.

**17. Typo / units:**
- "279 MB" for 279,552 KiB: that is 273 MiB, or 286 MB.
- "4.1 MB" for 4,096 KB: that is 4.0 MiB.
- §4 indexes e_1…e_400 but ε_0…ε_399 and X_k for each k. Align the indices and note that there is no ε_400.
- "we" and "authors" are used for a single-author paper.

**18. Note (not a paper defect):**
- AUDIT49_REPORT's verdict says "50 sub-problem records" for the independent encoder, but the TSV has 49 (30+15+4). The paper correctly uses the TSV.
- The descent control includes m=21102021, which is not an orbit representative. That is harmless for a control, but it could be said.
