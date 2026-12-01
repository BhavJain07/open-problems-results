# Status check: maximum chromatic number of 2-planar graphs

Checked 2026-11-29, the same day as the attack.

## The question
A graph is 2-planar if it can be drawn in the plane so that every edge is crossed at most twice. What is χ₂ = max χ(G) over 2-planar graphs G? Is there an 8-chromatic 2-planar graph?

## Sources and current bounds
| Fact | Source |
|---|---|
| 2-planar graphs have at most 5n−10 edges, so they are 9-degenerate and χ ≤ 10 | Pach–Tóth, Combinatorica 1997 |
| K₇ is 2-planar, so χ₂ ≥ 7 | Bekos–Kaufmann–Raftopoulou, "On optimal 2- and 3-planar graphs", SoCG 2017 (arXiv 1703.06526), Fig. 7 |
| K₈ is not 2-planar. Only two non-isomorphic simple 2-planar drawings of K₇ exist. K₄,₇ and K₅,₅ are not 2-planar; K₄,₆ is | Angelini–Bekos–Kaufmann–Schneck, JGAA 24(4) 2020 (arXiv 1908.03042) |
| Every 2-planar graph is 9-colourable, so χ₂ ≤ 9. Karpov says he is "not sure" the bound is tight | D. V. Karpov, "An upper bound on the chromatic number of 2-planar graphs", Discuss. Math. Graph Theory 43(3) (2023) 703–720 |
| The open question "does there exist a 2-planar graph with chromatic number 8 or 9?" is posed explicitly | Dynamic list colouring of 1-planar graphs, arXiv 1911.10917 (cites Karpov's 9-colour proof); MathOverflow 346655 |
| Optimal 2-planar graphs (5n−10 edges) are exactly 3-connected pentangulations with a pentagram in every face | Bekos–Kaufmann–Raftopoulou 2017; Förster–Kaufmann–Raftopoulou, arXiv 2108.00665 |
| Hamiltonicity of optimal 2-planar graphs; nothing on colouring | Zhang–Huang–Ouyang, arXiv 2512.11535 (Dec 2025, v3 May 2026) |
| For k ≤ 3, every k-planar graph has a *simple* k-planar drawing | Pach–Radoičić–Tardos–Tóth, DCG 36 (2006), Lemma 1.1 |

So the bounds are still **7 ≤ χ₂ ≤ 9**.

## Related problem (relevant to optimal 2-planar graphs)
For an optimal 2-planar graph G built on a pentangulation P, χ(G) equals the cyclic chromatic number χ_c(P). The same holds for any plane graph P with maximum face size Δ* ≤ 5: adding all face chords gives a 2-planar graph.
- **Borodin's cyclic colouring conjecture:** χ_c ≤ ⌊3Δ*/2⌋, which is 7 for Δ* = 5.
- **Plummer–Toft conjecture:** χ_c ≤ Δ* + 2 for 3-connected plane graphs, again 7 for Δ* = 5.
- **Status for Δ* = 5:**
  - Both conjectures are still open. The best known bound is 8 (cited in the table of Hebdige–Kráľ, arXiv 1501.06624).
  - Dvořák–Hebdige–Hlásek–Kráľ–Noel (arXiv 1603.06722, Europ. J. Combin. 2021) write: "we do not know of any tight example with maximum face size greater than four." So no 3-connected plane graph with Δ* = 5 and χ_c = 7 was known.
  - Facially complete plane graphs with Δ* = 5 have at most ⌊15/2⌋ = 7 vertices (Tilley–Wagon–Weisstein, arXiv 2409.11249).

## Searches done (2026-11-29)
- Web: "chromatic number 2-planar graphs 8-chromatic", "Karpov upper bound chromatic number 2-planar", "optimal 2-planar graphs coloring", "2-planar chromatic 2025 2026 arXiv", "Plummer-Toft cyclic coloring face size 5", "cyclic coloring maximum face size 5 seven colors".
- No paper found that resolves the question or improves either bound after Karpov 2023.

## Verdict
**OPEN.** We proceed with the attack.
