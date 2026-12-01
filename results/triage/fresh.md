# Triage: freshly posed open problems (arXiv, late Sep to Nov 2026)

**Date:** 2026-11-30.

**Goal:** a FULL solution checked by a complete Lean 4 proof (standard axioms, no `native_decide`) of a recognised open question posed in an Oct–Nov 2026 arXiv paper. The answer should be a finite or explicit object, or a short argument.

**Scratch location:** /tmp/fresh_scripts, /tmp/fresh_dl and /tmp/fresh_probe. They are not kept.

## How the candidates were found

1. **arXiv API, 2026-09-20 to 2026-11-30.** All listings in math.CO, NT, GR, MG, PR and cs.DM: 8,104 papers.
   - Keyword filter on the abstracts: 406 hits.
2. **Full-text pass over LaTeX sources.** 2,216 papers were downloaded, prioritising math.CO, cs.DM, cs.CG, MG and GR.
   - I extracted every `conjecture`, `question` and `problem` environment, plus sentences containing "we conjecture", "remains open" and similar.
   - About 160 papers had small-parameter or existence questions. I read those by hand.
3. **Competitor knowledge bases (the most important finding).** I downloaded and parsed these directly.

### The racing landscape: this source is already being swept

Freshly posed arXiv problems are now raced within days by two automated pipelines.

- **AFTD (`rainwangphy/aftd-platform`).**
  - Its `web/data/kb.json.gz` lists 1,975 "literature" open problems, 1,315 of them extracted from 2610.* and 2611.* papers.
  - Statuses: 1,421 open, 471 formalized, 71 settled_in_lean, 12 reported_solved.
  - Size: 19.6k Lean declarations, about $2.5k spend, cheap models (deepseek-flash, gemini flash). It publishes daily (last commit 2026-11-30 12:56Z).
  - **Check every candidate in `kb.json` `literature` (field `source`) and in the Lean tree.**
  - Example: it has already settled m(11) for box colourings (2611.19635); it found a box-free colouring of [11]^3.
- **lefttosolve2/open-math-agents.**
  - It has `statements/arxiv-26xx.xxxxx.lean` for 522 recent papers and `proofs/` for 180 of them.
  - Several are disproofs of the paper's conjecture (`theorem OMA.disproof`):
    - the RSA dominance conjecture 2611.14718;
    - the carousel tournaments problem 2610.07102.
- **Individual repositories.**
  - `Matthew-Eucaristo/carousel-tournament-cyclic-hamilton`, created today: "complete prime-power obstruction and semiprime classification".
  - `brandonlign/stable-kneser`, plus a Zenodo record "Chromatic Tightness of G-Stable Kneser Graphs for k = 3".

**Consequence:** a problem's absence from both AFTD and lefttosolve2 is now the main novelty signal. Even items still marked open in AFTD with no linked work (`links: []`) are queued in a pipeline that may reach them within weeks.

### Novelty-check method (applies to every entry; done 2026-11-30)

Each entry was checked against:

- the arXiv API (title/abstract phrase search, newest first);
- `gh search repos` and `gh search code`;
- the Zenodo API;
- the AFTD `kb.json` snapshot of 2026-11-30;
- the lefttosolve2 tree of 2026-11-30.

"Unraced" means no hits in any of these. The PIPELINE checklist items not covered here still have to be run per attempt and recorded in STATUS_CHECK.md: Google Scholar citations, erdosproblems, MathOverflow, and the posers' own pages.

## Ranked top 15

### 1. Non-reconstructible signed graphs on more than four vertices (switching reconstruction)

- **Source:** https://arxiv.org/abs/2611.13901, Cavaleri, Donno and Spessato, "Switching reconstruction of signed graphs: net-degree and balance" (Nov 2026). The question itself is from Bondy–Mercier 2011, §6.
- **Statement.** A signed graph is a graph with ± edges; equivalently, a 2-edge-coloured graph on an arbitrary underlying graph. Switching at v negates every edge at v. The switching deck is the multiset of isomorphism classes of the n graphs switched at one vertex each.
  - **Open question:** do there exist two non-isomorphic signed graphs on n > 4 vertices with the same switching deck?
  - n = 4 examples exist.
  - Bondy–Mercier asked specifically about n = 8.
  - Tan claims 8-vertex examples, with no construction or proof.
  - With a complete underlying graph this is Stanley's vertex-switching problem (Bondy's "beautiful conjectures"). That case is verified for n < 16, and Stanley proved it for n ≢ 0 (mod 4).
