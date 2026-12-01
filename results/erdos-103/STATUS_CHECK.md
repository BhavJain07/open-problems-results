# Status check: Erdős #103 and #99 (2026-11-29)

## Sources consulted
- erdosproblems.com/99 and /103, and both forum threads, fetched with curl on 2026-11-29 (copies in `dl/`).
  - #99: OPEN. $100 for a counterexample, $50 for a proof. 0 comments, 0 proof claims; comments suspended. Reactions: "currently working on: watt_witness"; "open to collaboration: JineonBaek, bulvp". The page itself notes the statement fails at n=4 (square).
  - #103: OPEN. 2 comments, both only clarifying the definition of h(n) (marinov and Adenwalla, 27 Sep 2026). No proof claims.
- formal-conjectures `ErdosProblems/99.lean` and `103.lean`. Both are `research open`. 103 has the variant `∀ᶠ n, 2 ≤ h n`. h is valued in ℕ∞, and `h n = ⊤` is allowed (infinitely many classes).
- E. Friedman, "Minimizing the Ratio of Maximum to Minimum Distance" (erich-friedman.github.io/packing/maxmin/, fetched 2026-11-29). This is the standard catalogue of best-known values for n = 2..50, and it is actively updated: entries from Sep–Nov 2026 by R. Chi & d/dx, G. Costantino, Y. Gomes, M. Van Horn, J. Yang. It also has entries from Cantrell (2009), Rechenberg (2006), Audet et al. (2010) and Berthold et al. (2026).
- X. Ji, T. Xu, W. Yu, "Optimal configurations for Mordell's problem", arXiv:2611.03088 (Nov 2026), Section 6. It restates the known exact values and, in Prop. 6.1, observes in passing that for n=8 the centre of the unit heptagon can be moved by 1/10 and the set stays optimal.
- T. Berthold et al., "Global optimization for combinatorial geometry problems revisited in the era of LLMs", arXiv:2601.05943. Global NLP solver (FICO Xpress). Improved best-known values for some n ≤ 30. No optimality proofs for n ≥ 9.
- Audet, Fournier, Hansen, Messine, "A note on diameters of point sets", Optim. Lett. (2010). Best-known values up to 30 points. Upper bounds only.
- Bateman–Erdős, Amer. Math. Monthly 58 (1951), 306–314: exact values for n ≤ 7. Bezdek–Fodor, JCTA 85 (1999) 105–111: n = 8.
- Unrelated hits: grandchallenge/MATHSOLVE issue #859 is an "adversarial recon" task on #99 with no result. A snippet saying "resolved by GPT 5.6 and Korsky" refers to #119, not #99.

## What is proved
| n | D(n) (min diameter, min dist 1) | optimal set | source |
|---|---|---|---|
| 2,3 | 1 | segment, unit triangle | trivial |
| 4 | √2 | square | Bateman–Erdős 1951 |
| 5 | (1+√5)/2 | regular pentagon | B–E 1951 |
| 6 | √((5+√5)/2) = 2 sin 72° ≈ 1.902 | regular pentagon (circumradius 1) + centre | B–E 1951 |
| 7 | 2 | regular hexagon + centre | B–E 1951 (Thm 3) |
| 8 | 1/(2 sin(π/14)) ≈ 2.24698 | unit regular heptagon + one interior point (not rigid) | Bezdek–Fodor 1999 |

Nothing is proved for n ≥ 9. Asymptotically, Thue / Bateman–Erdős give D(n) ~ (2√3/π)^{1/2} √n (triangular-lattice disc).

## What is numerical (best known, Friedman table, D² = r²)
n=9: 6.600, 10: 7.713, 11: 8.222, 12: 5+2√3, 13: 9.930, 14: 10.994, 15: 12.038, 16: 12.889 (2026), 17: 14.090, 18: 14.725, 19: 8+4√3, 20: 16.734, 21: 17.774, 22: 19.053, 23: 20.039, 24: 14+4√3, 25: 22.121, 26: 22.810, 27: 23.083, 28: 24.981, 29: 25.924, 30: 26.879, 31: 28, 32: 29.22375, 33: 29.80601, 34: 30.90470, 35: 32.07769, 36: 32.83385, 37: csc²(π/18), 38: 35.26616, 39: 36.28378, 40: 37.08127, 41: 38.70712, 42: 39, 43: 40.63406, 44: 41.63370, 45: 42.36644, 46: 43.71614, 47: 44.59452, 48: 44.98168, 49: 46.94482, 50: 47.93329.

## Relevance to the two problems
- #99: the known optima at n = 4, 5, 6, 8 have no unit equilateral triangle. Small n say nothing about "sufficiently large n". No one has published a large-n analysis of which best-known configurations contain unit triangles. Friedman gives pictures only (GIFs), no coordinates.
- #103: for n = 8 the Bezdek–Fodor optimum has a free interior point. Together with the invariance of the sum of squared distances under congruence, this already gives h(8) = ⊤ (uncountably many incongruent minimisers). Ji–Xu–Yu note the freedom but do not connect it to #103. Nothing is known for large n.

## Conclusion
Both problems are open and unsettled. Exact optima are known only for n ≤ 8. Proceed with the attack, noting that "best found" values are not proofs.
