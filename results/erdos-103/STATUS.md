# Erdős #103 / #99: STATUS = PARTIAL (both problems remain open)

- Status check (2026-11-29): both open on erdosproblems.com. #99 has 0 comments; #103 has 2 definitional comments. Exact optima are known only for n ≤ 8. See STATUS_CHECK.md.
- Rigorous:
  - Lean (`formal/Formal/Erdos/E103.lean`, sorry-free, standard axioms): if a minimiser has a free point (an open ball of admissible positions), then h(n) = ⊤.
  - Paper proof via Bezdek–Fodor plus the lemma: h(8) = ⊤.
  - Exhaustive triangular-lattice optima for D² ≤ 52.
  - Exact rational upper-bound certificates for the best configurations, n = 4..50.
- Numerical: every best-known value for n = 4..50 reproduced (none beaten).
  - All best configurations for 10 ≤ n ≤ 50 contain a unit triangle; no #99 counterexample candidate.
  - About half have rattlers, so h(n) = ⊤ if those configurations are optimal.
  - Rigid, apparently unique optima keep appearing (n = 12, 19, 24, 31, 37, 43, ...). This hints that liminf h(n) may be 1, i.e. #103 may be false. Heuristic only.
- Not solved; no optimality proofs for n ≥ 9. Needs an adversarial audit before any outward use.
