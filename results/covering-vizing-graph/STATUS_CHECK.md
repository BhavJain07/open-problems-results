# Status check: distance-r Vizing for graphs (graph-metric case of arXiv 2611.15599, Conj. 1.1)

Checked 2026-11-30 (PIPELINE.md novelty checklist, items 1–9).
**Verdict: no prior statement or result found for the distance-r version with r ≥ 2. As far as we
can tell it is open. Its r = 1 case is Vizing's conjecture, which is open.**

## Question
- G, H are finite connected graphs, and r ≥ 1 is an integer.
- γ_r is the distance-r domination number: the least |D| with every vertex at distance ≤ r from D. This equals cov(V, d_G, r) with closed r-balls centred at vertices.
- G □ H is the Cartesian product; its metric is d_G + d_H (Mathlib: `SimpleGraph.edist_boxProd`).
- **Question:** is γ_r(G □ H) ≥ γ_r(G)·γ_r(H)?
- This is Conjecture 1.1 of Cieliebak–Cieliebak, restricted to graph metrics with integer r.
- The upstream disproof (lavidal/SolvedConjectures) uses 4- and 7-point *subsets* of circles. Those are not graph metrics in which every vertex has to be covered, so it does not settle the graph case.

## Sources checked
| # | Source | Date | Result |
|---|---|---|---|
| 1 | arXiv source of 2611.15599 (cov13.tex) | 2026-11-30 | Graphs appear only with r = 1 (Vizing; Cor. "Vizing holds if one factor is a tree", "b_1(G)=b_1(H)=1"). The distance-r graph case is not stated or discussed. The extremal-pair theorem covers X ⊂ metric tree, so for graphs it covers one factor being a tree, for every r. |
| 2 | lavidal/SolvedConjectures, `papers/cieliebak-product-metric-covering/{README,PROOF}.md`, `paper.tex` (HEAD 2fa62478, 30 Nov 2026) | 2026-11-30 | Disproof for circle subsets, plus the (2,2)→4 theorem for all metric spaces. No mention of graphs or domination (grep for graph, dominat, Vizing). |
| 3 | GitHub code search: "2611.15599"; "Vizing distance domination"; "distance_domination Cartesian Vizing" | 2026-11-30 | "2611.15599" hits only lavidal, an RSS mirror, and tangle-network/agent-eval (a claim-screen audit id). The other two searches returned nothing. |
| 4 | lefttosolve2/open-math-agents (code search: Vizing, "distance domination") | 2026-11-30 | Vizing items are r = 1 only: Barcalkin–German, Clark–Suen and Suen–Tarr variants, and reductions R1–R3. Nothing on distance domination. |
| 5 | AFTD kb.json.gz (rainwangphy/aftd-platform main, re-pulled 30 Nov 2026) | 2026-11-30 | 0 hits for 2611.15599. "Vizing" hits are local edge-colouring. "Cartesian product" + domination hits are unrelated (a dominating-set bijection, and well-covered graph powers). |
| 6 | Brešar–Dorbec–Goddard–Hartnell–Henning–Klavžar–Rall, *Vizing's conjecture: a survey and recent results* (JGT 2012; preprint text) | 2026-11-30 | Variants covered: total, paired, upper, fractional, integer {k}, independent, Barcalkin–German and others. Distance domination is not covered. k-packings (Meir–Moon) appear only in the paired-domination context. |
| 7 | Web search (several phrasings: "distance k-domination Cartesian product Vizing", "distance-2 domination Vizing", …) | 2026-11-30 | Found {k}-domination (trivially false as stated), k-tuple total domination, semi-total domination (a 1/3 bound) and Aliabadi–Krop arXiv 2607.01109 (a 2/3 bound, r = 1). Nothing for distance-r. |
| 8 | arXiv API: abs:"distance domination" (50 results); abs:Vizing AND distance AND domination | 2026-11-30 | Grids, broadcast domination, d-distance p-packing domination (2507.18272), trees and bipartite graphs. No Vizing-type product inequality. |
| 9 | Zenodo / MathOverflow / OEIS | 2026-11-30 | Covered by the web searches above; nothing relevant found. |

## Folklore and easy facts used (none needs a citation beyond what is listed)
- γ_r(G) = γ(G^r).
- Meir–Moon (1975): for trees, γ_r(T) = ρ_{2r}(T), the maximum size of a vertex set with pairwise distances > 2r.
- The packing bound γ(G □ H) ≥ ρ(G)·γ(H) is classical for r = 1. Our distance-r version is the obvious generalisation (proved in Lean here).
