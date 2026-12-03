# Erdős #719 (Erdős–Sauer), r = 3: certified small cases and a counterexample search

**Problem.** ex_r(n; K_{r+1}^r) is the Turán number. Is every r-graph G on n vertices an edge-disjoint union of at most ex_r(n; K_{r+1}^r) single edges and copies of K_{r+1}^r?

r = 2 is the Erdős–Goodman–Pósa theorem. r ≥ 3 is open (STATUS_CHECK.md).

**Bottom line.** We found no counterexample, and the problem remains open. What we have:
1. **Self-contained, LRAT-certified proofs for r = 3 and n ≤ 8**, with all certificates checked by cake_lpr. They use neither Parker's theorem nor any Turán-number table, and as a by-product they re-derive ex₃(n;K₄³) = t(n) for n ≤ 8.
2. An **independent line-by-line check of Zeraoulia's analytic proofs** for n = 8 and n = 9. They are correct, given Parker's theorem and ex₃(9) = 54. So the frontier is n = 9, and our certificates confirm n ≤ 8 by an independent route.
3. **Reduction of n = 10 to two finite statements**, S(10,88,5) and S(10,91,6). Everything else at n = 10 follows from Parker's theorem plus an SQS(10) averaging argument, which we checked. The CEGAR/SAT runs on these two statements did not finish (§5).
4. **Heuristic search**: simulated annealing with exact verification found nothing for n = 10 and 11. The n = 12–14 runs were stopped to free threads (§6).

## 1. Reformulation
A decomposition that uses p edge-disjoint tetrahedra has m − 4p + p = m − 3p parts. So the optimum is

  f(G) := m(G) − 3ν(G),

where ν is the maximum number of edge-disjoint K₄³ in G. The r = 3 conjecture is f(G) ≤ ex₃(n;K₄³) for all G on n vertices.

Write t(n) for Turán's construction value: 3, 7, 14, 23, 36, 54, 75, 102, 136, 174, 220 for n = 4..14. Then t(n) ≤ ex(n), and Turán's construction G_T has f(G_T) = t(n). Hence

  **max_G f(G) = t(n) ⟺ (Erdős–Sauer at n and ex₃(n;K₄³) = t(n)).**

Our certificates prove the left-hand side.

Threshold form. Let k*(m) = ⌈(m − t)/3⌉. Then f(G) ≤ t ⟺ ν(G) ≥ k*(m(G)). Deleting edges cannot increase ν, so it suffices to prove, for every k ≥ 1,

  S(n, m_k, k): every G on n vertices with m_k := t + 3(k−1) + 1 edges has ν(G) ≥ k.

## 2. Literature reductions
Let H_G be the 4-uniform hypergraph of the tetrahedra of G, and τ the minimum number of triples meeting every tetrahedron. Deleting a minimum cover leaves a K₄³-free graph, so m − τ ≤ ex. Hence **τ(H_G) ≤ 3ν(H_G) for all G implies r = 3 Erdős–Sauer.** This is the k = 4 case of the Aharoni–Zerbib generalised Tuza conjecture, where the bound is ⌈(k+1)/2⌉ = 3.

In general, AZ for uniformity r+1 gives the bound ⌈(r+2)/2⌉ ≤ r, so AZ implies Erdős–Sauer for every r.

Parker (arXiv 2406.06501, Thms 1.1 and 1.2, valid for all uniformities k ≥ 3) together with Aharoni–Zerbib (ν = 1) proves AZ when ν ≤ 3. Consequences:
- Erdős–Sauer holds for every G with ν ≤ 3.
- It also holds for every G with m ≤ ex + 4r. If ν ≥ 4 this is immediate: m − rν ≤ m − 4r.
- So a counterexample would need ν ≥ 4 and m ≥ ex + 13 (for r = 3), and it would also be a counterexample to Aharoni–Zerbib at k = 4.

This observation is **not new**: Zeraoulia's Zenodo paper uses it as "Corollary 3.3 (near-Turán window)". OMA's reduction R1.H2.R1 is the same peeling idea with a weaker window.

The fractional results (Basit et al. 2110.10095: τ ≤ 3ν* for (r,m) = (4,3); 2609.35836) give only the weaker inequality m − 3ν* ≤ ex.

