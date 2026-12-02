# STATUS: NO PROGRESS on the open question (with partial infrastructure)

**Problem:** 5R3E, Question 12 of arXiv 2610.33032. Is there a protocol with 3 symbols for 5 sages in a row with no seat labels?

**Date:** 2026-11-30 to 2026-12-01.

- **Novelty.** Still open everywhere checked: AFTD OP-582 is only `formalized`, and lefttosolve2 omits 5R3E. See STATUS_CHECK.md.
- **Answer.** Not determined.
  - Within the 6 h, 3-thread budget, no SAT solver run on the validated encoding finished:
    - triage kissat, 1 h;
    - kissat on the auxiliary-variable encoding with full lex-leader breaking (S5×Z2×S3, order 1440), 47 min;
    - kissat on the direct encoding with the same breaking, 43 min + 3 h;
    - cadical on the same, 2.5 h.
  - Hard sub-instances (interior views only; 3 sages decoding; 51 of the 100 groups) also time out.
- **Evidence for NO (heuristic, not a proof).**
  - Local search never gets below 21 violated pairs out of 1260.
  - The first-moment estimate is about e^−27 solutions.
  - 37 of the 41 cyclic symmetry classes of protocols are UNSAT; kissat said so, but no certificates were kept. The 4 classes still open are (12)(34) with symbol action id or (ab), and pure reversal with symbol action id or (ab).
- **Lean** (`formal/Formal/FiveSages/`; standard axioms only, no sorry or native_decide):
  - a faithful statement (`Defs.lean`: `Succeeds`, `Solvable`, `Question12 := Solvable 3`);
  - a verified kernel-checkable criterion `succeeds_of_check` (`Check.lean`);
  - a positive control `solvable_four : Solvable 4` from the paper's table (`Control4.lean`).

  Any 3-symbol table found later becomes a Lean proof of `Question12` immediately.
- **Round 2 (2026-12-01/02), about 10 h on 6 threads:** still undetermined.
  - **Cube-and-conquer is infeasible.** My own lookahead cuber (`scripts/cuber.c`) estimates about 10^12 cubes at 30 fixed views. Each of those takes 50–130 s with kissat, so the total is about 10^13–10^14 CPU-seconds.
  - **No cubes were solved.** The coordinator mentioned solved-cube logs, but there are none: because of the estimate above I never ran cube-and-conquer and ran a portfolio instead.
  - **Portfolio timed out.** Full symmetry-broken instance: cadical ×3 with streamed LRAT checked by cake_lpr, kissat ×2, for 7.5–8 h each. Reversal-invariant subclass: kissat, 7.5 h. Every run timed out.
- **Next step if resumed:** cube-and-conquer with a lookahead cuber on `dlex53.cnf` on many cores. Then LRAT and cake_lpr for NO. A Lean-native NO looks infeasible: plain case splitting needs about 7·10^20 nodes.
