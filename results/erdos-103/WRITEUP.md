# Erdős #103 and #99: minimum-diameter 1-separated point sets. Attempt write-up (2026-11-29)

**Outcome: PARTIAL.** Neither problem is solved. We have one formalised structural lemma, a rigorous h(8) = ⊤ (which rests on Bezdek–Fodor), exact triangular-lattice data, and a numerical catalogue for n ≤ 50 that matches every best-known value. Nothing here beats a record, and no configuration is proved optimal for n ≥ 9.

Notation: D(n) is the minimum diameter of n points in R² with pairwise distances ≥ 1. A *minimiser* is an n-set attaining D(n). h(n) counts minimisers up to congruence, valued in ℕ∞, as in formal-conjectures `103.lean`.

## 1. Status
See `STATUS_CHECK.md`. Both problems are open. Exact D(n) is known only for n ≤ 8 (Bateman–Erdős 1951, Bezdek–Fodor 1999). Best-known values for n ≤ 50 are in E. Friedman's table, which is actively updated in 2026. Someone on the site is listed as "currently working on" #99.

## 2. Rigorous results

### 2.1 Free-point lemma (Lean, sorry-free, standard axioms)
`formal/Formal/Erdos/E103.lean`, theorem `Erdos103.h_eq_top_of_free_point`:

> Let n ≥ 2, A' a finite set, c ∈ R², r > 0. Suppose that for every q in the open ball B(c,r) the set A' ∪ {q} is a minimiser for n. Then h n = ⊤.

