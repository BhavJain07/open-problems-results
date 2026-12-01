# Adversarial audit: two-planar-chi (Theorems A, B, C, lemmas)

Auditor: independent agent, 2026-11-30. Scope: `WRITEUP.md`, `STATUS.md`, `STATUS_CHECK.md`, results/, certs/.
I wrote my own 2-planarity decision procedure **before** reading `scripts/draw_enum.py`. All of my code and outputs are in this directory. I used at most 2 threads, and the f = 32 job was left untouched.

## Verdicts

| Claim | Verdict |
|---|---|
| Lemma 1: K₈ − e is not 2-planar | **CONFIRMED** (independent enumerator; simple drawings, via PRTT) |
| K₈ − P₃ and K₈ − 2K₂ are 2-planar | **CONFIRMED** (independent enumerator finds drawings; they are planarity-checked) |
| Theorem A: no 8-chromatic 2-planar graph on ≤ 14 vertices | **CONFIRMED, with CAVEATS** (all 38 tested graphs independently re-decided as not 2-planar; the generation stages are only spot-checked) |
| Theorem B: optimal 2-planar graphs with ≤ 30 faces have χ ≤ 6 | **CONFIRMED for f ≤ 28** (independent colourer). f = 30 not re-run. Minor citation fix needed. |
| Theorem C: P₁₃ is the unique χ_c = 7 map (3-connected, Δ* ≤ 5, n ≤ 13) | **CONFIRMED** (independent colourer reproduces every histogram exactly; plantri is shared trust) |
| Corollary: G(P₁₃) is 2-planar, χ = 7, α = 2, ω = 5, 50 edges | **CONFIRMED** |
| Novelty of P₁₃ as a 3-connected Plummer–Toft-tight example with Δ* = 5 | **NOT FOUND in the literature.** It looks new. Caveats below. |
| Novelty of Theorem A / B | **NOT FOUND in the literature** (modest computational results) |

No claim is REFUTED or DISPUTED.

## 1. Independent 2-planarity procedure

### 1a. First attempt: SAT/CEGAR (`kp_cegar.py`), abandoned for scale
- **Encoding.** Every edge is subdivided into k segments, and Boolean variables say which segment pairs cross. Each segment is crossed at most once, so an assignment fixes the planarization.
- **Cuts.** Exact Kuratowski cuts in the style of Buchheim et al. 2008: if all the dummies R′ in a Kuratowski subdivision K are present, then some other pair of K's segments must cross. Clauses are also closed under images by Aut(G).
- **What it decided.** It got the 1-planar cases right: K₅ and K₆ yes, K₇ no, K₄,₄ yes, K₄,₅ no.
- **Where it failed.** It did not find a 2-planar drawing of K₇ within 10 minutes. This matches the authors' experience with `kplanar_sat.py`, so I dropped it.

### 1b. Main tool: `kp_edgeins.py`, an edge-insertion DFS
This is a different decomposition and a different codebase from `draw_enum.py`.
- **Search.** Edges are inserted one at a time, depth-first. The map is stored as a dart array with crossing dummies.
- **Memoisation.** States are memoised at every edge level by a 160-bit BLAKE2 hash of a labelled canonical code. The code identifies mirror images, and its start dart is fixed by the labels.
- **No shortcuts.** There is no starting triangle and no vertex-level batching.
- **Routing.** It uses the same topological principle as the authors: faces of a connected map are discs, so a route is fixed by its start corner, the sequence of crossed pieces, and its end corner.
- **Modes.** `simple` mode: adjacent edges don't cross, and two edges cross at most once. This is WLOG for k ≤ 3 by Pach–Radoičić–Tardos–Tóth (PRTT). `general` mode allows any crossings except self-crossings, so it does not rely on PRTT.
- **Positive answers** are re-verified by an Euler-characteristic check on the rotation system plus a Boyer–Myrvold planarity test of the planarization (`planarity` package).

**Validation.** All results match the literature (logs: `t2.py`/`t4.py`/`t5.py` runs, `t5.log`).

| Instance | k | Expected | Got | Time |
|---|---|---|---|---|
| K₅, K₆ | 1 | yes | yes | <0.1 s |
| K₇ | 1 | no | no | 0.1 s |
| K₄,₄ / K₄,₅ | 1 | yes / no | yes / no | 0.2 s |
| K₃,₆ / K₃,₇ | 1 | yes / no | yes / no | 0.5 s |
| K₇ | 2 | yes; exactly **2** drawings (ABKS) | yes; **2** unlabelled drawings, both with 9 crossings (= cr(K₇)) | – |
| K₈ | 2 | no (ABKS) | no | 12.5 s |
| K₄,₆ | 2 | yes | yes | <0.1 s |
| K₅,₅ | 2 | no (ABKS) | no | 406 s |
| K₄,₇ | 2 | no (ABKS) | no | 641 s |
| G(P₁₃), 50 edges | 2 | yes | yes, verified | 30 s |
| K₈ − P₃, K₈ − 2K₂ | 2 | yes | yes, verified | 1 s, 6 s |

