# Status: additive-triple endpoint problem (arXiv 2611.37848, Problem `prob:endpoints`)

**Status:** NO PROGRESS. A side check only; it was not in the top 5.

## Question

For 4 ≤ s < N/3 = 3^{n-1} with h_s ∤ t, is

    g_n(s,t) = s(t−r) + r² − (h_s − s)·c_k(r)?

This is the paper's lower bound (Thm `thm:remaining-endpoint-bounds`). A larger value would be an explicit (A,B) and would be checkable in Lean.

## Checks

| n | Method | Range | Result |
|---|---|---|---|
| 3 | Exhaustive over all B ∋ 0 in F_3^3 (2^26 sets, `code/g3.c`, 7 s) | every s, t | g_3 equals the formula in every case with 4 ≤ s < 9, 9 ∤ t |
| 4 | Simulated annealing (`code/g4ls.c`, `drive.py`; 40k iterations × 4 restarts) | every (s,t) where the formula is below the paper's upper bound | Never beat the formula |

## Conclusion

The conjecture is supported. No counterexample was found.