The proof uses SS(A) = Σ_{x,y∈A} |x−y|², which is invariant under congruence. Along a ray q_t = c + t u with a suitably chosen unit vector u, SS(A' ∪ {q_t}) is strictly increasing in t ∈ [0,r). So the sets for t_i = r i/(k+1) are k pairwise incongruent minimisers, for every k.

- The definitions (`separatedSets`, `IsMinimiser`, `Congruent`, `h`, and `Metric.IsSeparated'`) are copied verbatim from formal-conjectures commit 7efc6d1b.
- Checked with `lake env lean Formal/Erdos/E103.lean`, no errors. `#print axioms` gives [propext, Classical.choice, Quot.sound].

Consequence: for #103, h(n) = ⊤ whenever some minimiser has a "rattler", meaning a point that can move freely in an open set. This also holds whenever a point merely satisfies its active constraints strictly to first order, because a strictly feasible direction gives an open set of positions. **#103 therefore splits by n.** For n with a non-rigid minimiser, h(n) = ⊤ for this trivial reason. The real content of "h(n) → ∞" is whether rigid, essentially unique minimisers happen for infinitely many n.

### 2.2 h(8) = ⊤ (paper proof, uses Bezdek–Fodor)
Bezdek–Fodor: D(8) = 1/(2 sin(π/14)), attained by the unit-side regular heptagon (circumradius R = 1/(2 sin(π/7))) plus one interior point. Take the centre disc of radius ρ = (R−1)/2 > 0; this is positive because sin(π/7) < sin(π/6) = 1/2. For any q in it and any vertex v:
- |q−v| ≥ R−ρ > 1;
- |q−v| ≤ R+ρ = (3R−1)/2 < 2R·sin(3π/7) = D(8), since 4 sin(3π/7) > 4·(√3/2) > 3.

So every such set is a minimiser, and §2.1 gives h(8) = ⊤. Ji–Xu–Yu (arXiv:2611.03088, Prop. 6.1) observe that the centre can move, but do not connect this to #103. This is small n and says nothing about the "large n" questions. It does show that h(n) ≥ 2 is not hard *per se* at small n.

### 2.3 Exact triangular-lattice optima (integer arithmetic, exhaustive)
`lattice.py` uses exhaustive maximal-clique enumeration on Z[ω] with exact Löschian norms. For each squared-diameter bound N ≤ 52 it finds M(N), the largest number of lattice points with all squared distances ≤ N, and the number of maximum sets up to lattice congruence. Results are in `runs/lattice.jsonl` and `lattice_vs_best.txt`.

| N | 1 | 3 | 4 | 7 | 9 | 12 | 13 | 16 | 19 | 21 | 25 | 27 | 28 | 31 | 36 | 37 | 39 | 43 | 48 | 49 | 52 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M(N) | 3 | 4 | 7 | 9 | 12 | 13 | 16 | 19 | 21 | 24 | 27 | 27 | 31 | 34 | 37 | 37 | 42 | 45 | 45 | 49 | 55 |
| # max sets | 1 | 2 | 1 | 2 | 1 | 1 | 2 | 1 | 1 | 2 | 1 | 1 | 1 | 2 | 1 | 1 | 1 | 2 | 4 | 10 | 1 |

For 4 ≤ n ≤ 50, the best lattice subset equals the best-known value only at **n = 7, 31, 42** (D² = 4, 28, 39). For every other n the best configurations are off-lattice. So for n ≤ 50 the optimal sets are not lattice subsets, though they contain many lattice-like unit triangles.

## 3. Numerical results (not proofs)
Method: multistart penalty relaxation followed by SLSQP on min t subject to 1 ≤ |x_i−x_j|² ≤ t (`opt.py`; 2000 starts per n for n ≤ 30, 300 for n = 31–50). For 31–50 this was followed by seeded basin hopping from the exact lattice optima and earlier bests (`opt2.py`, 400 iterations). Analysis (`analyse.py`) finds contacts and diameter pairs (tolerance 1e-6), unit triangles, and free points. A free point is one with a strictly feasible single-point motion, found by LP. `certify.py` rounds each best configuration to rationals and computes M/m exactly. This **certifies upper bounds** D(n)² ≤ value (`certificates.txt`).

- **Reproduction:** the best found matches Friedman's best-known value for every n = 4..50 (to the 5 decimals he lists), including the 2026 records at n = 16, 21, 22, 29, 32–50. We found nothing better. Our values for n ≤ 8 match the theorems.
- **#99 (unit triangles):** every best-found configuration for **10 ≤ n ≤ 50** contains a unit equilateral triangle. In every case at least one such triangle uses no free point, so it cannot be removed by moving rattlers. Configurations with none: n = 4, 5, 6, 8, 9 (the n = 9 best-known, D² ≈ 6.60098, has no unit triangle). We also looked for triangle-free *near*-optima in the stored pools (≤ 60 distinct local optima per n within 2% of the best), counting a triple as a triangle if all three distances are < 1+10⁻³ (`triangle_free_gap.txt`). The closest triangle-free local optima trail the best by 0.04% (n=16), 0.13% (n=30), 0.22% (n=14), 0.27% (n=32), 0.40% (n=10), 0.61–0.62% (n=22, 31). For most n ≥ 33 the pool contained none. Using the looser tolerance 10⁻⁶ gives spurious "0.00%" gaps at n=27, 38, 40, 48. Those are unconverged copies of the optimum, with a near-triangle within 10⁻⁵ of unit, and are not real. **No counterexample candidate:** triangle-free configurations are close competitors at some n ≤ 32 but never tie. The data is consistent with Erdős's conjecture from n = 10 on, but n ≤ 50 is far from "sufficiently large".
- **#103 (h(n)):** about half the best configurations for 9 ≤ n ≤ 50 have a free point: n = 11, 18, 20, 21, 25, 26, 28, 34, 35, 36, 38, 39, 40, 41, 42, 44, 45, 46, 47, 49, 50. Clear interior rattlers, with exact slack ≥ 0.01 in the rational certificate, appear at n = 11, 20, 21, 34, 38, 39, 41, 47, 49; n = 8 is also rigorous, §2.2. *If* these configurations are optimal, §2.1 gives h(n) = ⊤ for those n.
- **Rigid optima:** the other n (9, 10, 12–17, 19, 22–24, 27, 29–33, 37, 43, 48) have best configurations with no free point. Within our tolerance and pool, each has a single core configuration. Exceptions: n = 43 has two near-tied local optima (6 vs 7 unit triangles) differing by about 1e-7 in D, so either a genuine near-tie or incomplete convergence; n = 48 has three cores with equal D, which may be a flex. Highly symmetric rigid examples: n = 12 (D² = 5+2√3), 19 (8+4√3), 24 (14+4√3), 31 (28, lattice), 37 (csc²(π/18)). For such n, h(n) = 1 is plausible.
- **Interpretation:** the evidence does not favour h(n) → ∞ through "many genuinely different rigid optima". Distinct near-optimal local minima almost always differ in D. Rigid, apparently unique optima keep appearing up to n = 50. If they appear for infinitely many n, the answer to #103 is **no**: liminf h(n) = 1, even though h(n) = ⊤ for many other n. This is heuristic only.

## 4. What is new
1. A formal reduction (Lean): any minimiser with a free point gives h(n) = ⊤. Rigorous corollary: h(8) = ⊤. As far as we found, neither point is stated anywhere in connection with #103.
2. An exhaustive triangular-lattice table up to D² = 52 with counts of incongruent maximum sets, and the observation that lattice subsets are optimal only at n = 7, 31, 42 for n ≤ 50.
3. A unit-triangle and rattler census of best-known configurations for n ≤ 50. Friedman's table gives pictures only. Rational coordinates and exact upper-bound certificates are in `best.json` and `certificates.txt`.

## 5. Caveats
- No optimality is proved for n ≥ 9. Every statement about #99 and #103 at n ≥ 9 is conditional on the best-known configurations being optimal, and n ≤ 50 may well not be "sufficiently large".
- Triangle and free-point detection use numerical tolerances (1e-6, LP threshold 1e-7). Rattlers with slack around 1e-4 (e.g. n = 25, 40, 46, 49 p10) are marginal.
- "Single core" means one within our saved pool (≤ 60 configurations per n, tie tolerance 1e-7 relative). It is not a proof of uniqueness.
- The search found but did not beat existing records, so the numerics have no record-level novelty.

## Files
`STATUS_CHECK.md`, `opt.py`, `opt2.py`, `lattice.py`, `analyse.py`, `certify.py`, `runs/` (raw JSONL and logs), `analysis.txt`, `certificates.txt`, `triangle_free_gap.txt`, `lattice_vs_best.txt`, `best.json`, `best_small.json`, `dl/` (fetched sources, untrusted). Python env: `.venv` (numpy, scipy, networkx). Lean: `lean/Formal/Erdos/E103.lean`.
