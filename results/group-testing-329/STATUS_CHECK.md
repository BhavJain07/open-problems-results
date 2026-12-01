# Status check: is A(11) = 328? (arXiv 2609.38489, Karpelevitch)

Date of all checks: 2026-11-30 (local), i.e. 2026-12-01 UTC for the arXiv API.

## Exact problem (from the paper's LaTeX source, v1, 29 Sep 2026)

- Population of n items, **exactly two** defectives. Adaptive tests: choose a subset T,
  the oracle returns |{defectives} ∩ T| ∈ {0,1,2}. Goal: identify the defective pair
  exactly, worst case over all C(n,2) pairs.
- A(k) = max n such that k tests suffice (OEIS A400594: 2,2,3,5,8,13,22,38,65,112,192 for
  k = 0..10, certified in the paper; k ≤ 10 exact).
- Proposition 3.4: A(11) ≥ 328 (first test 192 of 328 items; mixed child K_{192,136}
  solved by an explicit 16,177-node tree). "Maximality of 328 in eleven tests is not
  asserted. In particular, the eleven-test status of K_329 and K_330 remains open."
- The information bound C(n,2) ≤ 3^11 gives only n ≤ 595 (OEIS formula), so 328 is not
  near the counting bound; the binding constraint is the bipartite (binary-adder-channel)
  structure.
- Exact recursion (paper, App. A.3): A(11) = max{a+b : 0 ≤ b ≤ a ≤ A(10) = 192,
  M(K_{a,b}) ≤ 10}. Hence **A(11) ≥ 329 iff some K_{a,329−a}, 165 ≤ a ≤ 192, is solvable
  in 10 tests** (restriction handles larger sums). The author's data file lists
  "Sb(192:137) remains open".

## Sources checked

| # | Source | Result |
|---|---|---|
| 1 | erdosproblems.com | N/A (not an Erdős problem). |
| 2 | arXiv API: author search `au:Karpelevitch` (newest first) | 3 papers: 2609.38489v1 (source), 2609.38284v2 (Aigner majorization, star forests), 2611.09076v2 (fixed shore m ≤ 8, sharp asymptotics). Grepped the 2611.09076v2 LaTeX for 328/329/A(11)/eleven: nothing about A(11). |
| 2 | arXiv API: abstract phrase "quantitative group testing", newest first | Nothing newer than the author's papers addresses A(11). |
| 2 | Semantic Scholar citations of arXiv:2609.38489 | Only the author's two companion papers. OpenAlex topic search: nothing relevant. |
| 3 | GitHub code search `2609.38489` | Hits only in an RSS dump (ehijano/rss_fetch) and a catalogue (10m-u/open-problems-catalog: Q843/Q844 list the paper's open questions, no solution). |
| 3 | GitHub code search `Karpelevitch`; repo search "quantitative group testing", "adaptive group testing", "group testing two defectives" | No relevant code; nothing on A(11) / K_{192,137}. |
| 3 | lefttosolve2/open-math-agents tree (71,208 paths, pulled 2026-11-30, last commit 2026-11-30T19:39Z) | No file mentioning 2609 / 38489 / group testing. |
| 4 | Zenodo: search "Karpelevitch" | 3 records by the author: 23006289 (reproduction materials for this paper, v1.0.0 only), 23996093 (fixed shore), 23996063 (Aigner conjecture). None claims A(11). The 23006289 data file `pareto_sa.csv` row k=11: "328, lower ... no adjacent refutation establishes maximality, and Sb(192:137) remains open". |
| 5 | OEIS | A400594 (A(k)), rev. 13 of 2026-10-13: data stops at a(10)=192, formula "a(11) >= 328". Related A400595 (diagonal), A400600, A397581, A401942 (fixed shore). |
| 5 | MathOverflow / Kourovka | Nothing relevant. |
| 6 | First Proof / FrontierMath / Epoch | Not listed. |
| 7 | Posers' own pages | Author's own later papers (above) do not settle it. |
| 8 | AFTD `rainwangphy/aftd-platform` web/data/kb.json.gz (re-pulled 2026-11-30, last commit 2026-11-30T16:23Z) | No entry with source 2609.38489 / Karpelevitch; the only "group testing" hit is an unrelated matroid-query problem (OP-1998). |
| 9 | GitHub code search for the arXiv ID and problem name | See row 3: no solution anywhere. |

## Verdict

**OPEN** as of 2026-11-30. Unraced: not in AFTD, not in lefttosolve2, nothing on GitHub
or Zenodo beyond the author's own materials, which explicitly leave K_{192,137} open.
