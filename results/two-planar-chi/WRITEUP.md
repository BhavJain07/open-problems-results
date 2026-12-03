# Is there an 8-chromatic 2-planar graph? Computer-assisted partial results

Date: 2026-11-30, updated 2026-12-02 (round 2). Status: **PARTIAL** (the question is still open). See `STATUS.md` for the one-paragraph summary and `STATUS_CHECK.md` for the literature check.

## 1. Statement and known bounds
A graph is *2-planar* if it can be drawn in the plane with every edge crossed at most twice. Let χ₂ = max χ(G) over 2-planar graphs G.

**Known bounds: 7 ≤ χ₂ ≤ 9.**
- Lower bound: K₇ is 2-planar (Bekos–Kaufmann–Raftopoulou 2017).
- Upper bound: 2-planar graphs are 9-colourable (Karpov, DMGT 2023).
- Edge bound: m ≤ 5n − 10 (Pach–Tóth 1997).

**Open question:** is there an 8-chromatic 2-planar graph?

## 2. Results (this work)
All results are computer-assisted. The trust base is listed in Section 6.

**Theorem A (small graphs).** Every 2-planar graph on at most **14** vertices is 7-colourable. Equivalently, an 8-chromatic 2-planar graph, if one exists, has at least 15 vertices.

**Theorem A′ (independence number 2, round 2).** No 2-planar graph on ≥ 15 vertices has α ≤ 2 (Section 4.6). Hence every 2-planar graph with α ≤ 2 has ≤ 14 vertices and is 7-colourable (Theorem A). The naive route to χ ≥ 8 via α = 2, which gives χ = 7 at n = 13 (P₁₃), is closed.
- n = 16 is confirmed by both enumerators.
- n = 15 is confirmed by both enumerators (full draw_enum re-check of all 156 learned obstructions; Section 4.6).

**n = 15, partial (round 2).** Configurations with disconnected complement: a = 3 is impossible by edge count (Lemma 5n − 11 below), and a = 2 is done (no example). Still open: a = 1 and connected complement (Section 4.7).

**Theorem B (optimal 2-planar graphs).** Every optimal 2-planar graph (exactly 5n − 10 edges) with at most 32 pentagon faces, i.e. n ≤ 50, has χ ≤ 6.
- χ = 6 is attained.
- By Bekos–Kaufmann–Raftopoulou, with the 3-connectivity statement of Förster–Kaufmann–Raftopoulou (GD 2021, arXiv 2108.00665, footnote 3; audit fix), these graphs are exactly a 3-connected pentangulation with a pentagram drawn in every face.
- f = 34 was not attempted: generation time grew about 20× per step (f=30: 2,378 CPU-s; f=32: 47,982 CPU-s), so f = 34 would need about 10⁶ CPU-s, far beyond the 3-thread / 6 h budget.

**Theorem C (face-size-5 maps).** Let P be a 3-connected plane graph with maximum face size ≤ 5 and n ≤ 13 vertices.
- If n ≤ 12, then the cyclic chromatic number χ_c(P) ≤ 6.
- If n = 13, then χ_c(P) ≤ 7. Equality holds for **exactly one** such graph P₁₃, out of 80,495,824 graphs.

χ_c(P) is the chromatic number of the face-clique graph G(P), which is P plus all face chords. G(P) is 2-planar.

