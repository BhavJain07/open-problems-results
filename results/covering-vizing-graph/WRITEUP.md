# Distance-r Vizing for graphs: writeup

## Problem
- G and H are finite connected graphs, and r ≥ 1 is an integer.
- γ_r(G) is the least size of a set D ⊆ V(G) with every vertex at distance ≤ r from D.
- This is cov(V(G), d_G, r) with closed balls centred at vertices.
- G □ H is the Cartesian product; its graph metric is d_G + d_H.
- **Question (DV_r):** is γ_r(G □ H) ≥ γ_r(G)·γ_r(H)?

Context:
- DV_1 is Vizing's conjecture (open since 1968).
- DV_r is the graph-metric, integer-radius case of Cieliebak–Cieliebak's Conjecture 1.1 (arXiv 2611.15599).
- lavidal/SolvedConjectures disproved that conjecture for general metric spaces, using 4- and 7-point subsets of circles.
- That counterexample is not a graph metric in which every vertex must be covered.
- The status check found no literature on DV_r for r ≥ 2 (see STATUS_CHECK.md).

## Outcome: no counterexample, plus partial results
We did not settle DV_r. No counterexample exists in the ranges below. Several one-sided "universal" results are now certified.

### Theorems (pen and paper; the first three are formalised in Lean)
1. **Fibre bound.** Let D r-dominate G □ H and fix g ∈ V(G).
   - Take the centres in D whose G-coordinate lies within r of g, and project them to H.
   - The projection r-dominates H.
   - Hence |{x ∈ D : d_G(x₁,g) ≤ r}| ≥ γ_r(H).
2. **Packing bound.** γ_r(G □ H) ≥ ρ_{2r}(G)·γ_r(H).
   - ρ_{2r}(G) is the maximum size of a vertex set with pairwise distances > 2r.
   - Proof: the fibre sets for the packing points are pairwise disjoint.
   - **Corollary:** DV_r holds for (G, H) whenever ρ_{2r}(G) = γ_r(G), for every H.
   - This includes every tree, by Meir–Moon 1975: γ_r(T) = ρ_{2r}(T). The tree case also follows from Cieliebak–Cieliebak's extremal-pair theorem.
3. **Monotonicity.** If G ≤ G' on the same vertex set, then γ_r(G' □ H) ≤ γ_r(G □ H).
   - **Consequence (search reduction):** if (G, H) violates DV_r, enlarge G and H to edge-maximal graphs G* ≥ G and H* ≥ H in the classes {γ_r ≥ γ_r(G)} and {γ_r ≥ γ_r(H)}.
   - Then γ_r(G*) = γ_r(G), γ_r(H*) = γ_r(H), and (G*, H*) is also a violation.
   - By item 2, both G* and H* must then have ρ_{2r} < γ_r.
   - So it suffices to test pairs of **edge-maximal graphs with ρ_{2r} < γ_r**, and there are very few of these.
4. **(2,2) case.** If γ_r(G) = γ_r(H) = 2, then γ_r(G □ H) ≥ 4.
   - This is lavidal's general metric (2,2)→4 theorem, Lean-verified upstream; we have not built it.
   - We re-checked it independently for r = 2 with |G|, |H| ≤ 11.

### Exhaustive enumeration (graph classes)
- `code/gen.c` lists every connected graph with γ_r ≥ k, up to isomorphism.
- **Method:** the class is closed under deleting edges while staying connected, so every member is reached from one of its spanning trees by adding edges through class members. Trees come from leaf addition. Duplicates are removed by an individualisation-refinement canonical form with twin pruning.
- **Validation:** it reproduces the connected-graph counts 1, 2, 6, 21, 112, 853, 11117, 261080 for n ≤ 9, and the tree counts up to n = 15.
- The table shows class size / edge-maximal members / edge-maximal members with ρ_{2r} < γ_r:

