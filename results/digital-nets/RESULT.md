# RESULT: two MinT cells closed for binary digital (t,m,s)-nets

**Theorem.**
1. There is no digital (3,8,11)-net over F2. Hence the maximum s for (t,m) = (3,8) is **10**; MinT lists 10–11.
2. There is no digital (3,9,10)-net over F2. Hence the maximum s for (t,m) = (3,9) is **9**; MinT lists 9–10.

**How each is certified:**
- **Level 0:** a short, complete classification of the first rows.
- **The rest:** a CNF whose unsatisfiability is certified by CaDiCaL 3.1.0 LRAT proofs, checked by the verified checker `cake_lpr`.
- **Independent cross-check:** a separate exhaustive search in C (`src/netsearch.c`) agrees.

The (3,8,10) and (3,9,9) nets already in MinT therefore become optimal digital nets.

## Setup

**Nets as chains of rows.**
- **Generator matrices:** a digital (t,m,s)-net over F2 is given by C_1..C_s ∈ F2^{m×m}.
- **Strength:** write k = m − t and let c_j^(i) be row i of C_j.
- **Net condition:** for every composition d_1+…+d_s = k, the rows {c_j^(i) : i < d_j} are linearly independent.
- **What matters:** only the first k rows of each matrix, and only the flags they span.

**Fact 1 (the last row is free).** The row c_j^(k−1) occurs only in the composition d = k·e_j.
- So it only has to lie outside the span of rows 0..k−2 of its own chain.
- This is why the search never assigns it.

**Fact 2 (level 0 is a linear code).** The first rows h_j = c_j^(0) form an m×s matrix H in which any k columns are independent.
- So K = ker H is a binary [s, s − rank H, ≥ k+1] code.
- Up to GL(m,2) acting on all rows of all C_j (which preserves the net property), H is determined by K.
- Up to permutation of the chains, K is determined up to permutation equivalence.

**The relaxation that does the work ("depth 2").** Keep only the compositions with all parts ≤ 2.
- These involve only the first two rows of each chain, so this is a necessary condition.
- With H fixed, write v_j = c_j^(1). The condition says: for every nonempty set J of chains with 2|J| ≤ k,
  Σ_{j∈J} v_j ∉ span{h_j : j∈J} + {sums of ≤ k − 2|J| of the h_i, i ∉ J}.
- `src/cnf_depth2.py` encodes this directly. The v_j are unrestricted bits; there is no gauge fixing and no symmetry breaking. XORs are encoded with Tseitin variables, and each excluded value u gives one clause.

## Proof of (1): no digital (3,8,11)-net

**Parameters:** k = 5 and m = 8.

**Level 0.** K has dimension ≥ 11 − 8 = 3 and minimum distance ≥ 6.
- Dimension 4 is impossible: the Griesmer bound needs 6+3+2+1 = 12 > 11.
- So K is an [11,3,≥6] code and rank H = 8.
- The enumeration covers every multiset of 11 columns from F2^3 (zero allowed) whose every nonzero functional has weight ≥ 6. Exactly 7 multisets qualify, and they form a single GL(3,2) class.
- All 7 were kept, so the argument does not depend on the GL deduplication.

**Level 1.** For each of the 7 first-row matrices, the depth-2 CNF is UNSAT.

| Certificate | Result |
|---|---|
| `sat/all_3_8_11_{0..6}.{cnf,lrat}` | all 7 `s VERIFIED UNSAT` by cake_lpr (`runs/lrat_all_3_8_11.log`) |
| `sat/d2_3_8_11_0.{cnf,lrat}` (deduplicated class representative) | `s VERIFIED UNSAT`, 175 kB proof |

**Independent confirmations:**
- **C search** (`netsearch`, forbidden-set method with forward checking): 9 nodes, no net.
- **Python** (`check/explore_3_8_11.py`, direct rank computations): each chain has exactly 8 admissible second rows modulo its first row. However, the three chains whose first rows are e1, e2, e3 already admit no compatible triple (512 cases).
- **Upshot:** the obstruction is tiny and could be checked by hand.

## Proof of (2): no digital (3,9,10)-net

**Parameters:** k = 6 and m = 9.

**Level 0.** K has dimension ≥ 1 and minimum distance ≥ 7.
- Dimension 2 is impossible (Griesmer: 7+4 = 11 > 10).
- So K = {0, x} with wt(x) ∈ {7,8,9,10}, rank H = 9, and there are exactly 4 configurations.

**Level 1.** The depth-2 CNF is UNSAT for all four.

| Certificate | Result |
|---|---|
| `sat/d2_3_9_10_{0..3}.{cnf,lrat}` | all `s VERIFIED UNSAT` by cake_lpr; proofs are 72 kB, 75 kB, 626 kB and 9.9 MB |

**Independent confirmation:** the full exhaustive C search (all levels) finds no net in 17,174 nodes.

## Validation on known cells

The same pipeline (`src/level0.py` + `src/netsearch`, log in `runs/validation.log`) reproduces MinT's settled values.

| Cell | MinT | Ours |
|---|---|---|
| (1,5,5) / (1,5,6) | max s = 5 | exists / none |
| (2,6,8) | exists | exists |
| (2,7,7) / (2,7,8) | max s = 7 | exists / none |
| (2,8,6) / (2,8,7) | max s = 6 | exists / none |
| (3,8,10) | exists | exists |

- **Explicit (3,8,10) net:** `runs/sol_3_8_10.txt` gives rows 0..3 of each C_j. `check/verify_net.py` completes the matrices and computes the exact t-value from the definition over all compositions, getting **t = 3**.
- **CNF soundness check:** the depth-2 CNF is SAT for all three (3,8,10) level-0 classes, which is consistent with existence.

## What was not settled

**(3,10)…(3,15) at s = 8 (needs no (3,10,8) or no (3,11,8)).**
- The depth-2 relaxation is SAT for the configuration whose 8 first rows are independent. It is UNSAT for the other configuration (weight-8 kernel).
- A full-depth search would be needed. It was started, but under this machine's load (load average about 140) it did not finish within the budget. See `runs/netsearch_3_10_8.log`.

**(6,10,33).** Level 0 is the classification of 34-element Sidon sets in F2^10 (equivalently, [33,23,5] codes). That is a larger classification, and it was not attempted.

**Method note.** The new obstructions live entirely at depth 2, so they are statements about linear ordered orthogonal arrays of depth 2 (OOA(2^m, s, S_2, strength k)). MinT's OOA LP bound is not strong enough to see them. No LP/SDP certificate was needed.

## Files

| Path | What it holds |
|---|---|
| `STATUS_CHECK.md` | live MinT values, and the novelty check |
| `src/level0.py` | level-0 classification from kernel codes |
| `src/netsearch.c` | exhaustive search; validation log in `runs/validation.log` |
| `src/cnf_depth2.py` | CNF generator |
| `sat/` | CNFs and LRAT proofs, with `SHA256SUMS` |
| `check/explore_3_8_11.py`, `check/all_level0_3_8_11.py`, `check/verify_net.py` | independent checks |
| `raw/` | MinT HTML snapshots |

**To reproduce a check:** `five-sages/tools/cake_lpr sat/d2_3_8_11_0.cnf sat/d2_3_8_11_0.lrat`
