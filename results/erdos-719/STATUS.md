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

## Runs still going at report time (nohup; `src/deadline.sh` stops them at 16:00 on 2026-12-03)
None of them had finished the first master SAT call after 65–80 CPU-minutes.
- `src/cegar2 10 88 5 results/thr/n10_m88_k5.txt 40 1 28`: S(10,88,5) with k4 cap 28. Log: logs/thr_n10_k5cap.log.
- `src/cegar2b 10 88 5 results/thr/n10_m88_k5_del.txt 40 1 28 75 54 36`: the same, plus deg(v) ≥ 22 and pair-degree ≥ 40. These are valid given Erdős–Sauer at n = 9 (Zeraoulia + Parker) and n = 8 (ours). Log: logs/thr_n10_k5del.log.
- `kissat cert/thr_n10_m91_k6_cap35.cnf` (no proof output): the static mkcert2 CNF for S(10,91,6) with cap 35 and 56 cuts. Log: logs/kissat_n10_m91_k6.out.
- The CEGAR runs append "UNSAT n=10 …" to results/thr/summary*.txt. A kissat UNSAT must then be re-proved with a streamed certificate: `src/certify.sh 10 91 6 35`, which runs CaDiCaL → FIFO → lrat-check and stores no proof.
- An earlier kissat run on this CNF wrote a DRAT proof that reached 1.2 GB in 10 min on a disk that is 98% full. We stopped it and deleted the proof.
- Proof storage policy: every proof in cert/ is under 30 MB gzipped. From now on proofs are streamed, and only their sha256 is kept (cert/CERTLOG.txt).