| r | k | n: class / maximal / maximal with ρ<γ |
|---|---|---|
| 2 | 2 | 6: 2/1/1 · 7: 15/1/1 · 8: 209/7/7 · 9: 3216/20/20 · 10: 74942/83/83 · 11: 2757319/340/340 |
| 2 | 3 | ≤8: empty · 9: 2/1/0 · 10: 40/2/0 · 11: 1010/11/5 · 12: 32326/66/52 · 13: 1479940/456/428 |
| 2 | 4 | ≤11: empty · 12: 6/1/0 · 13: 203/2/0 · 14: 10010/13/7 |
| 2 | 5, 6 | empty for n ≤ 14 |
| 3 | 2 | 8: 2/1/1 · 9: 19/1/1 · 10: 328/5/5 · 11: 5808/18/18 · 12: 130838/111/111 |
| 3 | 3 | ≤11: empty · 12: 2/1/0 · 13: 52/3/0 · 14: 1487/12/0 · 15: 48113/48/10 · 16: 2024445/239/137 |
| 3 | 4 | ≤15: empty · 16: 6/1/0 |
| 3 | 5 | empty for n ≤ 16 |
| 4 | 2 | 10: 2/1/1 · 11: 23/1/1 · 12: 488/6/6 · 13: 9946/14/14 |
| 4 | 3 | ≤14: empty · 15: 2/1/0 · 16: 64/4/0 |
| 4 | 4 | empty for n ≤ 16 |

### Product computations
For each relevant pair of maximal graphs with ρ<γ, we asked whether G □ H can be r-dominated by γ(G)γ(H) − 1 centres.
- **Solvers:**
  - exact branch and bound: `pairs.c`;
  - `setcover.h`, which adds dominated-set and dominated-element reductions plus greedy packing bounds.
- **Sanity check:** with K = γ(G)γ(H), both solvers find the obvious cover.
- **Results:**
  - r=2, (γ_G,γ_H)=(2,2): |G|,|H| ≤ 11, 102,378 unordered pairs. 0 violations.
  - r=2, (2,≥3): G maximal with γ=2 and |G| ≤ 11 (452 graphs), times H maximal with γ≥3 and |H| ≤ 13 (485 graphs). 219,220 pairs, 0 violations.
  - r=2, (≥3,≥3): both from the 485-graph list. 117,855 unordered pairs, 0 violations. 380 pairs hit the node limit at first; all were resolved exactly later.
  - r=3, (2,3): 136 × 147 = 19,992 pairs (|G| ≤ 12, |H| ≤ 16). 0 violations.
  - r=3, (3,3): both with 15–16 vertices, 10,878 unordered pairs. 0 violations found. **87 pairs remain undecided** after 30M branch-and-bound nodes each (listed in `results/ab_r3_33_left.txt`).
  - Sampled, r=2: we drew edge-maximal graphs by random-tree saturation (`sat.c`). The sampler recovers about 90% of the exhaustive lists at n = 11 and 13.
    - G with γ=2 and n=12,13 (4,896 graphs) × the exhaustive H list: 2,374,560 pairs, 0 violations.
    - Exhaustive G list (n ≤ 11) × sampled H with γ=3 and n=14 (2,132 graphs): 963,664 pairs, 0 violations.
  - Tori C_m □ C_n, r = 2..8: all 99 cases with m·n ≤ 1024 where counting does not already exclude a violation. This includes the circle lengths of lavidal's example (12, 23, r = 5). 0 violations.
  - Random sparse pairs (`rnd.c`): about 15k filtered pairs for r = 2, 3. 0 violations.

### Certified statements (computer-assisted: theorems 1–4 plus the enumeration above)
- **r = 2:**
  - DV_2 holds for every pair with |G| ≤ 11 and |H| ≤ 13. One sub-case is only sampled: |G| = 11, γ_2(G) = 3, γ_2(H) = 2, |H| ∈ {12, 13}.
  - DV_2 holds for every pair with |G|, |H| ≤ 13 and γ_2(G), γ_2(H) ≥ 3.
  - If |H| ≤ 10 and γ_2(H) ≥ 3, or if |H| ≤ 13 and γ_2(H) ≥ 4, then DV_2 holds for (G, H) for **every** graph G.
    - Reason: every such H lies under an edge-maximal H* with the same γ and ρ_4(H*) = γ_2(H*).
- **r = 3:**
  - DV_3 holds for every pair with |G| ≤ 12 and |H| ≤ 16.
  - It also holds for every pair with |G|, |H| ≤ 16 except possibly the 87 pairs above (both factors with 15–16 vertices and γ_3 = 3).
  - If |H| ≤ 14 and γ_3(H) ≥ 3, or |H| ≤ 16 and γ_3(H) ≥ 4, then DV_3 holds with every G.