### 1c. Re-decisions
- **K₈ − e: NOT 2-planar** (simple mode, 12.5 s). The search dies at the same point as for K₈. With the greedy order the missing edge is the last one, so no drawing of K₈ minus its last edge exists.
- **A general-mode (non-simple) run** for K₈ − e did not finish within 10 minutes, so dropping the PRTT assumption is not independently covered. PRTT is a standard published lemma, so this is acceptable.
- **All 38 candidate graphs K_a ∨ H** (a = 3: 1 graph; a = 2: 4; a = 1: 33): **NOT 2-planar**, all 38/38, in simple mode. Each took 14–34 s, 677 s in total (`cand_simple.jsonl`). This agrees with `draw_enum.py` on every graph.
- **Small obstructions (new information).** In every case the search dies on a small prefix subgraph. Hence each of the 38 graphs contains one of **14 non-isomorphic non-2-planar subgraphs** (`dead_prefix_classes.json`):
  - 11 classes have 9 vertices and 29–31 edges, i.e. K₉ minus 5–7 edges;
  - the other three have (10, 32), (11, 36–37) and (12, 42) vertices and edges.
- **Order check.** Each of the 14 was re-decided with the greedy order and two random connected vertex orders (`recheck_simple.jsonl`). 41 of the 42 runs say not 2-planar, taking 13–998 s. The one exception is the second random order for class 11 (11 vertices, 37 edges), which hit its 1200 s limit without an answer; the other two orders for that class say not 2-planar. No run found a drawing.
- **Consequence for the authors.** The critical-graph filter "contains K₈ − e" could be strengthened to "contains one of these small graphs". The non-2-planarity of the 38 graphs is therefore a local phenomenon (≤ 12 vertices) and is cheap to re-certify by any third tool.
- **Extra cross-check for 15 of the 33 a = 1 graphs.** These have exactly 60 = 5n − 10 edges on n = 14. Förster–Kaufmann–Raftopoulou (arXiv 2108.00665) give that a simple optimal 2-planar graph is a 3-connected pentangulation plus pentagrams. For n = 14 the pentangulation would have f = (2n − 4)/3 = 8 faces. Its dual would then be a 3-connected 5-regular planar graph on 8 vertices, and none exists (OEIS A308489 starts at 12). So these 15 graphs are not 2-planar on theoretical grounds as well.

### 1d. Review of `draw_enum.py`, read after my tool was finished
- The routing, the simple-drawing crossing test (`set(D.edges[g]) & {u,v}`, `used`, `ncross < k`) and the exact-tuple canonical codes (no hashing) look correct.
- Starting from an uncrossed triangle is WLOG for simple drawings, because adjacent edges never cross.
- Every stored drawing passes an Euler check.
- I found no bug.
- Shared assumptions between their tool and mine:
  - **PRTT** (simple drawings suffice);
  - **the disc-face routing principle.**
- So the two tools are independent implementations within one paradigm (exhaustive drawing enumeration), not independent methods. A SAT method would have been fully independent, but neither the authors nor I could make one scale.

## 2. Gallai / Kostochka–Yancey case analysis (`gallai_recheck.py`)
I re-derived the case split from scratch:
- a + Σk_i = 8, with k_i ≥ 3;
- h_i ≥ 2k_i − 1, and h_i odd when k_i = 3;
- KY lower bound when k_i ≥ 4;
- cross-part edges h_i·h_j;
- Pach–Tóth bound 5n − 10.

**Result.** 9 configurations survive. They are the authors' 8 plus **n = 8, a = 8 (G = K₈)**. The WRITEUP table starts at n = 9 and never mentions K₈, so this is a **minor presentational gap** (K₈ ⊇ K₈ − e handles it). All edge ranges for e(H) match:

| (n, a) | (10,5) | (11,4) | (12,3) | (13,2) | (13,3) | (14,1) | (14,2) | (14,3) |
|---|---|---|---|---|---|---|---|---|
| e(H) range | 5 | 11 | 19–20 | 29–32 | 22 | 41–47 | 32–35 | 24 |