- **Why a full Lean solution is plausible.**
  - A YES answer is a pair of explicit signed graphs on about 8 vertices.
  - Lean checks this with `decide`: non-isomorphism over 8! = 40,320 permutations, and deck equality via 8 explicit isomorphisms. This is small.
  - The 2011 question plus Tan's claim make YES at n = 8 genuinely plausible. The pair must have a non-complete underlying graph, since the complete case is verified.
- **Attack.**
  1. Exhaust n = 5, 6, 7. There are about 2·10^6 isomorphism classes at n = 7, which is trivial.
  2. Test whether Stanley's parity argument extends to n ≢ 0 (mod 4) for signed graphs. If it does, n = 8 is the first case.
  3. For n = 8 (about 5.7·10^8 classes): orderly generation, for example nauty `geng` on underlying graphs × sign orbits. Bucket by a deck hash built from invariants, then do exact comparison only on collisions. Estimate: hours in C.
  4. If a pair is found, write a Lean file with the explicit pair and `decide`.
  5. If n = 8 has none, the result is only partial (n = 12 is out of reach).
- **Novelty.**
  - AFTD lists it, status open with 0 links. AFTD has 41 links on a *different* question from the same paper.
  - Not in lefttosolve2. No GitHub or Zenodo hits.
  - Check Tan's claim and the paper's reference [Tan] before starting.

### 2. Five sages in a row, three symbols, no seat labels (5R3E)

- **Source:** https://arxiv.org/abs/2610.33032, Khovanova and Knop, "Sages and Their Anonymous Slips" (Oct 2026), Question 5R3E.
- **Statement.**
  - **Setting:** 5 named sages are seated in an unknown row order. Each sees their neighbour(s) with left/right known; an end sage sees one neighbour and knows which end they are at.
  - **Protocol:** a fixed rule maps (own name, local view) to one of 3 symbols. Only the multiset of the 5 symbols is revealed.
  - **Success condition:** every sage, from their view plus the multiset, can recover the whole seating. Equivalently, for each (sage, view) the up to 6 compatible rows have pairwise distinct multisets.
  - **Known bounds:** 3 ≤ r_E(5) ≤ 4.
  - **Open question:** is r_E(5) = 3?
- **Why a full Lean solution is plausible.**
  - The question is completely finite: 100 ternary decision variables (5 sages × 20 views) and 1,500 pairwise distinctness constraints.
  - YES gives a lookup table, checked by `decide` over 120 rows.
  - NO needs an UNSAT certificate. Options: a symmetry-reduced exhaustive case split that `decide` can carry, or LRAT reflected into the kernel via Mathlib's `Sat.FromLRAT`. The instance is small.
- **Probe done.**
  - Direct CNF: 2,820 vars, 61k clauses; built with symbol-relabelling symmetry broken only.
  - Sanity check: 5R4E is SAT instantly.
  - 5R3E: kissat ran 500 s with no answer. A 60-minute kissat run was still going when I stopped (output: /tmp/fresh_probe/s53_long.out).
  - The authors used only randomised local search (ChatGPT-assisted).
- **Attack.**
  1. Break the S_5 name-renaming symmetry, row reversal and symbol permutations (240 × 6 symmetries) with lex-leader constraints, or fix the end-sage tables canonically.
  2. Cube-and-conquer.
  3. If UNSAT, derive a human-readable counting or parity obstruction from the core.
- **Novelty.**
  - AFTD has the statement formalized but not solved (`RowSages5R3EImplies5R4E.lean` is trivial).
  - lefttosolve2 proved the paper's other results but left 5R3E out of `main`.
  - **Actively raced.** Low significance (a puzzle), but almost certainly decidable within a day.