- **r = 4:**
  - DV_4 holds for every pair with |G|, |H| ≤ 16. No product computation was needed: each such factor with γ_4 ≥ 3 has a saturation with ρ_8 = γ_4, and the (2,2) case is item 4.
  - Every H with |H| ≤ 16 and γ_4(H) ≥ 3 satisfies DV_4 with every G.

These claims rest on the correctness of the C code; it was validated as described above, but there is no independent second implementation of the enumeration. The case γ = 2 × γ = 2 relies on the (2,2)→4 theorem, which is Lean-verified upstream.

## Observations
- For r ≥ 2, small graphs with γ_r ≥ 3 almost always saturate to graphs with ρ_{2r} = γ_r.
  - So the packing bound settles them outright.
  - Potential counterexamples need |H| ≥ 11 (r=2), ≥ 15 (r=3), and ≥ 17 (r=4).
- Unlike lavidal's circle subsets, graph metrics force every point of the "gaps" to be covered too.
  - Each product ball contains only about half of the corresponding product of balls: 2r²+2r+1 against (2r+1)².
  - In every case we tested, this loss outweighed the integrality gaps of the factors.

## Lean
`formal/Formal/CoveringVizingGraph/Packing.lean` (namespace `CoveringVizingGraph`) compiles with Lean v4.36.0 and the pinned Mathlib. It uses no `sorry` and no `native_decide`. `#print axioms` gives [propext, Classical.choice, Quot.sound].
- **Definitions:**
  - `IsDistDom G r D`: ∀ v, ∃ d ∈ D, G.edist d v ≤ r.
  - `distDomNum` = γ_r, as the sInf of the cardinalities of such Finsets.
  - `IsPacking`: pairwise edist > 2r.
  - `DistVizing r`: the faithful statement of DV_r for finite connected graphs, using Mathlib's `□`.
- **Theorems:**
  - `fibre_bound`;
  - `packing_mul_le_card`;
  - `packing_mul_le_distDomNum` (|P|·γ_r(H) ≤ γ_r(G □ H) for any 2r-packing P of G);
  - `distVizing_of_packing`;
  - `distDomNum_boxProd_anti` (the monotonicity used by the search).
- The file is not imported from `Formal.lean`, which lies outside this task's write scope. Add `import Formal.CoveringVizingGraph.Packing` there to build it with the library.
- `DistVizing r` itself is not proved or disproved.

## Files
- `STATUS_CHECK.md`: literature and status sources.
- `code/`: C sources. See `README_RUN.txt`.
- `results/`:
  - graph lists `max_r{r}_k{k}*.txt`, in the format `n γ ρ adjacency-hex…`;
  - logs `gen_*.log`;
  - pair outputs `pairs_*.txt`;
  - sampled runs in `sat/`;
  - undecided pairs in `ab_r3_33_left.txt` (indices into `max_r3_k3.txt`).


## Round 2 (2026-12-02): completed ranges, profile method, cycles, paper

### What changed
1. **The 87 undecided r = 3 (3,3) pairs are resolved.**
   - HiGHS MIP (`code/ilp_pairs.py`, zero gap) gives optimum 9 = γγ for all 87, so none is a violation (`results/ilp_r3_33_left.txt`).
   - HiGHS also re-checked 1,100 random pairs from all four pair lists: all OK (`results/xcheck_ilp_*.txt`).
