# Status check (2026-11-29)

**Problem.** Milojević–Sudakov, *On the probability a weighted Bernoulli sum exceeds its mean*,
arXiv:2606.30287 (v1, 29 Jun 2026, 4 pages). Conjecture 1: if w_1..w_m > 0, Σw_i = 1, v_i iid
Bernoulli(p), then P[Σ w_i v_i ≥ p] ≥ p for every 0 ≤ p ≤ 1/3.

**Known results (from the paper and the First Proof report):**
- p = 1/n: Alon–Emek–Feldman–Tennenholtz (SIAM J. Discrete Math. 2013) give a random-colouring coupling.
- p ≤ 10^-46: MS Theorem 4 plus Pokrovskiy's linear MMS bound. This is conditional on Conjecture 3 for larger p, and under full MMS it would give p ≤ 1/4.
- The conjecture is false for every p ∈ (1/3, 1) \ {1/2}, via w = (1/3,1/3,1/3) and w = (1/2,1/2) (MS Prop. 7).
- AEFT also prove P ≥ p(1−p)/10 for all p.
- **First Proof, second batch (arXiv:2606.18119), Problem 3** was exactly this question. Of four AI submissions, ProofCouncil (System A) passed with "minor revisions". It proved p = 1/k and p = 2/k (k ≥ 6) via a pairing lemma, plus the counterexamples. Systems B, C and D were rejected (false lemmas). So the problem **has been attacked by AI labs**; the full range p ≤ 1/3 is open.
- The authors say proving p ≤ 1/3 "may be comparably hard as solving the MMS conjecture fully".

**Follow-up search** (arXiv, web; Nov 2026). No paper proves or refutes Conjecture 1. Related but not resolving it:
- Zhi Ling, *On Samuels' conjecture*, arXiv:2608.18392. It claims Samuels' conjecture, but that bounds P[sum < λ] from below, the wrong direction for us (MS §3).
- An entropic analogue of MMS, arXiv:2606.30486.
- Džavoronok, MMS in hypergraphs, arXiv:2605.22708.

**Verdict:** OPEN. Proceed; the race risk is real (First Proof batch 2).

## Update 2026-12-02 (round 2)
- **First Proof batch 2, Submission 3A** (System A, IMProofBench/ProofCouncil). Source: github.com/1stproof/batch-2, batch-2-AI-solutions/problem-03/submission-A.tex; local copy in dl/sub3A.tex. It already contains:
  - the colouring criterion (pointwise MMS(n,k) ⇒ k/n good);
  - 2/b for b ≥ 6;
  - 1/2 good;
  - multiplicative closure, and G closed (both one-sided limits);
  - the reduction to [1/6, 1/3];
  - the pivot/unit-gap reformulation and the pivot-plus-dust sharpness example;
  - enumeration of down-sets on ≤ 5 coordinates.
  It does **not** give the quantitative supermultiplicativity, any MMS values with k ≥ 3, or certificates.
- **Barritz**, Zenodo 10.5281/zenodo.23779015 (29 Oct 2026; AI-assisted; "candidate" status). Surplus F ≥ p + 3/256 for m ≤ 7 when all wᵢ < p, sharp for m = 4..7. Hence the conjecture holds for m ≤ 7 (Corollary 2 there).
- No newer arXiv or Zenodo item resolving the conjecture was found.