## 3. Check of Zeraoulia's n = 8 and n = 9 proofs (Zenodo 22568303)
- **n = 8.** If m ≤ 48 = 36 + 12, apply §2. Otherwise SQS(8) (14 blocks) loses at most 56 − m blocks, so ν ≥ m − 42 and f ≤ 126 − 2m ≤ 28. **Correct.**
- **n = 9.** If m ≤ 66, apply §2. Otherwise let t' = 84 − m ≤ 17 be the number of missing triples.
  - Take SQS(10) minus a point: 18 blocks covering 72 triples. Relabel it at random.
  - The number of spoiled blocks satisfies Z ≤ I − C/2. This uses 1_{k>0} ≤ k − C(k,2)/2 for k ≤ 4; checked.
  - E I = 6t'/7. E C = P(F)/7, since a pair of missing triples spans a 4-set, which is a block with probability 18/126.
  - P(F) ≥ 3t' − 36.
  - We re-did the arithmetic: E Z < 9 + ⌊t'/3⌋ for all t' ≤ 17. **Correct.**

So n ≤ 9 is proved, conditional on Parker's theorem and ex(9) = 54.

## 4. Our certified results (n ≤ 8, literature-free)
**Encoding A: max f via CEGAR** (`src/cegar.cpp` searches; `src/mkcert.py` writes the certificate CNF).
- Variables: x_e for triples; y_Q ↔ (all four triples of Q present).
- For every packing P of K_n³ in a cut list: Σ x_e ≥ t + 1 + 3·#{Q ∈ P : y_Q}. This is valid for any G with f(G) ≥ t+1, because P ∩ G is a packing of G.
- Lex-leader symmetry breaking x ≤_lex x∘(a b) for all transpositions.
- The cut lists are in `results/cuts_n{5..8}.txt`. mkcert.py checks that every line is a packing.
- **UNSAT for n = 5, 6, 7, 8 with T = t(n), and every LRAT proof was VERIFIED by cake_lpr** (cert/CERTLOG.txt). The n = 8 proof is 118 MB; CaDiCaL takes 13 s and cake_lpr 5 s.
- Controls: with T = t(n) − 1 all four CNFs are SAT, as they must be (the Turán construction).
- A first version of mkcert.py had an off-by-one in the totalizer that made the control UNSAT. The control caught it, it was fixed, and all certificates were regenerated afterwards.

**Encoding B: threshold statements** (`src/cegar2.cpp` searches; `src/mkcert2.py` writes the certificate).
- Σ x = m exactly. This is WLOG because ν is monotone.
- For every packing P in the cut list: at most k−1 blocks of P lie in G. This is a single clause when |P| = k.
- Lex-leader symmetry breaking.
- For n = 8, S(8, 3k+34, k) for k = 1..7 are all UNSAT and certified twice:
  - by cake_lpr, on the first CNF version (≥ m edges);
  - by streamed lrat-check, on the current version (= m edges, via `src/certify.sh`).
  
  Proofs are 13 KB–94 MB uncompressed. Proofs are now streamed through a FIFO, so none is stored. cert/CERTLOG.txt records the CNF and proof sha256 and the timings. The older gzipped proofs kept in cert/ are all under 30 MB.
- Controls with genuine witnesses: cegar2 finds actual graphs with ν < k for S(8,36,1) (the Turán graph) and S(8,40,3), with and without the k4 cap. So the encoding does not over-constrain.

The two encodings were written independently: C++ search with sequential counters, and Python certificate generation with totalizers. The only shared trust is in the cut lists, which are checked data.

