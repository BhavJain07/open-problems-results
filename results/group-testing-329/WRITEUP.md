# Two-defective adaptive QGT: is A(11) = 328? Attempt report

## Problem
There are n items, exactly two of which are defective. Each adaptive test reports how many
defectives a chosen subset contains (0, 1 or 2). A(k) is the largest n for which k tests
always identify the pair. Karpelevitch (arXiv 2609.38489, Sep 2026) certifies
A(0..10) = 2, 2, 3, 5, 8, 13, 22, 38, 65, 112, 192 (OEIS A400594). He also proves A(11) ≥ 328
by testing 192 of the 328 items first and solving K_{192,136} in 10 tests. He leaves
maximality open.

By the exact recursion A(11) = max{a+b : a, b ≤ 192, M(K_{a,b}) ≤ 10}, we have
**A(11) ≥ 329 ⇔ some K_{a,329−a} (165 ≤ a ≤ 192) is solvable in 10 tests.** The author's
data files say "Sb(192:137) remains open". Status check: STATUS_CHECK.md (open and unraced).

## What was done

1. **Independent checker** (`src/check_tree.py`). It recomputes every split and accepts only
   three kinds of leaf: at most one edge, unit edges with u ≤ 3^k, or a star forest that fits
   distinct rows of Aigner's N(k). It accepts the author's K_{192,136} tree and all 130 of his
   k ≤ 8 frontier witnesses. These are copied to `data/` under CC-BY 4.0, from Zenodo
   10.5281/zenodo.23006289.

2. **Reduction of the target.** For K_{192,137} in 10 tests, any first cut (x, y) with
   80 ≤ x ≤ 112 and 57 ≤ y ≤ 80 has both pure children inside the certified K_{112,80} at 9
   tests. The mixed child is K_{x,137−y} ⊔ K_{192−x,y}. Its mass is smallest at the corner
   (112, 80), which gives the crux state **K_{80,80} ⊔ K_{112,57} at 9 tests**: mass 12,784,
   or 0.650·3^9. The known solvable analogue for 136 is K_{80,80} ⊔ K_{112,56}.

3. **Search** (`src/gt.cpp`). The state is a multiset of rectangles, with unit edges
   stripped by Lemma 2.2. Pruning uses:
   - mass;
   - Aigner's star-expansion majorization;
   - the exact n(k, m) table for k ≤ 8;
   - the author's 9-test negatives;
   - 6.9 M "can't solve" verdicts from his pareto9 solver log, used as pruning hints only.

   The search is exhaustive at k ≤ 5 and a beam search above that. The beam scores
   candidates with a capacity model fitted to the author's tree, under which a known-solvable
   child costs 0. Separately, a "threading" search added the 137th vertex to the author's
   K_{192,136} tree and repaired it locally.

   Results over ~3 h CPU on 2–3 threads:
   - Threading: every bit choice for the extra vertex fails somewhere. The deepest blocker
     is the 7-test state 61:2,46:4,28:12,27:12,21:10,20:18,20:18,15:15, at 0.97 of capacity.
     Local repairs found nothing in 90 min.
   - Direct search on K_{80,80} ⊔ K_{112,57} at 9 tests: UNKNOWN after 145k nodes in 90 min.
   - The variants K_{112,58} ⊔ K_{80,79} and K_{111,57} ⊔ K_{81,80} were only briefly tried;
     that run was stopped to stay within the thread limit.

   The solver is calibrated but weak at 7–9 tests. On the author's own 7-test sub-states it
   succeeds about 60% of the time. So these failures are **not evidence** that 329 is
   impossible.

4. **Lean side result.** `src/concrete.py` turns the certificates into one explicit adaptive
   strategy on items 0..327:
   - complete-graph recursion through A(k);
   - restriction of dominating witness nodes (Lemma 2.1);
   - Aigner's canonical L/B/R star strategy at the leaves;
   - explicit base-3 placement for unit edges.

   The result has 33,503 tests. A Python simulation checks all 53,628 pairs (depth 11, 0
   errors). Lean: `formal/Formal/GroupTesting/{Defs,S328,Bound328}.lean`.
   - **Model:** `Strat` is a ternary decision tree; a test is a bitmask and reports the number
     of defectives in it, and a leaf announces a pair. `Solvable n t` means there is a tree of
     depth ≤ t with `run s x y = (x, y)` for all x < y < n.
   - **Theorem:** `GroupTesting.solvable_328_11 : Solvable 328 11`, proved by
     `decide +kernel` through the verified Boolean checkers `depthLe` and `chkAll`.
   - **Trust:** `#print axioms` shows only propext, Classical.choice and Quot.sound.
   - **Cost:** the build takes ~50 min (the kernel check dominates). The generated file is
     3.6 MB.

   The open statement is `¬ Solvable 329 11`.

## Assessment
NO PROGRESS on the open question. A positive answer, a 10-test K_{192,137} strategy, would
plug straight into `concrete.py` and the Lean pipeline (`concrete.py 329 11 <tree>`). The
whole pipeline is ready and tested on 328. A negative answer needs an exhaustive chain at
10 tests. The author's 9-test chains took about 64 to 480 CPU-hours, which puts this far
beyond the budget here.

Suggested next steps:
- a much stronger solver at 7–9 tests, for example by porting the author's
  ordering heuristics;
- or a cluster run of his solver on K_{80,80} ⊔ K_{112,57} at 9 tests.

## Files
- `STATUS_CHECK.md`, `STATUS.md`.
- `src/gt.cpp`: search.
- `src/check_tree.py`: independent checker.
- `src/concrete.py`: explicit strategy and Lean emitter.
- `data/`: author's trees and frontier table.
- `results/run*.log`: search logs.
- Lean: `formal/Formal/GroupTesting/Defs.lean`, `S328.lean` (generated), `Bound328.lean`.
