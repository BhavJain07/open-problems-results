# Supplement to "Open-loop optimality of ABABB in Parrondo's capital-dependent games"

This material was moved out of the paper. It is not needed for any proof.

## Claim status

`uv run python -m parrondo.verify` (run in `research/`) prints PASS/FAIL for each claim below.

| claim | status | content |
|---|---|---|
| baseline_harmer_abbott | PROVED | reproduction of the published drifts and fractions (5/13, 245/709, 727/1418; PHA history game) |
| ring_current_region | PROVED | Lemma 1 (ring current; classical), checked symbolically for M ≤ 10 |
| eps_thresholds | PROVED | Table 1 (exact winning thresholds) |
| optimal_gamma | PROVED | γ*, a corollary of Ethier–Lee (2009) |
| fair_plus_fair_wins | PROVED | Pyke's theorem: alternative proof plus SMT verifications |
| periodic_optimum | CERTIFIED | exact confirmation of the Velleman–Wagon period-≤12 search (747 primitive words) |
| **openloop_optimum** | **CERTIFIED** | **the open-loop optimality theorem and its corollary** |
| region_volume | CERTIFIED | Table 2 (paradox-region volumes V_M) |
| region_volume_any_gamma | CERTIFIED | box brackets, including V_3^∃ |
| no_paradox_cases | NEGATIVE | M = 2 random mixtures; AB never wins; rarity; M = 2 periodic counterexample |
| monte_carlo | MEASURED | 9 exact drifts fall inside pre-specified 99.9% confidence intervals |

## Monte Carlo sanity check

The simulation protocol (`research/certs/prereg.json`: seed, 10^4 players × 4000 games, and the tests) was written before the simulation was run. It was first committed together with the results, however, so nobody can independently confirm that it came first. We therefore call it *pre-specified*, not pre-registered. It adds no information beyond the exact results and is kept only as an end-to-end sanity check.