### 3. Cieliebak–Cieliebak covering inequality (a metric generalisation of Vizing's conjecture)

- **Source:** https://arxiv.org/abs/2611.15599, K. Cieliebak and M. Cieliebak, "Covering numbers of metric spaces" (Nov 2026), Conjecture 1.1.
- **Statement.**
  - **Conjecture:** for all metric spaces X, Y and every r > 0, cov(X × Y, d_1, r) ≥ cov(X, r) · cov(Y, r).
    - cov is the minimal number of closed r-balls centred in the space.
    - d_1 = d_X + d_Y.
  - Graph metrics with r = 1 give exactly Vizing's conjecture.
  - The authors prove it suffices to treat finite spaces, and they prove it when X embeds in a metric tree.
  - It fails for d_p with p > 1.
  - Random Vershik metrics found no counterexample.
- **Why a full Lean solution is plausible.**
  - Only a disproof is feasible: two small finite metric spaces with rational distances.
  - Lean checks this with `decide`/`norm_num`: the triangle inequalities, the two covering numbers (a lower bound via all small centre subsets), and a cover of the product with fewer balls.
  - A counterexample would show that Vizing's metric generalisation is false. That is notable, though it leaves Vizing itself open.
- **Probe done.** Integer distances up to 3, at most 4 points, r = 2: 33k pairs, no counterexample. Larger probes were cut off at 15 min with no hit.
- **Attack.**
  1. Targeted rather than random search. Weighted graph metrics with non-uniform edge lengths. Far-from-tree spaces (by the extremal-pair lemma, a counterexample has no extremal pair). Spaces where many radius-t balls for t < r are combinatorially rich.
  2. Use ILP/SAT for cov of the product with up to about 100 points.
  3. Local search on the distance matrix to drive cov(X)·cov(Y) − cov(X × Y) above 0, then rationalise.
  4. The proof direction is hopeless (it contains Vizing), so this is all or nothing.
- **Novelty.** Unraced: not in AFTD, not in lefttosolve2, no GitHub or Zenodo hits, no arXiv follow-ups.

### 4. A graph other than C_11 with Šoltés fraction above 4/5

- **Source:** https://arxiv.org/abs/2611.09416, A. A. Dobrynin, "A 4-regular graph with 4/5 of its vertices satisfying the Šoltés property" (Nov 2026). Companion paper: https://arxiv.org/abs/2611.01808.
- **Statement.**
  - **Definition:** v is a Šoltés vertex if G − v is connected and W(G − v) = W(G), where W is the Wiener index.
  - Šoltés' problem (1991) asks whether C_11 is the only graph in which every vertex is Šoltés.
  - The best other fraction is now 4/5 (Dobrynin). It was 2/3 before.
  - **Open question:** does a connected G ≇ C_11 with R_0(G) > 4/5 exist?
- **Why a full Lean solution is plausible.**
  - An explicit graph settles it. Lean computes W(G) and each W(G − v) by BFS distance matrices and `decide`; this is easy for n ≤ 40.
  - The question is a stepping stone on a recognised 35-year-old problem.
- **Attack.**
  1. Exhaust small regular, vertex-transitive and Cayley/circulant graphs, generalized Petersen graphs, and Dobrynin's 4-regular family with local edge modifications.
  2. Simulated annealing on R_0 with incremental all-pairs-shortest-path updates.
  3. Check his "adding edges among certain vertices" degrees of freedom.
- **Novelty.**
  - AFTD lists it, open with 0 links. Not in lefttosolve2.
  - GitHub: `basedpolymer/chemistry-open-problems` has "kirchhoff-soltes-beta-families", a related Kirchhoff-index variant. Check it before starting.
  - Dobrynin is active (two papers in November), so a quick attempt is needed.

### 5. An asymmetric anchor-free graph (and an asymmetric unique-subgraph-free graph)

