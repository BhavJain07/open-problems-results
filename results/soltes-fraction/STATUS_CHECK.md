# Status check: a graph other than C₁₁ with Šoltés fraction > 4/5 (triage/fresh.md entry #4)

**Date:** 2026-11-30.

**Problem.** Source: A. A. Dobrynin, arXiv:2611.09416 (submitted 2026-11-12), "A 4-regular graph with 4/5 of its vertices satisfying the Šoltés property".

- A vertex v of a connected graph G is a *Šoltés vertex* if G − v is connected and W(G − v) = W(G), where W is the Wiener index.
- R₀(G) = (number of Šoltés vertices) / |V(G)|.
- Dobrynin gives a 4-regular graph of order 2400 with R₀ = 4/5. It is built from AT4val[480,150] by replacing each vertex with a 4-cycle plus a hub.
- **Open question:** is there a connected G ≇ C₁₁ with R₀(G) > 4/5?
- Wording check: the definitions above are taken verbatim from the paper's LaTeX source, downloaded to `dl/arxiv/2611.09416/Soltes45.tex`.
- C₁₁ itself has R₀ = 1. Before this paper the record was 2/3 (Akhmejanova et al. 2023; Cambie 2026, eight graphs).

## Sources checked (all 2026-11-30)

| # | Source | Result |
|---|---|---|
| 1 | AFTD `rainwangphy/aftd-platform` `web/data/kb.json.gz` (re-pulled; generated 2026-11-30T16:13Z; last commit 16:23Z) | Entry **OP-1320** ("Existence of Graphs Distinct from the 11-Cycle with Šoltés Fraction Exceeding 4/5", source 2611.09416) is `open`, `links: []`. Related entries: OP-959 (Šoltés' problem, open), OP-960 (> 2/3, `reported_solved`, which is Dobrynin's 4/5 graph), OP-1978 (asymptotic 4-regular family with liminf ≥ 4/5, open, with a failed "Experiment 32742" on circulant wheel replacements). AFTD Lean declarations exist only for `wiener_index` and twin-independent-set lemmas from 2611.01808. None settles the question. |
| 2 | lefttosolve2/open-math-agents (re-pulled as a full zip of `main`; grepped all `.lean`/`.md`) | No Šoltés material. The only "Wiener" hits are unrelated OEIS sequences (a192023, a165910, a228320, a302298). |
| 3 | arXiv API: `all:Soltes`; `abs:"Wiener index" AND abs:vertex`, newest first | Only Dobrynin's two November papers (2611.09416, 2611.01808), plus "Šoltés problem for the Kirchhoff index" (2026-10-09), a different invariant. Nothing newer on the 4/5 question. |
| 4 | GitHub: `gh search repos soltes`, `gh search code "Soltes fraction"` / `soltes` | `StijnCambie/Soltes` (last push 2025-02-19) has notebooks for VT graphs up to order 47, the eight 2/3 graphs, arc graphs of cubic arc-transitive graphs up to 10000 vertices with hubs, and Šoltés digraphs/hypergraphs. It has no fraction above 2/3. `basedpolymer/chemistry-open-problems/kirchhoff-soltes-beta-families` is a Kirchhoff-index variant, not this problem. |
| 5 | Zenodo API: "Soltes Wiener", "Wiener index" Soltes | Nothing relevant. |
| 6 | MathOverflow (StackExchange API, q=Soltes) | No hits. |
| 7 | Posers' own work | Dobrynin 2611.01808: an infinite family with fraction > 0.5275. Cambie, arXiv:2406.03451 (AMC 2026): a conditional construction giving ≈ 5/7 if near-Moore arc-transitive 7-regular graphs of girth ≥ 58 exist. Its "pendant tree" tuning trick is reused in our analysis. Cambie's VT search: VT graphs of order ≤ 47 all have W(G) − W(G − v) ≥ 21 when diam ≥ 4. |
| 8 | Google Scholar citations of 2611.09416 | Not checkable from here (no Scholar access). The paper is 18 days old. |

**Verdict:** the problem is **open**. No sweep (AFTD, lefttosolve2), repository or preprint claims a graph with R₀ > 4/5. The attempt went ahead.
