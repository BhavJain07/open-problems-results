# Status: PARTIAL (bounded verification; no solution found)

- #366, #366.weaker, #364 and #137 are all still OPEN (see `STATUS_CHECK.md`).
- **Verified:** no 3-full m ≤ 10^31 has a powerful neighbour other than m = 8 (8, 9) and m = 12167 (12167, 12168). Therefore:
  - #366 (2-full n, 3-full n+1) has no solution with n+1 ≤ 10^31;
  - the reverse orientation has exactly the two known pairs up to 10^31;
  - there are no consecutive 3-full numbers ≤ 10^31;
  - there is no powerful triple, and no powerful k = 3 product block, inside 10^31 that contains a 3-full number.
- The previous exhaustive frontier was 10^22 (A060355). The most recent direct #366 search reached 10^18.
- **Certificate:**
  - code: `src/`;
  - logs: `results/main/progress.log`, with per-range counts; the 3-full counts match OEIS A362973 at all 32 powers of ten;
  - cross-checks: `results/td22`, `results/crosscheck`, `results/indep_check_1e14.txt`.
- **Lean:** `formal/Formal/Erdos/E366.lean` proves the cofactor criterion and the coprime split (standard axioms only), plus the known pairs. The open formal statements remain unproved.
- The search is not kernel-checked, and it has not yet been audited.
