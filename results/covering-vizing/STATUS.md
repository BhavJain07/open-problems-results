# STATUS: ALREADY SOLVED ELSEWHERE

Conjecture 1.1 of arXiv 2611.15599 (Cieliebak–Cieliebak) is **false**. lavidal/SolvedConjectures disproved it on 29 Nov 2026, with a Lean 4 proof of the disproof and of a general (2,2)→4 bound.

- Their counterexample, re-verified independently here:
  - X = {0,2,6,8} ⊂ ℝ/12ℤ and Y = {0,3,8,9,14,15,20} ⊂ ℝ/23ℤ, with arc metrics and r = 5.
  - cov(X)=2, cov(Y)=3, cov(X×Y,d_1)=5.
- We stopped as soon as the status check found this, as the pipeline rule requires. No Lean file was written under formal/Formal/CoveringVizing/, because a faithful one already exists upstream.
- Our own search before the hit (about 2 min) found no counterexample. It covered distance-k domination on C_m□C_n for m,n ≤ 12 and k ≤ 4, and a short local search over integer metrics on 4–6 points.
- See STATUS_CHECK.md (sources) and WRITEUP.md.