**Logic checked by hand:**
- A minimal 8-chromatic subgraph is edge-critical, so Gallai's 2k − 1 theorem and KY apply.
- The join decomposition is along complement components; parts are critical and the k_i add.
- k_i = 2 is impossible for a part with connected complement.
- Restricting to critical H is valid directly, because G is critical. The WRITEUP's "smaller n already handled" argument is not even needed.

**Prune predicates P1–P3 of `prune_a1.c`.** Each is sound:
- **P1:** a 7-set spanning ≤ 1 edge of T gives K₇ − e ⊆ H, hence K₈ − e ⊆ G.
- **P2:** χ(H) ≤ (s − 7) + (13 − s) = 6.
- **P3:** e(K₁ ∨ H[S]) > 5(s + 1) − 10.

They are applied to geng's intermediate graphs, which are induced subgraphs of the output. The degree window 1 ≤ deg_T ≤ 6 follows from δ(H) ≥ 6 and connectivity of T.

**The 38 tested H** (`check_H.py`, pysat/CaDiCaL), for every graph:
- χ(H) = 8 − a;
- H is edge-critical;
- H contains no K_{8−a} − e;
- H has connected complement;
- e(G) matches the claim;
- all 38 are pairwise non-isomorphic.

**Not re-run:** the geng + `kcol` generation stages:
- a = 2, h = 12: about 425M graphs;
- the 60-slice a = 1 prune run;
- the a = 2, h = 11 and a = 3 enumerations.

These rest on nauty, the authors' `kcol`, the brute-force soundness test of the hook, and the `geng -u` recount. I built an independent graph6 colourability filter (`bin/g6_notcol`) but did not have the budget to push all of these through it. **This is the main remaining caveat on Theorem A.**

## 3. Theorem B (`bin/cyc_chi`, my own C colourer)
- **Colourer.** It reads planar code, traces faces, builds the face-clique graph and computes χ exactly.
- **f = 12…28.** On the authors' stored `results/pent_f*.pc` it gives exactly the same χ histograms. Max χ = 6, and at f = 28 there are 5 maps with χ = 5 and 3912 with χ = 6. All faces are pentagons.
- **Map counts.** 1, 0, 1, 1, 6, 14, 96, 518, 3917, 29821 for f = 12…30. These equal **OEIS A308489** (3-connected 5-regular planar graphs), the duals.
- **f = 30** (29,821 maps) was not recoloured; it rests on `kcol` only.
- **Citation fix.** In the non-simple setting, BKR's Theorem 1 allows non-simple, non-3-connected skeleton faces. The statement "simple optimal 2-planar ⇒ crossing-free **3-connected** spanning pentangulation" comes from **Förster–Kaufmann–Raftopoulou (arXiv 2108.00665, footnote 3: "3-connectivity derives from the fact that the graph is simple")**. The WRITEUP should cite FKR for 3-connectivity, since BKR alone does not give it.

## 4. Theorem C and P₁₃
**P₁₃ directly** (pure Python, no project code):
- Rotation system gives V − E + F = 13 − 20 + 9 = 2.
- Faces: 4 pentagons and 5 quadrilaterals. The graph is 3-connected (every 2-set removed leaves it connected).
- Degrees: twelve 3s and one 4.
- G(P₁₃) has 50 edges, **α = 2** and ω = 5. The stored 7-colouring is proper.
- So χ(G(P₁₃)) ≥ ⌈13/2⌉ = 7 and ≤ 7, giving **χ_c(P₁₃) = 7** ✓.
- My enumerator also finds a 2-planar drawing of G(P₁₃). It is 2-planar by construction anyway: pentagram in each pentagon, crossed diagonals in each quadrilateral.

**Exhaustive search** (`cyc_chi_n11_13.txt`): `plantri -pc3 -f5 n | bin/cyc_chi` for n = 4…13.
- It reproduces the authors' χ histograms **exactly** for every n, including n = 13:
  - 80,495,824 maps;
  - χ histogram 3:8, 4:5,507,056, 5:65,205,042, 6:9,783,717, **7:1**;
  - the single χ = 7 map sits at the same index, 43516206, with the same rotation.
- Runtime was 376 s.

**Checks on the generator:**
- `plantri -pc3 n` totals for n ≤ 12 equal **OEIS A000944**: 1, 2, 7, 34, 257, 2606, 32300, 440564, 6384634.
- My own face-size filter applied to `-pc3` output gives exactly the `-f5` counts for n ≤ 12 (43 maps over n = 4–7, then 249, 2473, 29846, 394498, 5528006). So `-f5` means "max face ≤ 5" as assumed.
- For n = 13 the total 80,495,824 rests on plantri alone. No OEIS sequence for Δ* ≤ 5 was found.

