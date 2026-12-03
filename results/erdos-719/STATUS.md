PARTIAL (no counterexample; finite verification only; not solved)

Erdős #719 (Erdős–Sauer) is still open as of 2026-12-03. Nobody has solved it or claimed a solution (STATUS_CHECK.md).

**Previously known for r = 3.**
- n ≤ 9, by an analytic proof (Zeraoulia, Zenodo 22568303, Sep 2026, AI-assisted). We re-checked its n = 8 and n = 9 arguments, and they are correct. They rely on Parker's theorem (arXiv 2406.06501) and on ex₃(9) = 54.

**New here (rigorous, machine-checked).**
- r = 3, n ≤ 8: max_G (m − 3ν) = t(n). This proves Erdős–Sauer *and* ex₃(n;K₄³) = t(n) at the same time, without using any literature. We have:
  - CEGAR cut lists → CNF from an independent Python generator → CaDiCaL LRAT → **cake_lpr VERIFIED** for n = 5, 6, 7, 8;
  - for n = 8, also all seven threshold statements S(8, 3k+34, k), each separately VERIFIED.
- This independently confirms the known range up to n = 8. It does **not** extend the frontier (n = 9).

**New here (reduction, not finished).**
- With Parker's theorem and an SQS(10) averaging argument we checked by hand, n = 10 reduces to two finite statements:
  - S(10,88,5): every 3-graph on 10 vertices with 88 edges has 5 edge-disjoint K₄³;
  - S(10,91,6): the same with 91 edges and 6.
- By the averaging lemma, only graphs with at most 28 (resp. 35) tetrahedra matter. Local search finds 88-edge graphs with exactly 28 tetrahedra, so the averaging lemma alone cannot settle S(10,88,5).
- The CEGAR/SAT runs on both statements had **not finished** at the time of reporting. See "Runs" below.

**Counterexample search.**
- Simulated annealing with exact SAT verification: nothing found at n = 10 (1.15·10⁹ moves, 3.8·10⁵ exact checks) or n = 11 (600 s).
- Any counterexample must have ν ≥ 4 and m ≥ ex + 13, and it would also refute the Aharoni–Zerbib conjecture for 4-uniform hypergraphs. That makes a small counterexample unlikely.

**No paper**: not a full solution and not a counterexample.

## Runs (nohup; cut files are checkpoints, and cegar2 reloads them on restart)
- `src/cegar2 10 88 5 results/thr/n10_m88_k5.txt 40 1 28`: k4 cap 28. Log: logs/thr_n10_k5cap.log.
- `src/cegar2 10 91 6 results/thr/n10_m91_k6.txt 40 1 35`: k4 cap 35. Log: logs/thr_n10_k6cap.log.
- `src/cegar2b 10 88 5 results/thr/n10_m88_k5_del.txt 40 1 28 75 54 36`: adds deg(v) ≥ 22 and pair-degree ≥ 40, valid given Erdős–Sauer at n = 9 and 8. Log: logs/thr_n10_k5del.log.
- When a run ends, "UNSAT n=10 …" is appended to results/thr/summary*.txt. Then certify with `src/certify.sh`. The k4max and deletion options must be passed through to mkcert2.py; the deletion option is not yet supported there.