2. **Profile method (`code/profile2.c`; paper Thm 3.2).**
   - **What it proves:** for a fixed G with γ_r(G) = k, the bound γ_r(G□H) ≥ m·k for *every* connected H with γ_r(H) ≥ m, of any size.
   - **How:** a putative cover with K = mk−1 centres maps each vertex h of H to its capped distance profile to the H-coordinates of the centres. The profile set must satisfy finitely many conditions: good, closed, connected, unique centre zeros, and non-domination. The program enumerates centre multisets in G, takes the greatest closed set of good profiles, and branches on the zero profiles. "PROVEN" means no admissible profile set exists.
   - **Controls:**
     - With one extra centre (KPLUS=1) it finds admissible profile sets, so the search is not vacuous. The audit found that on C11 all 55 are realised only by H with γ_r = 1, so this control does not exhibit an H with γ_r ≥ 2.
     - The fast worklist fixpoint was checked against the naive fixpoint. A first worklist version had an initialisation bug that over-deleted profiles; it was caught by this check and fixed before any reported run.
   - **Results, all PROVEN, none inconclusive:**
     - m = 2: all 485 (r=2, γ=3, n ≤ 13) and all 147 (r=3, γ=3, n ≤ 16) edge-maximal graphs with ρ<γ, plus the 7 (r=2, γ=4, n=14) graphs;
     - m = 3: the 112 (r=2, γ=2, n ≤ 10) edge-maximal graphs;
     - cycles: m=2 for γ_r(C_n)=3 with r = 2, 3, 4, and m=3 for γ_r(C_n)=2 with r = 2, 3.
     - Two runs were stopped unfinished and are not claimed: r=4 cycles with m=3, and r=5 cycles.
3. **Averaging bound** (Lean `card_mul_le_ball_mul`): |V(G)|·γ_r(H) ≤ β·γ_r(G□H) when all r-balls of G have ≤ β vertices. Hence γ_r(C_n□H) ≥ ⌈nγ_r(H)/(2r+1)⌉, which settles (C_n, H) with γ_r(H)=2 unless n ≡ 1..r (mod 2r+1).
4. **Lean.** Three files under `formal/Formal/CoveringVizingGraph/`, all on standard axioms with no sorry or native_decide:
   - `Path.lean`: `distVizing_path`, i.e. DV_r for P_n □ H for all n, r and finite H;
   - `Averaging.lean`: the averaging bound;
   - `Packing.lean`: unchanged.

### Certified statements now (paper Thm 4.1, Prop 4.2)
- **r=2:**
  - DV_2 holds for all pairs with |G|,|H| ≤ 13.
  - It holds for all H when:
    - γ_2(G)=3, |G| ≤ 13 and γ_2(H)=2;
    - γ_2(G) ≥ 4 and |G| ≤ 13;
    - γ_2(G)=4, |G| ≤ 14 and γ_2(H)=2;
    - γ_2(G)=2, |G| ≤ 10 and γ_2(H)=3.
- **r=3:**
  - DV_3 holds for all pairs with |G|,|H| ≤ 16. This range is now complete.
  - It holds for all H when:
    - γ_3(G) ≥ 3 and |G| ≤ 14;
    - γ_3(G) ≥ 4 and |G| ≤ 16;
    - γ_3(G)=3, |G| ≤ 16 and γ_3(H)=2.
- **r=4:**
  - DV_4 holds for all pairs with |G|,|H| ≤ 16.
  - It holds for all H when γ_4(G) ≥ 3 and |G| ≤ 16.
- **Size bound:** every counterexample has a factor with γ_r ≥ 3 and at least 14 / 17 / 17 vertices (r = 2 / 3 / 4).
- **Cycles (C_n, H), H arbitrary:**
  - γ_r(H)=2 and n ≢ 1..r (mod 2r+1), for any r;
  - γ_r(H)=2 and γ_r(C_n) ≤ 3, for r ≤ 4;
  - γ_r(H)=3 and γ_r(C_n)=2, for r ≤ 3.
- The previously sampled r=2 sub-case (|G|=11, γ=3 vs |H| = 12–13, γ=2) is now closed by the profile method.

### Not done
- A general proof that γ_r(H)=2 implies DV_r for r ≥ 2. For r=1 this is Barcalkin–German.
- Cycles in general.
- Formalising the profile method or any of the computer-assisted results.
- Enumeration beyond n = 13 (r=2, γ ≥ 3) or n = 16 (r=3, 4). The canonical form is limited to n ≤ 16 and the class sizes grow quickly.

### Paper
- `paper/paper.tex` + `refs.bib` (amsart). pdflatex+bibtex gives 6 pages with no warnings or undefined references; `paper.pdf` and `paper.bbl` are included.
- Every DOI was resolved against doi.org metadata. Clark–Suen's exact title is "Inequality related to Vizing's conjecture".