- **Source:** https://arxiv.org/abs/2611.32711, A. Searns, "A Classification of Trees Without Unique Subgraphs" (Nov 2026), concluding section.
- **Statement.**
  - **Definition:** G is anchor-free if no proper non-empty induced subgraph H occurs exactly once as an induced subgraph of G.
  - **Open question:** does there exist an anchor-free graph G with trivial automorphism group?
  - All known anchor-free graphs are symmetric. Anchor-free graphs are the natural candidates for reconstruction counterexamples (Farhadian).
  - Companion question: the same with "unique-subgraph-free" (the non-induced version).
- **Why a full Lean solution is plausible.**
  - YES is an explicit graph on perhaps 9–12 vertices.
  - **Lean certificate for anchor-freeness:** for each of the 2^n − 2 vertex subsets, a second subset with an explicit isomorphism of the induced subgraphs.
  - **Lean certificate for asymmetry:** colour-refinement invariants that separate all vertices, proved by computation.
  - Both checks are within `decide` range for n ≤ 11.
- **Attack.**
  1. Enumerate asymmetric graphs with `geng` and a custom filter.
  2. Quick prefilter: every vertex has a removal-similar partner (G − v ≅ G − w with v ≠ w), using pseudosimilar vertices.
  3. Then the full subset check.
  4. Asymmetric graphs on up to 10 vertices number about 10^7, which is feasible.
  5. A NO answer would need a proof (hard), so this is a YES-or-nothing attempt.
- **Novelty.**
  - AFTD lists it, open with 0 links. Not in lefttosolve2. No GitHub or Zenodo hits.
  - The author says he "is currently investigating this question", so it is raced by the poser.

### 6. Adaptive quantitative group testing with two defectives: is 328 items with 11 tests maximal?

- **Source:** https://arxiv.org/abs/2609.38489, F. Karpelevitch, "Certified exact bounds for adaptive quantitative group testing with two defectives" (29 Sep 2026).
- **Statement.**
  - **Setting:** each test reports how many of the exactly two defectives lie in a chosen subset.
  - **Known:** the maximum population identifiable with k adaptive tests is known exactly for k ≤ 10: 65, 112 and 192 for k = 8, 9 and 10. For k = 11 an explicit 328-item strategy exists.
  - **Open question:** is 328 the maximum for k = 11?
- **Why a full Lean solution is plausible.**
  - Only the "no" direction is cheap: an explicit 11-test strategy for 329 or more items.
  - Lean checks it by evaluating the decision tree on all C(329, 2) ≈ 54k pairs with `decide` (counts only).
  - The "yes" direction needs a maximality certificate. The author's k ≤ 10 certificates suggest a route, but at k = 11 it is likely heavy.
- **Attack.**
  1. Reuse the author's state space (pairs of disjoint sets each holding one defective, plus single-set states) and his k ≤ 8 boundary tables.
  2. Search for 329 or more with the information-theoretic slack: a 3^11-type bound allows far more.
  3. If 329 is impossible within the search, try to adapt his certificate format for a Lean-checked proof of maximality. That is a stretch.
- **Novelty.** Unraced: not in AFTD, not in lefttosolve2, no GitHub or Zenodo hits. Niche, but cleanly finite.

### 7. Backbite reconfiguration: does δ(G) ≥ n/2 force a connected Hamiltonian-path graph?

- **Source:** https://arxiv.org/abs/2610.05068, A. Kazazi, "Connectivity of the reconfiguration graph of Hamiltonian paths" (Oct 2026), Conjecture 7.8.
- **Statement.**
  - **Proved:** R(G), whose vertices are Hamiltonian paths and whose edges are single backbite moves, is connected whenever G contains the square of a Hamiltonian path. Hence it is connected for δ ≥ ⌈(2n − 1)/3⌉.
  - **Conjecture:** δ(G) ≥ n/2 suffices.
- **Why a full Lean solution is plausible.**
  - Only a disproof is cheap: a dense graph on n ≤ 10–11 vertices with R(G) disconnected.
  - Lean enumerates all Hamiltonian paths (about 10^5–10^6 for dense graphs at n = 9–10) and exhibits a closed proper component.
  - n ≤ 9 is comfortable; n = 10–11 is borderline.
- **Attack.**
  1. Exhaust graphs with δ ≥ n/2 for n ≤ 11 using `geng -d` with a minimum-degree flag.
  2. For each, union-find over paths under backbites.
  3. Prioritise graphs near n/2 regularity that do not contain the square of a Hamiltonian path.
