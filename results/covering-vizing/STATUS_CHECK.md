# Status check: Cieliebak–Cieliebak covering conjecture (arXiv 2611.15599, Conj. 1.1)

Checked 2026-11-30. **Verdict: ALREADY SOLVED ELSEWHERE (disproved, with a Lean 4 proof). Attempt stopped.**

## The problem (taken from the arXiv source, cov13.tex)
- cov(X,d,r) is the least n such that X is covered by n closed r-balls centred at points of X (their ILP in §"random metric spaces" uses centres in X). It is ∞ if no such n exists.
- d_p on X×Y. Conjecture 1.1 uses p=1 (the sum metric): cov(X×Y,d_1,r) ≥ cov(X,r)·cov(Y,r) for all metric spaces X, Y and all r>0.
- What the paper proves:
  - The reduction from compact to finite spaces.
  - The extremal-pair induction. Hence the d_∞ (and so d_1) inequality holds when X is a subset of a metric tree. This recovers Vizing's conjecture when one factor is a tree, and when b_1 = 1 for both factors.
  - The Z/4 example shows that p>1 fails.
  - Lemma 3.x: X=Z/4, r∈[1,2) gives cov ≥ 4.
  - The infinitesimal (small-r) version for Finsler manifolds of dimension >5, and for Riemannian manifolds of dimension >2.
  - Random Vershik metrics gave no counterexample.

## Sources checked
| # | Source | Date | Result |
|---|---|---|---|
| 1 | arXiv abs + e-print source of 2611.15599 | 2026-11-30 | Statement as above. v1 of 11 Nov 2026. |
| 2 | arXiv API: "covering number" AND Vizing; abs:Cieliebak AND covering | 2026-11-30 | No follow-up papers. |
| 3 | **GitHub code search "2611.15599"** | 2026-11-30 | **HIT: `lavidal/SolvedConjectures`** (commit 2fa62478, 29 Nov 2026), files `papers/cieliebak-product-metric-covering/{PROOF.md,paper.tex}`, `SolvedConjectures/ProductMetricCovering.lean`, `scripts/cieliebak_product_metric_covering/{verify.py,verify_minimality_z3.py}`. |
| 4 | lefttosolve2/open-math-agents, re-pulled (HEAD 8e72fbd2, 30 Nov 2026) | 2026-11-30 | No hits for Cieliebak or 2611.15599. The "sum metric" hit (mo-359177) is an unrelated Menger-convexity question. Its Vizing files are Clark–Suen and Suen–Tarr variants of the graph conjecture. |
| 5 | AFTD kb.json.gz, re-pulled (rainwangphy/aftd-platform, 30 Nov 2026) | 2026-11-30 | No hits for 2611.15599, Cieliebak, "sum metric" or "Covering numbers of metric". |
| 6 | Zenodo / Scholar | — | Not needed once #3 settled it. |

## What lavidal/SolvedConjectures claims (29 Nov 2026)
1. **Disproof.**
   - Setup: X4 = {0,2,6,8} ⊂ ℝ/12ℤ and Y7 = {0,3,8,9,14,15,20} ⊂ ℝ/23ℤ, each with the circle arc metric, and r = 5.
   - Covering numbers: cov(X4)=2, cov(Y7)=3 and cov(X4×Y7,d_1)=5 < 6.
   - Product cover: the centres (0,3), (0,14), (6,8), (8,20), (2,15).
2. Minimality of (4,7) among (2,3)→5 counterexamples, via Z3.
3. Variants:
   - a 6×10 counterexample with ratio 3/4;
   - a "thickened" counterexample made of 1-manifolds with boundary;
   - a Euclidean hybrid.
4. A theorem for all metric spaces: cov(X),cov(Y) ≥ 2 ⇒ cov(X×Y,d_1) ≥ 4.
5. Lean 4: `ProductMetricCovering.not_cieliebak_covering_conjecture`.
   - Claim: no sorry, no native_decide, standard axioms only.
   - We did not build it.
   - Fidelity of the statement, read by us:
     - cov is the iInf over Finsets of centres in X whose closed balls cover X, valued in ℕ∞.
     - SumProd carries dist = d_X + d_Y.
     - The theorem says ¬ ∀ X Y [MetricSpace] r>0, cov X r * cov Y r ≤ cov (SumProd X Y) r.
   - This is a faithful statement of Conjecture 1.1.

## Independent verification (ours)
- `code/verify_lavidal.c` is an exact branch-and-bound set cover, written independently.
- Output: `cov X=2 cov Y=3 cov XxY=5`. **The counterexample is correct.**