**Corollary (a K₆-free 7-chromatic 2-planar graph).** G(P₁₃) has 13 vertices, 50 edges, α = 2, ω = 5 and χ = 7.
- It is 2-planar: a certificate with 25 crossings, at most 2 per edge, is checked independently.
- χ ≥ 7 is a one-line argument: α = 2 forces χ ≥ ⌈13/2⌉ = 7.
- P₁₃ is a 3-connected plane graph with Δ* = 5 and χ_c = 7 = Δ* + 2. So it meets the Plummer–Toft bound with equality (equivalently ⌊3Δ*/2⌋ = 7, Borodin's bound).
- Dvořák–Hebdige–Hlásek–Kráľ–Noel (arXiv 1603.06722) write that they "do not know of any tight example with maximum face size greater than four". We did not find P₁₃ in the literature. We have **not** done a dedicated novelty search for this side result.

P₁₃ (planar code rotation, 0-indexed; vertex 9 has degree 4, all others degree 3):
`0:1,2,3 1:0,4,5 2:0,6,7 3:0,7,8 4:1,8,9 5:1,9,6 6:2,5,10 7:2,11,3 8:3,12,4 9:4,12,10,5 10:6,9,11 11:7,10,12 12:8,11,9`
- It has 9 faces: 4 pentagons and 5 quadrilaterals. The face list is in `certs/cyclic7_P.json`.

**Small 2-planarity lemmas** (exhaustive drawing enumeration):
- **K₈ − e is not 2-planar.**
- K₈ − P₃ and K₈ − 2K₂ are 2-planar (certificates in `certs/`).
- In both 2-planar drawings of K₇, a new vertex can be joined to at most 5 (resp. 3) vertices of the K₇.

What these results do **not** give: anything about n ≥ 15. From n = 15 on, Gallai's structure theorem no longer applies, and an 8-critical graph can have a connected complement. The question stays open.

## 3. The reduction for small n (pen-and-paper; trusted)
Suppose an 8-chromatic 2-planar graph on ≤ 14 vertices exists. Then there is an 8-critical 2-planar graph G on n ≤ 14 vertices. Subgraphs of 2-planar graphs are 2-planar.

1. **Gallai (1963).** A k-critical graph with connected complement has at least 2k − 1 vertices. Since n ≤ 14 < 15, the complement of G is disconnected.
   - Let C₁, …, C_t be the components of the complement. Then G = G[C₁] ∨ … ∨ G[C_t].
   - A join is k-critical iff every part is critical, and the chromatic numbers add.
   - Write a for the number of singleton components (universal vertices). The non-singleton parts G_i are k_i-critical with connected complement, so k_i ≥ 3 and h_i = |G_i| ≥ 2k_i − 1.
   - Finally a + Σk_i = 8.
2. **Edge counting.** Use m ≤ 5n − 10 (Pach–Tóth) and the following lower bound on e(G_i):
   - h_i when k_i = 3 (odd cycles);
   - the Kostochka–Yancey bound ⌈((k+1)(k−2)h − k(k−3)) / (2(k−1))⌉ when k_i ≥ 4.
   - `scripts/gallai_cases.py` enumerates all 24 configurations with 9 ≤ n ≤ 14. Exactly 8 survive (`results/gallai_cases.json`), and in each of them **G = K_a ∨ H with H (8−a)-critical**:

| n | a | H | e(H) range | how it is closed |
|---|---|---|---|---|
| 8 | – | G = K₈ | – | not 2-planar (ABKS 2020); listed per audit |
| 10 | 5 | 3-critical, 5 vertices | 5 | H = C₅ ⊇ P₃, so G ⊇ K₈ − e |
| 11 | 4 | 4-critical, 7 vertices | 11 | the only such H contains K₄ − e (so G ⊇ K₈ − e) |
| 12 | 3 | 5-critical, 9 vertices | 19–20 | 3 critical H: 2 contain K₅ − e, 1 tested, not 2-planar |
| 13 | 2 | 6-critical, 11 vertices | 29–32 | 22 critical H: 18 contain K₆ − e, 4 tested, none 2-planar |
| 13 | 3 | 5-critical, 10 vertices | 22 | 1 critical H, contains K₅ − e |
| 14 | 1 | 7-critical, 13 vertices, connected complement | 41–47 | 925 complements T survive the prune; 33 H are 7-edge-critical; all 33 graphs K₁ ∨ H (55–60 edges) tested, none 2-planar |
| 14 | 2 | 6-critical, 12 vertices | 32–35 | 26,296 H with χ ≥ 6; 9 critical, all contain K₆ − e |
| 14 | 3 | 5-critical, 11 vertices | 24 | no 5-critical H exists |

"Contains K_{8−a} − e" means G ⊇ K₈ − e, which is not 2-planar (Lemma 1). The edge ranges actually enumerated (`edge_range` in `results/join_*.json`) contain the ranges above.

**Lemma 1.** K₈ − e is not 2-planar. We prove it twice with the drawing enumerator:
- directly, as a graph on 8 vertices;
- by trying all extensions of the two 2-planar drawings of K₇ by an 8th vertex of degree 6 (`results/k8e_unlabelled.txt`).

## 4. Computations
### 4.1 Exact 2-planarity: `scripts/draw_enum.py`
This is an exhaustive enumerator of **simple** 2-planar drawings.
- Restricting to simple drawings loses nothing: for k ≤ 3, every k-planar graph has a simple k-planar drawing (Pach–Radoičić–Tardos–Tóth 2006, Lemma 1.1). In a simple drawing, adjacent edges do not cross and two edges cross at most once.
- Vertices are inserted in a connected order, starting from a triangle or an edge. Drawings are kept as planarizations (rotation systems with crossing nodes).
- A new edge is drawn incrementally from the current corner. Each step either ends at a corner of the target vertex in the current face, or crosses a boundary segment of an allowed edge, creating a crossing node. Faces of a connected plane map are discs, so each step is unique up to isotopy.
- Labelled drawings are deduplicated by canonical form after each vertex.
- A negative answer means no drawing of the full graph survives.

**Validation** against known results (`results/lemma_validate.json`, `results/k8e_unlabelled.txt`; all match):
- 1-planar: K₃,₆ yes, K₃,₇ no, K₄,₄ yes, K₄,₅ no.
- 2-planar: K₄,₆ yes, K₄,₇ no, K₅,₅ no (Angelini–Bekos–Kaufmann–Schneck 2020).
- K₆ has a 1-planar drawing, K₇ has none.
- K₇ has exactly **2** non-isomorphic simple 2-planar drawings, and K₈ has none (both as in ABKS 2020).

An earlier version of the edge router was wrong: it failed the Euler check on K₄,₅. It was replaced by the incremental router described above, and everything was re-run.

**Positive answers** are written as certificates. They are checked by `scripts/check_drawing.py`, which does not import `draw_enum`. It checks:
- the planarization is a genus-0 map;
- every crossing is genuine;
- each edge has at most 2 crossings, independent edges cross at most once, and adjacent edges never cross;
- the edge set is exactly the graph's.

All certificates pass (`results/cert_check.txt`).

### 4.2 Join cases (`scripts/small_critical.py`)
For a ≥ 2, H is enumerated with nauty `geng -c -d(7−a) h emin:emax`. The pipeline is:
1. `kcol g6 (7−a)` (C, exact backtracking) keeps the H that are not (7−a)-colourable.
2. A Python check keeps only edge-critical H. A non-critical H contains a critical one with fewer edges, or with fewer vertices, which is a smaller n already handled.
3. Discard H containing K_{8−a} − e.
4. Decide 2-planarity of K_a ∨ H exactly. Each test takes 70–150 s.

### 4.3 The case n = 14, a = 1 (`scripts/prune_a1.c`, `scripts/run_a1.sh`, `scripts/a1_post.py`)
We generate T = complement of H: 13 vertices, connected, 1 ≤ deg ≤ 6, and 31–37 edges. The degree bound holds because δ(H) ≥ 6.

A geng `PRUNE` hook rejects an intermediate graph T_s. T_s is an induced subgraph of the final T, so each test below is sound.
- **(P1)** Some 7-set containing the newest vertex spans ≤ 1 edge. Then H ⊇ K₇ − e, so G ⊇ K₈ − e.
- **(P2)** s ≥ 9 and the complement of T_s is (s−7)-colourable. Then χ(H) ≤ 6.
- **(P3)** s ≥ 9 and e(T_s) < C(s,2) − 4s + 5. Then K₁ ∨ H[T_s] would exceed 5(s+1) − 10 edges.

P2 is what makes the search feasible: on one sample slice it cut 17.4M outputs in 170 s down to 0 in 6 s.

**Soundness test** of the hook on n = 11 (`scripts/validate_prune.py`): the hooked binary must output a superset of the plain-geng graphs satisfying the predicates on *all* subsets, and a subset of those satisfying them at the final level. It passes on two runs: n = 11, 27–30 edges (557,626 graphs, all equal: this run exercises P2) and n = 10, 10–16 edges (377,897 output = the all-subsets set exactly, while P1/P3 reject 9,981 graphs; this run exercises all three). Outputs are in `results/validate_prune.json` and `results/validate_prune_n10.json`. The prune tests were reordered (P3, P2, then P1) for a 3.6× speed-up. The output on a sample slice is unchanged, and the soundness test was run on the reordered binary.

Survivors are filtered for 7-edge-criticality, and K₁ ∨ H is then tested exactly. The search space is split into 60 resumable slices (`results/a1/`).

Result: all 60 slices finished. 925 T survive the prune, 33 of them give a 7-edge-critical H (all distinct), and K₁ ∨ H has 55–60 edges. None of the 33 is 2-planar (`results/join_a1_h13.json`; the longest test took 967 s). Every slice was re-counted with `geng -u` (`scripts/recount_a1.sh`, `results/a1_recount/`): all 60 counts match the stored outputs, so no slice was truncated by the job restarts. **Hence no 8-chromatic 2-planar graph has 14 vertices.**

### 4.4 Optimal 2-planar graphs (`scripts/gen_pent.sh`, `scripts/run_pent_kcol.sh`)
The graphs are generated as `plantri -pm5 -e(5f/2) -d f`, the duals of 3-connected 5-regular plane graphs, i.e. 3-connected pentangulations with f faces and n = 3f/2 + 2. Each is then coloured with the pentagram in every face.
- For f ≤ 28 the colouring was done both by `pentcolor.py` and by `kcol`, with identical results (f = 28: 3917 maps, χ = 5 for 5 of them, χ = 6 for 3912).

| f | 12 | 16 | 18 | 20 | 22 | 24 | 26 | 28 | 30 |
|---|---|---|---|---|---|---|---|---|---|
| maps | 1 | 1 | 1 | 6 | 14 | 96 | 518 | 3917 | 29,821 |
| max χ | 5 | 6 | 5 | 6 | 6 | 6 | 6 | 6 | 6 |

f = 32 (n = 50) was still running when this was written; it needs about 16 CPU-hours (`logs/pent_kcol.log`, `results/pent_f32_chi7plus.txt`, which lists any map with χ ≥ 7). (f = 14 gives none: a 5-regular planar graph needs at least 12 vertices, and none exists with 14 vertices — consistent with plantri.)

### 4.5 Maps with faces of size ≤ 5 (`scripts/run_f5.sh`)
The graphs are `plantri -pc3 -f5 n`, all 3-connected plane graphs with maximum face size ≤ 5, piped into `kcol pc 7` (the chromatic number of the face-clique graph).

| n | 4–7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|
| maps | 43 | 249 | 2,473 | 29,846 | 394,498 | 5,528,006 | 80,495,824 |
| max χ_c | 6 | 6 | 6 | 6 | 6 | 6 | **7** (one map) |

`scripts/cyclic7.py` re-derives P₁₃ from scratch and checks it:
- the faces, Euler's formula and 3-connectivity (networkx);
- χ = 7, using CaDiCaL via pysat (6-colouring UNSAT, plus an explicit 7-colouring);
- α = 2 and ω = 5;
- and it writes the 2-planar drawing certificate.

## 5. Certificates (`certs/`)
- `K7_2planar_drawing_{0,1}.json`: the two drawings of K₇.
- `K8-P3_2planar_drawing.json`, `K8-2K2_2planar_drawing.json`.
- `cyclic7_P.json`: rotation system and faces of P₁₃.
- `cyclic7_G_drawing.json`: 2-planar drawing of G(P₁₃).
- `cyclic7_G_colouring.json`: a 7-colouring of G(P₁₃).
- Negative results (non-2-planarity and the enumerations) have no compact certificate. They rest on the trust base below.

## 6. Trust base
- **Cited theorems:**
  - Gallai's theorem on critical graphs with disconnected complement;
  - the Kostochka–Yancey edge bound;
  - Pach–Tóth's 5n − 10 bound;
  - Pach–Radoičić–Tardos–Tóth (simple drawings are enough for k ≤ 3);
  - Bekos–Kaufmann–Raftopoulou (the structure of optimal 2-planar graphs).
- **Code:**
  - `draw_enum.py`, the main trust point for every non-2-planarity claim, validated as in Section 4.1;
  - `kcol.c` and `pentcolor.py` (colouring; they agree on f ≤ 28);
  - nauty `geng` and `complg`, and `plantri`;
  - the PRUNE hook (soundness-tested on n = 11).
- **Second enumerator (audit):** `audit/kp_edgeins.py`, written independently, re-decided all 38 graphs. In every case its search dies on one of 14 small subgraphs on 9–12 vertices (`audit/dead_prefix_classes.json`, `results/obstructions/audit14.g6`). These 14 were also re-run through `draw_enum.py` (`results/obstructions/crosscheck_drawenum.jsonl`).
- **Shared assumption (audit):** both enumerators assume simple drawings, i.e. Pach–Radoičić–Tardos–Tóth Lemma 1.1 (for k ≤ 3, a k-planar graph has a simple k-planar drawing). A general-mode (non-simple) run for K₈ − e did not finish, so this lemma is a cited theorem in the trust base, not independently re-checked.
- A SAT method was tried: `scripts/kplanar_sat.py`, SAT with lazy Kuratowski cuts. It did not finish even K₈, so there is no cross-check from it.

## 7. Caveats
- Theorem A covers only n ≤ 14. An 8-chromatic 2-planar graph, if one exists, has at least 15 vertices, and nothing here bounds it further.
- Small-n exclusions are weak evidence about χ₂. Critical graphs of large chromatic number tend to be large.
- Theorem B covers only *optimal* 2-planar graphs, which are a very restricted class.
- The novelty of P₁₃ as a Plummer–Toft-tight example has been checked only against the one remark in DHHKN. This needs a proper literature search and an expert's eye before any claim.

## 8. Reproduce
Tools live in `tools/`: geng, complg, plantri, kcol (built from `scripts/kcol.c`), `geng_prune/geng_a1`, and a venv with networkx and python-sat. To build `geng_a1`, compile nauty 2.8.9's `geng.c` with `-DMAXN=WORDSIZE -DWORDSIZE=32 -DPRUNE=prune_a1` plus `scripts/prune_a1.c`.

```
scripts/run_f5.sh 4 5 6 7 8 9 10 11 12 13      # Theorem C
./tools/plantri -pc3 -f5 13 | ./tools/kcol pc 7 7   # prints P13
./tools/venv/bin/python scripts/cyclic7.py         # P13 checks + certificates
./tools/venv/bin/python scripts/lemmas.py validate|k8minus|attach|case13
./tools/venv/bin/python scripts/k8e_unlabelled.py
./tools/venv/bin/python scripts/gallai_cases.py 14
# join cases, e.g. n=13, a=2:
./tools/geng -c -d5 -q 11 28:32 | ./tools/kcol g6 5 | ./tools/venv/bin/python scripts/small_critical.py 2 11 28 32
scripts/run_a2_h12.sh                              # n=14, a=2
seq 0 59 | xargs -P 6 -n 1 scripts/run_a1.sh       # n=14, a=1 (resumable)
seq 0 59 | xargs -P 8 -n 1 scripts/recount_a1.sh   # completeness check of all slices
scripts/run_pent_kcol.sh 28 30 32                  # Theorem B
scripts/validate_prune.sh
for c in certs/*drawing*.json; do ./tools/venv/bin/python scripts/check_drawing.py $c 2; done
```

### 4.6 Independence number 2 (round 2; `scripts/prune_gen.c`, `scripts/densesub.c`, `scripts/alpha2_filter.py`, `results/alpha2/`)
**Setup.** Let G be 2-planar with α(G) ≤ 2, and let T = complement of G (triangle-free).
- The T-neighbourhood of any vertex is a clique in G, and K₈ is not 2-planar, so Δ(T) ≤ 7.
- Hence e(G) ≥ C(n,2) − 3.5n ≤ 5n − 10, which forces n ≤ 16.

**Lemma (5n − 11).** For 3 ≤ n ≤ 19, a 2-planar graph has at most 5n − 11 edges.
- *Proof:* a simple optimal graph has a 3-connected pentangulation skeleton (BKR + FKR) whose dual is 5-regular planar, so f ≥ 12 and n = 3f/2 + 2 ≥ 20.

**Generation.** `geng -t -D7` with the hook (P1: no 8-set spanning ≤ 1 edge of T; P3: e(G_s) ≤ 5s − 11):
- n = 16, 51–56 edges: **42** graphs.
- n = 15, 41–52 edges: **35,714** graphs.

**Local obstructions.**
- Induced 9-vertex subgraphs with ≥ 30 edges fall into 47 classes (labelg), of which 17 are not 2-planar. These eliminate **all 42** at n = 16 (so Theorem A′ holds), and 30,705 at n = 15.
- 9-subsets with 29 edges add 44 classes, 5 not 2-planar. These eliminate 3,191 more, leaving **1,818** (`surv9b_15.g6`).
- Classes were decided by `audit/kp_edgeins.py`. The 22 non-2-planar ones were re-decided by `draw_enum.py` (`results/obstructions/crosscheck_drawenum.jsonl`).
- K₈ minus 3 or 4 edges: all 16 are 2-planar, so 8-vertex subgraphs give no filter.

**Remaining n = 15 candidates.** `scripts/learn2.py` tests them directly with induced-obstruction learning. The search's dead prefix D lives on a vertex set S; G[S] ⊇ D is not 2-planar, and later candidates containing an induced copy of G[S] are eliminated. It is resumable. **Finished 2026-12-02:** all 1,818 resolved, none 2-planar.
- 174 were tested directly (`kp_edgeins`), each yielding an obstruction on 10–13 vertices (156 distinct) (`results/alpha2/learn2/obstructions.jsonl`).
- 1,644 were eliminated by containing an induced copy of one of these obstructions (worker logs `results/alpha2/learn2/worker*.jsonl`).
- Spot check with draw_enum: all 22 non-2-planar 9-vertex classes (`results/obstructions/bad9_drawenum.jsonl`) and a random sample of 20 of the 174 learned obstructions (`results/obstructions/learned_sample_drawenum_*.jsonl`, seed 20261202) were re-decided by draw_enum, which agreed every time. A full draw_enum re-run of all 174 (~2.5 h) was not done.

### 4.7 n = 15, general (round 2)
**Case split.** Gallai still applies to disconnected complements (`results/gallai_cases_n15.json`). With 5n − 11 = 64:
- **a = 3** needs 65 edges: impossible.
- **a = 2:** H is 6-critical on 13 vertices, e(H) ∈ [35, 37]. Generated as T = complement with 41–43 edges and Δ(T) ≤ 7, using the generic hook `prune_gen.c` (P1: K₆ − e; P2: χ(H) ≤ 5; P3: 5n − 11). The run was 60 slices, each with geng's own count checked against the file (`scripts/run_n15_a2.sh`, `results/n15_a2/`). **2 candidates survive, both 6-critical; K₂ ∨ H is not 2-planar for either (draw_enum).**
- **a = 1** (H 7-critical on 14 vertices, 45–50 edges) and **a = 0** (connected complement, 55–64 edges): sampled pruned search estimates are ~7·10² and ~10⁵ CPU-hours. Not attempted. A new idea is needed.

## Audit (2026-11-30, see audit/AUDIT.md)
- **Nothing refuted.** An independent edge-insertion 2-planarity checker re-decided K₈−e and all 38 join graphs as not 2-planar.
- **14 small "dead" not-2-planar subgraphs** (9–12 vertices) cover all 38 join graphs and are easier to re-check (audit/dead_prefix_classes.json).
- **Shared assumption:** both checkers rely on Pach–Radoičić–Tardos–Tóth (simple drawings suffice).
- **Not re-run:** the graph-generation stages for n = 14.
- **Theorem B** reproduced for f ≤ 28; the map counts match OEIS A308489.
- **Theorem C** reproduced exactly (all 80,495,824 maps at n = 13).
- **P₁₃ novelty:** not found in the literature; ask an expert before any outward claim.
- **Citation fix:** pentangulation 3-connectivity is Förster–Kaufmann–Raftopoulou 2021 (arXiv 2108.00665).

## f = 32 run finished (2026-11-30 15:05): all 240,430 optimal 2-planar maps with 32 faces (n = 50) have χ ≤ 6 (χ=5: 19, χ=6: 240,411). This extends Theorem B to f ≤ 32. Single implementation; f = 30 and f = 32 have not been re-run by the audit.


### 4.8 Full re-check (2026-12-02)
All 156 distinct learned obstructions were re-decided by draw_enum: 155 by the Python implementation (`results/obstructions/learned_*_drawenum_*.jsonl`, `extra/`) and the last one, `L~~ww{^?wF_^wF`, by a C port (`scripts/draw_enum.c`, `results/obstructions/c_port/`). The C port agrees with Python on all 182 graphs where both were run. Every verdict is 'not 2-planar', so Theorem A′ is confirmed by both enumerators.