**"Smallest" claim and MathWorld.** MathWorld lists the numbers of polyhedra with χ_c = Δ* + 2 for n ≤ 10 as 1, 1, 3, 18, 129 (n = 6…10). I recomputed the 3-connected maps with **Δ* ≤ 4** and χ_c = 6 and got exactly 1, 1, 3, 18, 129. So all of MathWorld's tight examples have Δ* = 4, and none contradicts P₁₃ being the smallest Δ* = 5 example.

## 5. Novelty
**P₁₃.**
- **DHHKN** (arXiv 1603.06722, EJC 2021): the quote is confirmed: "we do not know of any tight example with maximum face size greater than four."
- **Czap–Horňák–Jendrol'**, survey, DMGT 41 (2021) 5–38: the Plummer–Toft tight family shown has Δ* = 4, and there is no Δ* = 5 example.
- **Jendrol'–Soták** (arXiv 2009.10436): only χ_c ≤ 8 is cited for Δ* = 5.
- **Hebdige–Kráľ** (1501.06624): no example.
- **Tilley–Wagon–Weisstein** (2409.11249): 3-connected facially complete graphs are only K₄, the prism and wheels, so no Δ* = 5 tight example has 7 vertices.
- **MathWorld:** see §4.
- **Semantic Scholar citers** of DHHKN and of Plummer–Toft: none gives a Δ* ≥ 5 tight example.
- **Without 3-connectivity**, χ_c = 7 at Δ* = 5 is classical: 7-vertex facially complete 2-connected graphs exist.
- **Verdict:** P₁₃ appears to be the first known 3-connected plane graph with Δ* = 5 attaining Plummer–Toft (and Borodin's ⌊3Δ*/2⌋) with equality, and it is the unique one with ≤ 13 vertices.
- **Not accessed:**
  - Plummer–Toft 1987 original (403);
  - Borodin's 2013 survey;
  - full texts of Enomoto–Horňák–Jendrol' and Horňák–Zlámalová;
  - Weisstein's unpublished GraphData searches beyond 10 vertices.
- Since the result is a single small graph, an expert (e.g. Kráľ, Horňák, Jendrol') should be asked before any claim. Claim it as "no example found in the literature", not "new".

**Theorem A / B / Lemma.**
- No prior work on 8-chromatic 2-planar graphs, small critical 2-planar graphs, or colouring optimal 2-planar graphs was found. MathOverflow 346655 is unanswered. Karpov 2023 has no computational content.
- "K₈ not 2-planar" is ABKS 2020. "K₈ − e not 2-planar" was not found stated anywhere; it is a small new observation.
- Theorem B is equivalent to cyclic colouring of 3-connected pentangulations, where only χ_c ≤ 8 is proven, so it is consistent with Plummer–Toft at Δ* = 5.

## 6. Issues and recommendations
1. **(Minor)** The Theorem A table omits n = 8 (G = K₈). Add it.
2. **(Minor)** Cite FKR 2021 for 3-connectivity of the pentangulation of a simple optimal 2-planar graph. BKR's Theorem 1 alone allows non-simple faces.
3. **(Caveat)** The generation stages of Theorem A were not re-run here, only their logic and outputs. Recommended:
   - re-run the a = 2, h = 11/12 stages through an independent colourer (e.g. `audit/bin/g6_notcol`);
   - re-run one or more a = 1 slices without the hook (plain geng, then post-filter) to compare.
4. **(Caveat)** Both drawing enumerators rely on PRTT (simple drawings suffice). My general-mode run for K₈ − e did not finish in 10 minutes.
5. **(Improvement)** The 14 small obstruction graphs make the non-2-planarity of all 38 candidates checkable on graphs of ≤ 12 vertices. Consider stating Theorem A's final step as "each candidate contains one of 14 listed non-2-planar graphs".
6. **(Caveat)** f = 30 of Theorem B and the f = 32 run rest on `kcol` only.
7. Novelty of P₁₃: see §5. Do not post without expert confirmation.

## Files
- `kp_edgeins.py`: independent enumerator.
- `kp_cegar.py`: SAT/CEGAR attempt.
- `run_candidates.py`, `cand_simple.jsonl`: the 38 re-decisions.
- `classify.py`, `dead_prefix_classes.json`, `recheck_classes.py`, `recheck_simple.jsonl`: small obstructions.
- `gallai_recheck.py`, `check_H.py`.
- `cyc_chi.c` / `bin/cyc_chi`, `cyc_chi_n11_13.txt`: Theorem B/C recolouring.
- `g6_notcol.c`.
- `t*.py`, `t5.log`: validation runs.