- **Novelty.**
  - lefttosolve2 has a "disproof at n = 2". This is an edge case of their formal statement, not the substantive conjecture, so the real question is open but on their radar.
  - Not in AFTD. No GitHub or Zenodo hits.

### 8. A diameter-two graph with χ_μ = χ = 4

- **Source:** https://arxiv.org/abs/2610.39430, S. Chaubal (Oct 2026). It answers a question of Klavžar–Kuziak–Valenzuela Tripodoro–Yero for χ = 3 using an 11-vertex G_11.
- **Statement.**
  - **Definition:** χ_μ(G) is the least number of mutual-visibility sets partitioning V(G).
  - **Open question:** for k ≥ 4, does a diameter-2 graph with χ_μ(G) = χ(G) = k exist? The first case is k = 4.
- **Why a full Lean solution is plausible.**
  - YES is an explicit graph with these Lean checks:
    - χ ≤ 4, by an explicit colouring;
    - χ ≥ 4, by `decide` over 3-colourings;
    - χ_μ ≥ 4, by excluding every partition into 3 mutual-visibility sets;
    - χ_μ ≤ 4, by an explicit partition.
  - These are exhaustive over 3^n assignments, feasible for n ≤ 13–14 with symmetry, or via a certificate in the form of a reduced case tree.
  - An infinite family for all k needs a general proof; k = 4 alone is the concrete target.
- **Attack.**
  1. Generalise the G_11 construction (vertex blow-ups, Mycielski-type).
  2. SAT search over diameter-2 graphs on 12–16 vertices with χ = 4.
  3. Then test χ_μ ≥ 4 by SAT.
- **Novelty.**
  - AFTD lists both the k ≥ 4 family question and k = 4; the k = 4 entry is "formalized" with 3 links. Check whether that means statement only.
  - Not in lefttosolve2. Check the paper for whether k = 4 is posed explicitly.

### 9. Kuperberg's quadrilateral conjecture: Vígh's chord strengthening

- **Source:** https://arxiv.org/abs/2610.08168, V. Vígh, "A note on Kuperberg's quadrilateral conjecture" (Oct 2026).
- **Statement.** Chord conjecture: every convex polygon P lies in a quadrilateral of area ≤ (3/√5)|P| whose sides are parallel to sides or diagonals of P.
  - The chord conjecture implies Kuperberg (1983).
  - It is proved for pentagons (Hong–Ismailescu–Kwak–Park).
- **Why a full Lean solution is plausible.**
  - Disproof only: a rational polygon P such that every chord-parallel quadrilateral exceeds (3/√5)|P|. Compare squares to avoid √5.
  - This is a finite enumeration of direction 4-tuples, each giving an explicit support-line quadrilateral. It needs exact arithmetic but is Lean-feasible.
- **Plausibility is low.** The author optimised n = 6, 7, 8 by trust-region methods and stayed below 3/√5 − 2.3·10⁻⁷, so the conjecture is probably true. The proof direction is infeasible.
- **Attack.** Global optimisation at n = 9–14 seeded near affine-regular pentagons with extra vertices, and near-degenerate configurations; certify any violation rationally.
- **Novelty.** Unraced: not in AFTD, not in lefttosolve2, no GitHub or Zenodo hits.

### 10. A non-regular resistance-regular graph on 13–15 vertices

- **Source:** https://arxiv.org/abs/2611.21670, Khan and Haidar, "Resistance-regular graphs need not be regular" (Nov 2026). It answers a 2016 question of Zhou–Wang–Bu.
- **Statement.**
  - **Definition:** resistance-regular means the Laplacian pseudoinverse has constant diagonal.
  - The smallest known non-regular example has 16 vertices.
  - **Open question:** is there one on 13, 14 or 15 vertices? A second question asks for one with exactly three distinct non-zero Laplacian eigenvalues.
