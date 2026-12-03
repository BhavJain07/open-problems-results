# Results: parrondo-atlas

All numbers are re-checked by `cd research && uv run python -m parrondo.verify` (11/11 PASS, ~40 s, single thread). Round 3: revised after the adversarial audit (`audit/AUDIT.md`, with the response at the end). The paper is `paper/main.pdf`.

## Baseline vs literature (M = 3)
| quantity | ours | published | source |
|---|---|---|---|
| B drift, ε = 0.005 | −73443/8446300 = −0.0086953 | loses | Harmer & Abbott 1999 |
| B time on multiples of 3, ε = 0.005 | 32401/84463 = 0.38361 | 38.36% | lab/fottengill-process |
| 50/50 mix drift, ε = 0.005 | 223/14200 = +0.0157042 | wins | Harmer & Abbott 1999 |
| ABB / AABB drift, ε = 0.005 | +0.057431 / +0.014651 | win | Harmer & Abbott 1999 |
| ε = 0: π₀(B), π₀(mix), P(win mix) | 5/13, 245/709, 727/1418 | same | Harmer & Abbott 1999 |
| History game B′ / 50/50 mix, ε = 0.003 | −2/301 / +4/693 | lose / win | Parrondo, Harmer & Abbott 2000 |
| Best periodic word, period ≤ 12, ε = 0.005 | ABABB, 0.0652471 | ABABB, 6.52¢ | Velleman & Wagon 2000/01; Dinis 2008 (ε = 0) |

## Claims
| id | status | result |
|---|---|---|
| baseline_harmer_abbott | PROVED | exact fractions above (reproduction) |
| ring_current_region | PROVED | classical (HAT 2000; Pyke 2003): drift = M(∏w − ∏l)/Z, telescoping proof for all M, symbolic M = 2..10 ⇒ region = 3 polynomial inequalities |
| eps_thresholds | PROVED | mix 50/50 wins iff ε < 0.0131093 (cubic implicit in Pyke 2003); AAB 0.0092925; AABB 0.0124076; ABB 0.0326764; ABABB 0.0363944; AB never; best mix ε < √((37√185 − 503)/1352) = 0.0137176 (γ ≈ 0.3967). Drift identities checked at degree-bound + 2 points |
| optimal_gamma | PROVED | corollary of Ethier–Lee 2009: ε = 0: γ* = 1 − √(11638 − 286√1609)/22 = 0.4145883 (D odd in γ−1), max drift 0.026201 vs 0.025388 at ½; ε = 0.005: γ* = 0.4081615 |
| fair_plus_fair_wins | PROVED | Pyke 2003 Thm 4.1 (known, more general); our artanh-subadditivity alternative proof; SMT verifications M = 3..8 (two encodings) |
| periodic_optimum | CERTIFIED | exact confirmation of the Velleman–Wagon search: ABABB best of 747 primitive words of length ≤ 12; 707/747 win at ε = 0.005 |
| **openloop_optimum** | **CERTIFIED** | **first rigorous proof of Dinis's (2008) numerical finding: ABABB is optimal over all open-loop strategies for ε ∈ [0, 0.0936067181] (incl. V–W's ε = 0.005); ABABABB for ε ∈ [0.0936067182, 1/10]; ABABB wins only for ε < 0.0363944 and is the least-losing open-loop strategy on (0.0363944, 0.0936067181]; it ceases to be optimal beyond ε× = 0.09360671814 (degree-24 polynomial, Sturm-checked unique root), a crossover between two losing strategies. ε = amount subtracted from every coin's win probability. ε = 1/200 formalised in Lean 4 (decide +kernel). Corollary: no open-loop strategy wins for ε > 0.0363944. 72 parametric Bellman certificates + 1e-6 bound on the 1e-10 gap** |
| region_volume | CERTIFIED | Arb ball quadrature, radius < 1e-18: V₃ = 3.06155139901436e-4, V₄ = 3.18507014898210e-4, V₅ = 2.55515995326782e-4, V₆ = 1.97579432269411e-4, V₇ = 1.53889995404158e-4, V₈ = 1.21957744698349e-4, V₉ = 9.8466163744683e-5, V₁₀ = 8.0891600553105e-5; V₂ = 0 ⇒ peak at M = 4 |
| region_volume_any_gamma | CERTIFIED | exact box brackets (contain the Arb values); any-γ V₃ ∈ [5.584, 8.456]e-4 (loose) |
| no_paradox_cases | NEGATIVE | M = 2 random mixtures never (periodic play can: a = 0.49, p₁ = 0.05, p₂ = 0.9, AB from even capital +0.39); AB never on the classic family; 0.122462% of losing triples (M = 3, 50/50) |
| monte_carlo | MEASURED | pre-specified (plan committed together with results): 9/9 exact drifts inside 99.9% CIs |

## Monte Carlo (10,000 players × 4,000 games, seed 20261128)
| strategy | mean | 99.9% CI | exact |
|---|---|---|---|
| A | −0.00991 | [−0.01044, −0.00939] | −0.01000 |
| B | −0.00878 | [−0.00913, −0.00843] | −0.00870 |
| mix ½ | +0.01569 | [+0.01520, +0.01617] | +0.01570 |
| mix γ* | +0.01679 | [+0.01631, +0.01726] | +0.01664 |
| ABB | +0.05744 | [+0.05693, +0.05796] | +0.05743 |
| AABB | +0.01466 | [+0.01418, +0.01515] | +0.01465 |
| ABABB | +0.06520 | [+0.06467, +0.06573] | +0.06525 |
| history B′ | −0.00655 | [−0.00711, −0.00599] | −0.00664 |
| history mix ½ | +0.00583 | [+0.00532, +0.00634] | +0.00577 |

## Caveats and negatives
- The open-loop theorem covers the classic family, M = 3, outcome-independent play; a 1e-10 window around ε× has only the bound g ≤ g_ABABB + 1e-6. Uniqueness of the optimal pattern is not proved. Capital-feedback play does much better (0.3145 at ε = 0.005).
- Volumes are certified for γ = ½ and M ≤ 10; the any-γ bracket is loose (×1.5).
- The 5-D history-game volume was attempted and dropped (bracket [2.6, 9.3]e-4 at depth 7).
- The Monte Carlo is pre-specified, not verifiably pre-registered.

## References
Harmer & Abbott, Nature 402:864 (1999); Stat. Sci. 14:206 (1999). Parrondo, Harmer & Abbott, PRL 85:5226 (2000). Costa, Fackrell & Taylor, Advances in Dynamic Games (2005). Ethier & Lee, EJP 14 (2009). Dinis, PRE 77:021124 (2008). Harmer, Abbott & Taylor, Proc. R. Soc. A 456:247 (2000). Pyke, IMS Lecture Notes 42 (2003), arXiv:math/0206150. Velleman & Wagon, Mathematica in Education and Research 9 (2000/01).
