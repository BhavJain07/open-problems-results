# Does a PC cycle factor in an edge-coloured K_{n,n} force a PC Hamiltonian path? (arXiv 2611.38955)

## Question

Büyükçolak–Yetgin (arXiv 2611.38955, 1 Dec 2026) disprove the bipartite analogue of the Bang-Jensen–Gutin theorem: a PC 1-path-cycle factor does not force a PCHP in K_{n,n}. Their counterexamples are for n ≥ 7, plus K_{5,5} examples without minimum colour-degree 2.

They then ask (`ques:cycle-factor`): **does every edge-coloured K_{n,n} with a properly coloured cycle factor contain a PCHP?**

- For K_n the answer is YES (Bang-Jensen–Gutin–Yeo).
- For 2 colours it is YES (the paper's citation BYTwo).
- Their counterexamples have no PC cycle factor.

## Formalisation (Lean, `formal/Formal/Fresh72h/PCHP.lean`, compiles, no `sorry`, no `native_decide`)

- **Cycle factor.** Every spanning 2-regular subgraph of K_{n,n} is the union of two perfect matchings σ, τ : A ≃ B with σ a ≠ τ a for all a. It is PC iff `c a (σ a) ≠ c a (τ a)` for all a ∈ A and `c (σ⁻¹ b) b ≠ c (τ⁻¹ b) b` for all b ∈ B.
- **PCHP.** After reversal, every Hamiltonian path reads a_{p0} b_{q0} a_{p1} … b_{q(n−1)} for bijections p, q. It is PC iff consecutive edges have different colours.
- **`Question`** states the paper's question with colours in ℕ, which loses no generality.
- **Sanity theorem.** `question_three` proves the n = 3 case, where every cycle factor is a Hamiltonian cycle, through a colour-free kernel `decide`.

## Computation (`code/`)

`cegar.py` fixes the shape of the cycle factor (its cycle lengths) and searches for a k-colouring by counterexample-guided SAT (CaDiCaL via pysat):

1. Find a colouring in which the factor is PC.
2. Search for a PCHP: C DFS (`fastpath.c`), falling back to a SAT decision (`satpath.py`), with every path validated.
3. Block the path's colour pattern: at least one consecutive pair of its edges must be equal.
4. Repeat until UNSAT.

Validation of the search:

- On the paper's 1-path-cycle variant it immediately finds counterexamples: K_{5,5} (path on 6 vertices + C4) and K_{7,7}.
- The DFS was cross-checked against the SAT decider and the Python DFS on random colourings.

Results. "none" means that no colouring with the given number of colours, containing a PC factor of the given shape, lacks a PCHP. Any number of colours ≤ k is covered.

| n | factor shapes (cycle half-lengths) | colours k |
|---|---|---|
| 4 | all ({2,2}) | ≤ 4 |
| 5 | all ({2,3}) | ≤ 6 |
| 6 | all ({2,2,2}, {2,4}, {3,3}) | ≤ 5 |
| 7 | all ({2,2,3}, {2,5}, {3,4}) | ≤ 5 |
| 8 | all ({2,2,2,2}, {2,2,4}, {2,3,3}, {2,6}, {3,5}, {4,4}) | ≤ 4 |
| 9 | all 7 shapes ({2,2,2,3}, {2,2,5}, {2,3,4}, {2,7}, {3,6}, {4,5}, {3,3,3}) | ≤ 3 (and ≤ 4 for {3,3,3}) |
| 10 | {2,2,2,2,2} | ≤ 3: inconclusive. Stopped after 780k CEGAR iterations / 12 h with no counterexample. |

Restricted families reaching larger n:

- Cyclically symmetric colourings (`symm.py`, invariant under rotating the cycles): r × C_{2p} for p = 2, r = 3..12 (n ≤ 24) with 3 colours, r ≤ 10 with 4 colours and r ∈ {6, 8} with 5 colours; also (r,p) = (3,3), (4,3), (3,4) with 3 colours. The (5,3) run was stopped.
- Colourings whose blocks between cycles are monochromatic (`blocks.py`): up to 4–5 cycles.
- "Two-colour palette" colourings (`typed.py`).

**No counterexample was found.**

## Structural observation (new)

Chaining whole factor cycles (traverse C_{i1}, then C_{i2}, …, each opened at one edge) does not always suffice.

- `chain.py` finds a 3-coloured K_{6,6} with three PC 4-cycles, coloured 0/1, 1/2 and 2/0. Every edge between two cycles has the colour the two cycles share.
- This colouring has no chained PCHP, but it does have a PCHP that splits a cycle.
- So any proof of YES must re-route cycles. This is the cycle-factor analogue of the authors' Example `ex:cycle-first`.

What is easy:

- With r = 2 cycles, a chained PCHP always exists. Take any cross edge ab with a ∈ C∩A and b ∈ D∩B, and open C at a and D at b, deleting the factor edge whose colour equals c(ab), if any.
- Hence the answer is YES whenever the factor has ≤ 2 cycles; in particular YES for all n ≤ 5.
- This is not yet in Lean.

## Assessment

- The evidence points to YES.
- A proof must at least contain the 2-colour case, which is a published nontrivial theorem.
- No full answer.