## 5. n = 10: reduction to two statements, and status
Here t(10) = 75 and C(10,3) = 120.
- **m ≤ ex + 12**: by §2 (Parker).
- **m ≥ 93**, with t' = 120 − m ≤ 27 missing triples: use SQS(10), whose 30 blocks partition all 120 triples, with a random relabelling.
  - I = t' exactly, Z ≤ t' − C/2, E C = P(F)/7 and P(F) ≥ 3t' − 45, so E Z ≤ t' − (3t' − 45)/14.
  - We need some σ with Z ≤ 30 − k*(m). We checked every t' ≤ 27 by hand (t' ≤ 22 is trivial since Z ≤ t').
  - At t' = 27 (m = 93, k* = 6): E Z ≤ 24.43 < 25. **OK.** The argument fails from t' = 28 onwards.
- **Remaining window m ∈ [88, 92].** By monotonicity this is exactly two statements:
  - **S(10,88,5)**: every 88-edge 3-graph on 10 vertices has 5 edge-disjoint K₄³ (this covers m = 88, 89, 90);
  - **S(10,91,6)**: the same with 91 edges and 6 tetrahedra (covers m = 91, 92).

  If both hold, Erdős–Sauer holds at n = 10, conditional on Parker. Note that m ≥ ex+13 ≥ 88 uses only ex ≥ t, so the exact value of ex(10) is not needed.
- **Averaging lemma.** Let D be a packing of K_n³ and suppose k4(G) > (k−1)·C(n,4)/|D|. Then ν(G) ≥ k, because the expected number of blocks of a random relabelling of D lying in G is |D|·k4/C(n,4). With SQS(10) this gives:
  - S(10,88,5) holds whenever k4(G) ≥ 29;
  - S(10,91,6) holds whenever k4(G) ≥ 36.
- **Local search for min k4** (`src/mink4.py`; logs/mk88.out and logs/mk91.out) found 3-graphs with m = 88 and k4 = 28, so averaging alone cannot close m = 88. The best found at m = 91 was k4 = 40, a margin of 4.
- The CEGAR runs, with the k4 caps of 28 and 35 and maximal-packing cardinality cuts, did not finish. Details and run status are in STATUS.md. A variant adds the deletion constraints deg(v) ≥ 22 and e_{u,v} ≥ 40, which follow from Erdős–Sauer at n = 9 and 8.
- The first master SAT call is the bottleneck. In effect it is a supersaturation statement (min #K₄³ at 88 edges on 10 vertices) mixed with packing cuts. Our earlier free-m encoding at n = 9 was even worse, because it has to re-prove Turán's number. **So n = 10 is not certified.**

## 6. Counterexample search
`src/anneal.cpp` runs simulated annealing on G, maximising m − 3ν̂.
- ν̂ is a randomised-greedy lower bound for ν, so the estimate is an upper bound for f.
- Whenever the estimate reaches t(n), ν is computed exactly by SAT, so any reported counterexample is exact.
- Positive controls with T = t(n) − 1 found f = t(n) from random starts for n = 8, 9, 10, i.e. it rediscovered the extremal K₄³-free graphs.

| n | T = t(n) | time | iterations | exact ν calls | best f |
|---|---|---|---|---|---|
| 10 | 75 | 600 s | 1.15·10⁹ | 384,078 | 75 = t (no counterexample) |
| 11 | 102 | 600 s | 1.07·10⁹ | 349,898 | 102 = t (no counterexample) |

n = 12–14 runs were stopped to free threads for the n = 10 SAT work.

This is evidence only. The landscape is dominated by K₄³-free graphs with ν = 0.

## 7. Files
- `src/cegar.cpp`, `src/mkcert.py`: encoding A.
- `src/cegar2.cpp`, `src/mkcert2.py`, `src/certify.sh`, `src/run_thr.sh`: encoding B.
- `src/anneal.cpp`, `src/run_anneal.sh`: annealing.
- `src/supersat.py`: recursive supersaturation bounds. They were too weak to be useful: s₁₀(91) ≥ 26 only.
- `src/randcuts.py`: random packings.
- `results/cuts_n*.txt`, `results/thr/*.txt`: cut lists (certificate data). `results/thr/summary.txt`, `results/anneal.log`.
- `cert/*.cnf`, `cert/*.lrat.gz`, `cert/CERTLOG.txt`.

Reproduce a threshold certificate with `src/certify.sh 8 43 3`; the proof is streamed and not stored. For encoding A, run `python3 src/mkcert.py 8 36 results/cuts_n8.txt x.cnf`, then `cadical --lrat=true --binary=false x.cnf x.lrat`, then `cake_lpr x.cnf x.lrat`.

**Trust base for the n ≤ 8 certificates:**
- mkcert.py / mkcert2.py (about 150 lines each);
- the lex-leader soundness argument (standard; we use only transpositions, so x ≤_lex σx is unambiguous);
- CaDiCaL is not trusted, since its proofs are checked;
- cake_lpr, which is formally verified.