- **Why a full Lean solution is plausible.**
  - YES is an explicit graph. Lean checks constant diagonal of L⁺ by exact rational linear algebra: solve L X = I − J/n for a 15×15 matrix, then `decide` or `norm_num`.
  - The minimum-order NO direction is infeasible (graphs on 13–15 vertices are not enumerable).
- **Attack.**
  1. Search structured families: equitable partitions, two-orbit graphs, bi-regular graphs.
  2. Test a necessary condition first: resistance sum = n · L⁺_vv.
  3. Exact check last.
- **Novelty.** AFTD lists both questions, open with 0 links. Not in lefttosolve2. Modest significance.

### 11. Laborde–Payan–Xuong: the smallest ℓ for a counterexample

- **Source:** https://arxiv.org/abs/2611.36316, Ai, Wang and Zhao (26 Nov 2026).
- **Background.** They disproved the Laborde–Payan–Xuong conjecture (1982) and the Directed Path Partition Conjecture for every λ(D) = ℓ ≥ 28; the ℓ = 26 example has 754 vertices.
- **Question (q:smallest).** What is the smallest ℓ such that some digraph (respectively, oriented graph) with λ(D) = ℓ has no stable set meeting every longest path?
- **Why it is plausible.**
  - Only an improvement (a counterexample with smaller ℓ) is constructive.
  - The exact minimum needs impossibility proofs for all smaller ℓ, so a full solution is unlikely unless the construction can be pushed down to ℓ where a short argument shows small ℓ is impossible (ℓ ≤ 3 is easy).
  - Lean checking λ and "no stable transversal" on hundreds of vertices is heavy.
- **Attack.** Re-engineer their gadget with SAT-optimised components; target ℓ around 10.
- **Novelty.** Unraced: not in AFTD, not in lefttosolve2. The value is mainly as a strong related target; the full solution is unlikely.

### 12. Connected game colouring: can χ_cg(G) − χ_g(G) ≥ 2, or χ_g(G∘H) < χ_cg(G∘H) on a corona?

- **Source:** https://arxiv.org/abs/2610.29650, D. Mesarič Štesl, "Connected Coloring Games on Corona Products of Graphs" (Oct 2026), concluding questions.
- **Why it is plausible.**
  - An explicit graph settles either part.
  - Game values on graphs with 10–12 vertices and k ≤ 5 colours can be computed by memoised minimax.
  - A Lean certificate is a strategy tree. That is heavy but finite; it is feasible only for very small graphs.
- **Attack.** Exhaustive search over corona products of small trees and cycles, then general graphs n ≤ 10.
- **Novelty.** Unraced: not in AFTD, not in lefttosolve2.
- **Lean risk is high**, which is why it ranks here.

### 13. Three-coloured anti-Ramsey number ξ(K_5): is there a colouring of K_20?

- **Source:** https://arxiv.org/abs/2611.03878, M. Giesz (a BSc-level paper; the parameter is due to Axenovich–Almási).
- **Statement.**
  - **Definition:** ξ(K_5) is the largest n such that some 3-edge-colouring of K_n gives every K_5 all three colours. Equivalently, K_n splits into three graphs each with independence number ≤ 4.
  - **Known:** 19 ≤ ξ(K_5) ≤ 29, the upper bound via R(K_5, K_5 − e) = 30.
