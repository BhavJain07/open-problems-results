# Cieliebak–Cieliebak covering inequality: writeup

## Problem
- **Source:** arXiv 2611.15599, Conjecture 1.1.
- **Definition:** cov(X,r) is the minimum number of closed r-balls, centred in X, that cover X.
- **Conjecture:** for all metric spaces X, Y and all r > 0,
  cov(X×Y, d_X+d_Y, r) ≥ cov(X,r)·cov(Y,r).
- Graph metrics with r=1 give Vizing's conjecture. Graph metrics with integer r give the distance-r domination analogue.

## Outcome: already disproved elsewhere
The status check (STATUS_CHECK.md) found `lavidal/SolvedConjectures` (GitHub, 29 Nov 2026). It contains a disproof with a Lean 4 formalisation.

**The counterexample:**
- Spaces: X = {0,2,6,8} ⊂ ℝ/12ℤ and Y = {0,3,8,9,14,15,20} ⊂ ℝ/23ℤ, with induced arc-length metrics and r = 5.
- Covering numbers: cov(X)=2, cov(Y)=3, and cov(X×Y,d_1)=5 < 6.
- Product cover: the centres (0,3), (0,14), (6,8), (8,20), (2,15).

Both spaces are 4- and 7-point subsets of circles. This is consistent with the paper's results:
- tree subsets cannot be counterexamples;
- any counterexample needs at least 4 points per factor.

That repo also proves that cov(X),cov(Y) ≥ 2 implies cov(X×Y,d_1) ≥ 4 for all metric spaces. This generalises the paper's Z/4 lemma.

## What we did
1. Extracted the exact statement and results from the arXiv source, and re-pulled AFTD and lefttosolve2. Neither lists the problem.
2. Started an attack with an exact branch-and-bound set-cover solver, `code/cover.h`:
   - `code/cycles.c`: γ_k(C_m□C_n) ≥ γ_k(C_m)γ_k(C_n) holds for all m,n ≤ 12 and k ≤ 4 (graph metrics, distance-k domination).
   - `code/search.c`: local search over small integer metrics. It ran for 1 minute and found nothing. The max-coverage objective was too slow once K exceeded about 6.
3. GitHub code search for "2611.15599" found the disproof. We stopped.
4. Re-verified the counterexample independently with `code/verify_lavidal.c`: cov X=2, cov Y=3, cov X×Y=5.

## Lean
We wrote no Lean file. Upstream, `SolvedConjectures/ProductMetricCovering.lean` (`not_cieliebak_covering_conjecture`) states the conjecture faithfully: cov is the ℕ∞-valued iInf over Finsets of centres, the product carries the sum metric, and r > 0. It claims standard axioms only. We have not built it.

## Possible follow-ups (not pursued)
- Is the distance-k domination version (graph metrics, integer r ≥ 2) still open, or does it also fail? Note that the upstream counterexample is not a graph metric with integer r.
- Is cov(X×Y,d_1) ≥ c·cov(X)cov(Y) true for some constant c, such as 1/2 (Clark–Suen style)? Upstream reaches a ratio of 3/4.
