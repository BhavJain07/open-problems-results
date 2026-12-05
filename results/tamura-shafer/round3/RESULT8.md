# Order 8, 3-nilpotent part: complete (5 Dec 2026)

Run: `run8/run_all8.sh` (02:06 to 08:11 EST, 5 Dec 2026). gen8 streams every split class into two independent
certifiers: `gen8/bin/lfc3_stream` (round-3 code) and `lfc_indep/bin/tscert` (independent rewrite).
Logs are in `run8/logs/`.

## Totals (split classes, up to isomorphism and anti-isomorphism)

| stratum (a,s) | classes | Criterion C | LFC | residual S |
|---|---|---|---|---|
| (5,3) parts 0–7 | 96,102,560 | | | 1 |
| (4,4) | 3,059,636 | 2,943,905 | 115,727 | 4 |
| small strata | 48,449 | | | 14 |
| **total** | **99,210,645** | **98,851,011** | **359,615** | **19** |

- 99,210,645 equals the split count from the exact formula.
- For every stratum and part, the two certifiers give identical totals, and identical CritC/LFC/RESIDUAL counts.
  (In the small-strata tscert logs, the extra "COUNT" lines are awk artefacts from the run before the stderr split.
  The categories themselves agree.)
- Non-split classes are covered at every order by Corollary 5 (support-twin theorem).

## Residuals: all 19 settled
- **18** are settled by the exact invariant Pinv at level 0 (`[SETTLED]`).
- **1** was reported `[OPEN]` by tscert: (4,4) stream record 27, gen8 code 767590464.
  - S has A={0,1,2,3}, z=4, and the products 0·3=3·0=5, 1·3=6, 3·1=7, 2·3=7, 3·2=6.
  - Its single residual candidate is the commutative "star" S_Σ (4·5=5·4, 4·6=6·4, 4·7=7·4 distinct, all else z).
  - **Settled:** S_Σ is commutative, so P(S_Σ) is commutative. S is not commutative ({1}{3}={6}≠{7}={3}{1}),
    so P(S) is not commutative. Hence P(S) ≇ P(S_Σ). (`open8/check_comm.c`)
  - Independently, nauty canonical forms of the 255-element Cayley tables (`tools/bin/ts_exact`, the order-7 exact
    decider) give P(S) ≇ P(S_Σ) and P(S_Σ) ≇ P(S^op). The only matches are P(S)≅P(S^op), because S is self-dual
    (anti-automorphism swapping 1↔2), and the trivial S_Σ ≅ S_Σ^op. Files: `open8/` (mk.c, tables.bin, coll.txt).
  - Lesson: Pinv (fibre profiles + colour refinement) does not see commutativity. Add a commutativity/opposite
    check to tscert's Pinv before reuse.

## Conclusion
Every split 3-nilpotent semigroup of order 8 is certified (Criterion C, LFC, or residual settled). With Corollary 5
for the non-split ones and round 2 for the non-3-nilpotent ones, **every semigroup of order ≤ 8 is determined by
its power semigroup** (subject to the v3 write-up and audit).
