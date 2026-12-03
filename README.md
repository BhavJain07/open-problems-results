# Open problems: attempted, audited, and machine-checked where possible

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24763264.svg)](https://doi.org/10.5281/zenodo.24763264)

Results of a systematic attempt (Nov–Dec 2026) on recognised open problems: Erdős problems, the Kourovka notebook, Tao's Equational Theories Project, and questions posed in recent arXiv papers. Every attempt began with a novelty search. Every claimed result was re-checked by an **independent adversarial audit**: separately written code plus a literature search. Outcomes are reported honestly, including the many problems that turned out to have been solved first by someone else.

**Author:** Bhav Jain. This work was carried out with substantial assistance from AI systems (Anthropic Claude) under the author's direction. All claims were independently re-verified, and the author is responsible for any errors.

## Headline results

1. **Every signed graph on 8 vertices is switching-reconstructible.** This answers the 8-vertex question of Bondy–Mercier (2011), as posed in arXiv:2611.13901. Any counterexample must have n ≥ 12 with 4 | n. Paper: [`results/signed-reconstruction/paper/main.pdf`](results/signed-reconstruction/paper/main.pdf) · preprint DOI [10.5281/zenodo.24768958](https://doi.org/10.5281/zenodo.24768958)
2. **Erdős #580, vertex form of the Erdős–Füredi–Loebl–Sós conjecture, holds for all n ≤ 25** (previous frontier: n ≤ 21). Each case has dual certificates (LRAT checked by cake_lpr, and DRAT). Paper: [`results/erdos-580/paper/main.pdf`](results/erdos-580/paper/main.pdf) · preprint DOI [10.5281/zenodo.24768995](https://doi.org/10.5281/zenodo.24768995)
3. **The edge-Folkman number F_e(3,3; K₄ with one edge subdivided) exists.** This settles the last open 5-vertex case (Hassan–Radziszowski–Van Overberghe 2026), via Reiher–Rödl's girth Ramsey theorem. Paper: [`results/folkman-5v/paper/main.pdf`](results/folkman-5v/paper/main.pdf) · preprint DOI [10.5281/zenodo.24768997](https://doi.org/10.5281/zenodo.24768997)
4. **Erdős #85: R(C₄, K₁,₃₉) = 46, i.e. f(46) = 7** (previously 46 or 47 in the Radziszowski survey DS1.18 and Boza 2024). Hand lemmas reduce it to one case, which is a SAT instance with symmetry breaking proved sound; DRAT-checked, re-solved by a second solver, and audited. Paper: [`results/erdos-85/paper/main.pdf`](results/erdos-85/paper/main.pdf) · preprint DOI [10.5281/zenodo.24768980](https://doi.org/10.5281/zenodo.24768980)

5. **Parrondo's games: ABABB is the optimal open-loop strategy** (first rigorous proof of a long-standing numerical observation; Lean for ε = 1/200). Paper: [`results/parrondo-atlas/paper/main.pdf`](results/parrondo-atlas/paper/main.pdf) · preprint DOI [10.5281/zenodo.24769001](https://doi.org/10.5281/zenodo.24769001)

6. **Tamura–Shafer problem: semigroups of order ≤ 7, and all non-3-nilpotent semigroups of order 8, are determined by their power semigroups**, plus an infinite 3-nilpotent class (open about 60 years in general; 1.6M semigroups, two independent programs plus audit). Paper: [`results/tamura-shafer/paper/main.pdf`](results/tamura-shafer/paper/main.pdf) · preprint DOI [10.5281/zenodo.24787883](https://doi.org/10.5281/zenodo.24787883)

**Further papers on partial results:** [Milojević–Sudakov](results/milojevic-sudakov/paper/main.pdf) (≤ 10 weights), [distance-r Vizing](results/covering-vizing-graph/paper/paper.pdf) (profile method), [Kourovka 20.51](results/kourovka-20.51/paper/main.pdf) (to 3.2·10¹¹), [2-planar χ](results/two-planar-chi/paper/paper.pdf).

## All attempts

| Outcome | Problem | Result | Lean | Folder |
|---|---|---|---|---|
| ✅ Solved | **Edge-Folkman number F_e(3,3; K₄ with one edge subdivided)** | Exists. This settles the last open 5-vertex case (Hassan–Radziszowski–Van Overberghe 2026) by connecting it to Reiher–Rödl's girth Ramsey theorem. The proof is audited; the general criterion was already known (Wigderson's notes). | Lean, conditional on the Reiher–Rödl theorem as a hypothesis | [`results/folkman-5v/`](results/folkman-5v/) |
| ✅ Solved | **Bondy–Mercier: non-reconstructible signed graphs on 8 vertices?** | No: every signed graph on 8 vertices is switching-reconstructible (exhaustive over 5.9·10⁸ graphs, two independent implementations), so any counterexample needs ≥ 12 vertices. Independently re-derived in an audit (full recomputation without the reduction). This also refutes a claim in Tan's thesis. Under the weaker 'up to global sign flip' notion, 7,085 counterexamples exist. | Definitions, the paper's 4-vertex pair, and an 8-vertex weak pair in Lean | [`results/signed-reconstruction/`](results/signed-reconstruction/) |
| 🆕 New (rigorous) | **Parrondo's games: is ABABB the best open-loop strategy?** | Yes: first rigorous proof (exact Bellman certificate) that ABABB is optimal among all open-loop strategies for every house edge ε ∈ [0, 0.0936], and ABABABB beyond; previously known only numerically (Dinis 2008; Velleman–Wagon). Audited twice. | ε = 1/200 case fully in Lean (all sequences, kernel-checked) | [`results/parrondo-atlas/`](results/parrondo-atlas/) |
| 🆕 New (certified) | **Tamura–Shafer problem (finite semigroups): does P(S) ≅ P(T) imply S ≅ T?** | Settled for all semigroups of order ≤ 7 (1,627,672) and for every non-3-nilpotent semigroup of order 8 (22.5M classes); also proved for an infinite class of 3-nilpotent semigroups at every order, and showed that singletons are not intrinsic in P(S). Two independent programs plus two independent audits. The general finite problem, open about 60 years, remains open; order 8 is open only for 3-nilpotent, non-monochromatic semigroups. | Definitions, statement and orders 1–2 in Lean | [`results/tamura-shafer/`](results/tamura-shafer/) |
| 🆕 New certified frontier | **Erdős #580 (Erdős–Füredi–Loebl–Sós, vertex form)** | Certified for all n ≤ 25 (previous frontier n ≤ 21). 984 SAT instances, each with two independently checked proofs; audited. | Statement and reduction steps in Lean; the SAT part is certified by LRAT/DRAT | [`results/erdos-580/`](results/erdos-580/) |
| 🆕 New value | **Erdős #85 (C₄-free minimum degree: f(46), f(49))** | New value: f(46) = 7, i.e. R(C₄, K₁,₃₉) = 46 (previously 46 or 47). Hand lemmas plus DRAT-checked SAT, independently audited. for f(49), 52 of 126 sub-cases are certified; f(51) and f(53) are still open. | — | [`results/erdos-85/`](results/erdos-85/) |
| ◐ Partial | **Kourovka 20.51 (MacHale: class numbers of odd-order groups)** | Verified for every odd t ≤ 3.2·10¹¹ (two independent programs, byte-identical; previously 10⁷ published), infinitely many cases via Iwaniec, density ≥ 0.943. Also: Buckley–MacHale's Problem 7, read literally, is false (n = 21). Reduction is prior work (Buckley–MacHale 2013; Left to Solve). | Reduction and conditional theorem in Lean | [`results/kourovka-20.51/`](results/kourovka-20.51/) |
| ◐ Partial | **Milojević–Sudakov: P[ΣwᵢXᵢ ≥ p] ≥ p for p ≤ 1/3** | A computer-assisted proof for up to 10 weights (previously 7; 195,675-node certificate, independently checked), plus 44 new parameter values where it holds, including 3/10. Product closure turned out to be prior work. Paper written. | Product closure (quantitative) and reduction in Lean | [`results/milojevic-sudakov/`](results/milojevic-sudakov/) |
| ◐ Partial | **Distance-r Vizing for graphs: is γ_r(G□H) ≥ γ_r(G)·γ_r(H) for r ≥ 2? (our follow-up)** | No counterexample: certified for all pairs with r = 2 up to 13 vertices and r = 3, 4 up to 16. New 'profile method' proves it for a fixed G against every partner H; any counterexample needs a factor with γ_r ≥ 3 and ≥ 14 (r = 2) or ≥ 17 (r = 3, 4) vertices. Packing bound; independently audited. | Packing bound, path factor (all n, r) and averaging bound in Lean | [`results/covering-vizing-graph/`](results/covering-vizing-graph/) |
| ◐ Partial | **Erdős #902 (Schütte tournaments, f(4))** | No Cayley S₄ tournament on any group of odd order 47–65; the Paley tournament on 67 vertices is the unique circulant at 67. Audited. | — | [`results/erdos-902/`](results/erdos-902/) |
| ◐ Partial | **Tao's Equational Theories: does 677 ⇒ 255 in finite magmas?** | A fibre-reduction lemma, plus certified exclusion of bundles over the base B₃₁ with fibres of size 2–4. Still open. | Lemmas in Lean | [`results/etp-677-255/`](results/etp-677-255/) |
| ◐ Partial | **Kotzig's conjecture, smallest open case K₆₄** | Any perfect 1-factorisation of K₆₄ has at most 63 automorphisms; the known search method would cost about 1,500 core-years. | Burnside counting step in Lean | [`results/kotzig-k64/`](results/kotzig-k64/) |
| ◐ Partial | **Is there an 8-chromatic 2-planar graph?** | None on 14 or fewer vertices; optimal 2-planar graphs with up to 32 faces (n ≤ 50) are 6-colourable. New: no 2-planar graph on ≥ 15 vertices has independence number ≤ 2 (closing the α = 2 route to χ = 8); a 2-planar graph on ≤ 19 vertices has at most 5n − 11 edges. P₁₃ is a possibly new example meeting the Plummer–Toft bound with equality. Round 1 audited; the α ≤ 2 theorem is confirmed by two independent enumerators. | — | [`results/two-planar-chi/`](results/two-planar-chi/) |
| ◐ Partial | **Erdős #366 / #364 (consecutive powerful numbers)** | No example up to 10³¹ (previously 10²²). | Lemmas behind the test in Lean | [`results/erdos-366/`](results/erdos-366/) |
| ◐ Partial | **Erdős #1073 (composites dividing n!+1)** | The table extended to 10¹² (29,985 terms); evidence that the answer is NO (count ≈ 18.8·√x/(log x)²). | Unboundedness in Lean | [`results/erdos-1073/`](results/erdos-1073/) |
| ◐ Partial | **Erdős #103 / #99 (minimum-diameter point sets)** | A Lean lemma (a free point gives infinitely many optimal shapes); h(8) is infinite; a census of the best configurations for n ≤ 50. | Free-point lemma in Lean | [`results/erdos-103/`](results/erdos-103/) |
| ↻ Replication | **Erdős #475 (Graham's rearrangement)** | Independently re-verified every prime p ≤ 41; this replicates the existing frontier. | p ≤ 11 in Lean (kernel decide) | [`results/erdos-475/`](results/erdos-475/) |
| ○ No progress | **A graph other than C₁₁ with Šoltés fraction above 4/5?** | No example found; Lean tooling is ready for any candidate. | Statement in Lean | [`results/soltes-fraction/`](results/soltes-fraction/) |
| ○ No progress | **Two-defective group testing: is 328 items maximal for 11 tests? (Karpelevitch)** | No 329-item strategy found; proving optimality is far beyond the budget. Side result: the first machine-checked proof of the known bound A(11) ≥ 328. | Solvable 328 11, a full kernel-checked strategy (33,503 tests) | [`results/group-testing-329/`](results/group-testing-329/) |
| ○ No progress | **Five sages, three symbols, no seat labels (Khovanova–Knop Question 12)** | Unresolved: no solver finished (6 h). Heuristics suggest NO. Lean statement plus a checker: any future protocol table becomes a Lean proof immediately. | Statement, checker, and the 4-symbol control case in Lean | [`results/five-sages/`](results/five-sages/) |
| ✗ Solved elsewhere first | **All-even point sets (Kalmanovich–Nivasch)** | The main conjecture was refuted elsewhere days earlier. We found a smaller 164-point counterexample, and a Lean-proved half-turn obstruction. | Half-turn obstruction in Lean | [`results/all-even/`](results/all-even/) |
| ✗ Solved elsewhere first | **Berndt et al. Conjecture 1.1 (S(k) > 0)** | Mostly done by others (Fraser 2026); still open between 6·10⁶ and an ineffective threshold. | Small cases in Lean | [`results/berndt-S/`](results/berndt-S/) |
| ✗ Solved elsewhere first | **Union-closed sets constant** | Made rigorous and improved by Costa–Sadhu and by Jiang (2026); we re-certified it independently. | Certificate lemmas in Lean | [`results/union-closed/`](results/union-closed/) |
| ✗ Solved elsewhere first | **Cieliebak–Cieliebak covering conjecture** | Disproved (with Lean) one day before our attempt; we re-checked the counterexample. | — | [`results/covering-vizing/`](results/covering-vizing/) |
| ✗ Solved elsewhere first | **Minimum triangulation of RP⁵ (24 vertices?)** | Settled by Chang (Oct 2026); RP⁶ on 44 vertices found by Kolosov. | — | [`results/rp5/`](results/rp5/) |
| ✗ Solved elsewhere first | **Regular icosahedron with a rational point on every face (MathOverflow)** | Answered NO by Levit (Nov 2026), with a Lean proof. | — | [`results/icosahedron-rational/`](results/icosahedron-rational/) |

Each folder contains:
- `STATUS.md`: the outcome;
- `STATUS_CHECK.md`: the novelty and status search, with dates;
- `WRITEUP.md`: methods and results;
- `audit/AUDIT.md`: the independent adversarial audit, where one was done;
- code, certificates and logs.

## Lean 4

`lean/` is a Lake project (Lean v4.36 + Mathlib; see `lean-toolchain` and `lake-manifest.json`). To check everything:

```
cd lean
lake exe cache get
lake build
```

- No file uses `sorry` or `native_decide`. `#print axioms` reports only `propext`, `Classical.choice` and `Quot.sound`.
- `GroupTesting/Bound328.lean`, a kernel check of a 33,503-test strategy that takes about 45 minutes, is left out of the default build. Check it on its own with `lake env lean Formal/GroupTesting/Bound328.lean`.
- Each write-up states precisely what is and is not formalised. Several large exhaustive computations are certified by SAT proofs or by independent re-implementation, not by Lean.

## Large data

Clause files, certificates and term lists are attached to GitHub releases: **data-v1** (`open-problems-data-v1.tar.gz`) and **data-v2** (`open-problems-data-v2.tar.gz`, additions from the Dec 2 round). SHA-256 sums for the latest are in `DATA_SHA256SUMS.txt`. The tarball keeps the same paths as `results/`.

## Citation

Please cite the archived version: Bhav Jain, *Open problems: attempted, audited, and machine-checked results*, Zenodo, [doi:10.5281/zenodo.24763264](https://doi.org/10.5281/zenodo.24763264) (this DOI always resolves to the latest version). See also `CITATION.cff`.

## Licence

- Code: MIT (see `LICENSE`).
- Text, data and certificates: CC BY 4.0.
- Third-party data keeps its original licence and attribution, as noted in each folder (e.g. `group-testing-329/data/`, CC BY 4.0, Karpelevitch).
