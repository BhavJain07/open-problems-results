# Status check: doubly saturated R(3,t)-good graphs, even t

Checked 2026-12-06. Short verdict: **the only even t still open in the literature are t = 12 and t = 14.** Every other even t ≥ 8 is covered, but some of that coverage is unpublished. The scout's line "even t ≥ 12 open" is out of date. It missed a public GitHub repository from August 2026.

## Definitions (from arXiv 2604.21187, §1.1)

- **R(s,t)-good.** A graph is R(s,t)-good if it has no K_s and no independent set of size t.
- **Doubly saturated R(s,t)-good.** A graph is doubly saturated R(s,t)-good if:
  - it is R(s,t)-good;
  - adding any edge, or removing any edge, gives a graph that is not R(s,t)-good;
  - neither G nor its complement is complete.
- **The case s = 3.** G is triangle-free with α(G) ≤ t−1. Adding any non-edge creates a triangle, i.e. G is maximal triangle-free (equivalently diameter ≤ 2 for these graphs). Deleting any edge creates an independent t-set. This forces α(G) = t−1 exactly.
- **DS(s,t)** is the least order of such a graph.
- **Question history.** Albertson and Berman (1980, as reported by Grinstead–Roberts 1982) asked whether any such graph exists besides C5. Grinstead and Roberts asked whether there are more than their four.
- **Conjecture 1 of 2604.21187.** For all 3 ≤ s ≤ t with (s,t) ∉ {(3,4),(3,6)}, a doubly saturated R(s,t)-good graph exists.
- **Conjecture 2 of 2604.21187.** For odd t ≥ 17, Circ(5t−10, [t−4,t−3] ∪ [t+1,(3t−9)/2] ∪ {(3t−5)/2} ∪ {2t−4}) is doubly saturated R(3,t)-good. The authors checked it for t ≤ 63.

## What each source establishes for s = 3

| source | content |
|---|---|
| arXiv 2604.21187v1 (Przybocki–Mackey–Heule–Subercaseaux, 23 Apr 2026) | t = 3: C5 is the unique graph. t = 4 and 6: none exist. t = 5: Circ(13,{1,5}) is the unique graph. t = 7: smallest is on 20 vertices (vertex-transitive, not circulant). t = 8: two graphs on 25 vertices, none on ≤ 21. t = 9: the unique R(3,9) graph on 35 vertices. t = 10: over 100 graphs on 39 vertices. Also states Conjecture 2 and proves DS(s,t) ≥ 2s+2t−7 in general. |
| arXiv 2608.06440v1 (Saigal–Parthasarathy, 6 Aug 2026) | Proves Conjecture 2 (odd t ≥ 17, n = 5t−10), formalized in Lean. Does not treat even t. |
| GitHub `danielwang546/doubly-saturated-ramsey` (Daniel Wang with Claude/Aristotle; pushed 7 Aug 2026; **not on arXiv**) | "Theorem A": for every **even t ≥ 20**, the circulant Circ(5t−10, {Q} ∪ {2Q−4, 2Q−2, 2Q−1} ∪ {2Q+3} ∪ [2Q+5, 5Q/2]) with Q = t−2 is doubly saturated. There is a human-readable proof (`proofs/even_theorem_proof.md`) and a Lean formalization that uses `native_decide`. **t = 16**: sporadic Circ(70, {5,15,16,24,25,28,34,35}). **t = 18**: circulants exist exactly at n ∈ {87, 88, 89, 92, 94} among n ≤ 108, e.g. Circ(87, {1,4,9,11,21,23,31,37}); none on 80. Odd t = 11, 13, 15: circulants at n = 45, 55, 65. The README says: "resolve the s = 3 case of Conjecture 1 for every t except t = 12 and t = 14". |
| arXiv API full-text search for "doubly saturated" and "R(3,t)-good" | Only the two papers above. |
| GitHub search for "doubly saturated" | The two repositories above, plus mirrors and paper digests. |

## Resulting map for s = 3

- **Settled:** t = 3, 5, 7, 8, 9, 10 (2604.21187). Odd t ≥ 11: 2608.06440 for t ≥ 17; the Wang repository for t = 11, 13, 15. Even t = 16, 18 and all even t ≥ 20: Wang repository only.
- **Nonexistence:** t = 4 and t = 6.
- **Open: t = 12 and t = 14.** No example is known.

So for s = 3 the even-t "infinite family" question is already answered by the unpublished Wang repository (t ≥ 20), and by sporadic graphs for t = 16 and 18. The open content is the two cells t = 12 and t = 14. Conjecture 1 predicts that both exist.

## Independent re-verification done here (see `tools/`)

- **Checker.** `tools/dscheck.c` is an independent C bitset checker. It confirms as doubly saturated: Circ(13,{1,5}) (t = 5); Wang's t = 16 graph on 70 vertices; Wang's t = 18 graph on 87 vertices; Wang's even family at t = 20 (n = 90); the odd family at t = 17 (n = 75).
- **Circulant search.** `tools/circsearch.c` enumerates every symmetric sum-free connection set of size at most t−1. It reproduces Wang's circulant orders for t = 11, 13 and 15, and finds t = 16 at n = 70 and n = 76.
- **No circulant for t = 12 or 14.** Exhaustive search, extended by the Shearer bound to all orders: none exists for t = 12 or t = 14.
- **Vertex-transitive census.** Every vertex-transitive graph on 10–47 vertices was screened, streamed from Holt–Royle (Zenodo 4010122). The doubly saturated R(3,t)-good graphs found are only for t = 5 (13 vertices), t = 7 (20), t = 9 (35) and t = 11 (40, 45). There is none for any even t.

## Update after this session's work

Doubly saturated R(3,12)- and R(3,14)-good graphs **were found**. They are Cayley graphs on 50, 55 and 60 vertices, and α is certified with LRAT. See `RESULT.md`. With them, the s = 3 case of Conjecture 1 has an example for every t ≥ 3 except t = 4 and t = 6. Some of the cases this relies on are covered only by the unpublished Wang repository.