- **Why it is plausible.**
  - "ξ(K_5) ≥ 20" is a SAT instance (190 edges × 3 colours, 15,504 K_5's). It is small with circulant symmetry, and the witness is `decide`-checkable.
  - The exact value needs large UNSAT proofs, which are not Lean-feasible. So only partial progress is realistic unless the problem is reframed as the yes/no question "ξ(K_5) ≥ 20?".
- **Novelty.** AFTD lists the exact-value question, open with 0 links. Not in lefttosolve2.

### 14. APN permutations of (Z/4Z)^3

- **Source:** https://arxiv.org/abs/2611.02572, H. Fukui (Nov 2026).
- **Statement.**
  - **Known:** the least differential uniformity D_m of a permutation of (Z/4)^m satisfies 2 ≤ D_m ≤ 36, with D_1 = D_2 = 2.
  - **Open question:** is D_m = 2 for all m? The first open case is m = 3, with 64 elements.
- **Why it is plausible.**
  - An APN permutation of (Z/4)^3 is a 64-entry table, checked by `decide` (63 × 64 difference counts).
  - That settles m = 3 only. The "all m" question needs a construction family; NO at m = 3 needs an exhaustive proof and is infeasible.
- **Attack.** SAT/CSP with affine-equivalence symmetry; Galois-ring GR(4,3) structured maps; Dillon-style switching.
- **Novelty.** AFTD lists it, open with 0 links.

### 15. Van der Waerden W(8,3) ≥ 524 (filler; record-chasing)

- **Source:** https://arxiv.org/abs/2611.22205, Y. Mouhib (Nov 2026). He gives W(8,3) > 522 by tabu search and reports length 523 as UNKNOWN.
- **Why it is plausible.** A colouring of [523] with 8 colours and no monochromatic 3-AP is checked by `decide` over about 68k APs.
- **Weakness.** This is a bound improvement, not a recognised yes/no problem. Include it only as a background SAT job.
- **Novelty.** AFTD lists it, open with 0 links.

## Excluded after checking (already solved or actively claimed)

| Paper | Question | Why excluded |
|---|---|---|
| 2611.14718 (RSA vs. uniform jammed, Δ ≤ 3) | Conjecture | lefttosolve2 has `OMA.disproof`. |
| 2610.07102 (carousel tournaments) | Cyclic Hamilton decompositions | lefttosolve2 disproof; `Matthew-Eucaristo/...` claims a full prime-power/semiprime classification (created 2026-11-30). |
| 2611.19635 (box colourings) | m(11) | AFTD found a box-free colouring of [11]^3 (`Cube11BoxfreeColoringExists`). Its m(11) entry is marked settled_in_lean, but its "nonexistence" entry is still marked open, so its status labels are inconsistent. Excluded either way. |
| 2610.17884 (G-stable Kneser k-tightness) | Conjecture | AFTD partial (C_9 ⊔ K_1, k = 3); repo `brandonlign/stable-kneser` (2026-11-23); Zenodo "Chromatic Tightness … k = 3"; lefttosolve2 statement. |
| 2611.11352 (zero forcing) | Smallest non-unimodal graph | AFTD settled_in_lean. |
| 2610.36895 (unilateral 2-linkage, co-bipartite 5 vs 6) | Thresholds | AFTD formalized, with links. |
| 2611.06362 | p_path(4) > 4 | Solved in the paper itself. |
| 2611.33154 | Dominoes problem | Solved in the plane; d ≥ 3 is general. |
| 2610.19450 | Goddard–Henning Q39 | Solved. |
| 2610.31475 | Klostermeyer's question | Answered in the paper's note. |
| 2611.22656 | Golomb real marks | v2 notes "answers to the open questions". |

Also excluded:

- **Raced by the poser:** 2611.26675 (EGU 6-vertex classification).
- **Not finite or too general:**
  - 2610.35027 (van Doorn–Liu–Tang (3/2, 8/5)). lefttosolve2 also has it.
  - 2611.05531 (bicirculant Hamiltonicity). AFTD is on it, with a 3465 example.
  - 2610.31785 (caterpillars). AFTD lists it; Lean-heavy.
  - 2611.08244 (ACK conjecture). 2004, not fresh.
  - 2610.21210 (planar hypohamiltonian ≥ 34). Exhaustive search is infeasible.
  - 2611.11191 (S(8,9,19)). Steiner 8-designs are a famous hard problem.

## Recommended launch order

1. **#2 sages.** Hours of SAT; certain to be decided. Start it immediately because it is raced.
2. **#1 signed graphs.** Best significance-to-cost ratio: a 2011 question tied to Stanley's problem. A YES at n = 8 gives a full Lean solution.
3. **#3 covering inequality.** Unraced, high upside, all-or-nothing.
4. **#4 Šoltés and #5 anchor-free.** Constructive searches with easy Lean checks. Run them in the background.
5. **#6–#8** as capacity allows.
6. **Before any attempt:** re-pull AFTD `kb.json.gz` and the lefttosolve2 tree. Both update daily.
