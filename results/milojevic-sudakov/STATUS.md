# STATUS: PARTIAL (round 2, 2026-12-02)

The Milojević–Sudakov Conjecture 1 (arXiv:2606.30287) is **still open**. It was First Proof batch-2 Problem 3, so it is raced.

**Prior work (credited):**
- First Proof Submission 3A (ProofCouncil):
  - colouring criterion;
  - 2/b for b ≥ 6;
  - 1/2 is good;
  - closure under products and limits;
  - reduction to [1/6, 1/3];
  - pivot form and pivot-dust sharpness.
- Barritz (Zenodo 23779015): m ≤ 7, with surplus 3/256.
- AEFT: 1/n.
- MS: p ≤ 10⁻⁴⁶.

**Ours (audited in round 1; extended in round 2):**
1. **Quantitative supermultiplicativity** α(qr) ≥ α(q)α(r), and the ratio reduction: a bound α ≥ c·p on (1/6, 1/3] propagates to (0, 1/3]. Both are in Lean (`holdsWith_mul`, `ratio_of_sixth_third`), alongside 3A's closure facts. Axioms are standard only.
2. **44 new good parameters** in (1/6, 1/3), from MMS solved for k ≤ 7 (Chowdhury f(3) = 11; Hartke–Stolee f(4..7)).
   - Includes 3/11, 5/17, 3/10 and 7/23 ≈ 0.304.
   - 21 rest on exact proofs; 23 (k = 6, 7) rest on HS's floating-point CPLEX runs.
   - 3/10 was flagged by 3A as needing averaged information.
3. **Conjecture verified for ≤ 10 weights.**
   - The exact certificate for m = 10 has 195,675 nodes and passes the independent checker in 24 min.
   - m ≤ 9 were also regenerated in `certs/v2`.
   - The checker gap is patched in both the generator and the checker.
4. **Obstruction.** No interval is obtainable by perturbation, because the pivot-dust example gives zero slack at every p. Density of good values in (1/6, 1/3] is equivalent to the full conjecture.

**Paper:** `paper/main.pdf` (amsart, 6 pp).

**Not achieved:**
- any interval of good p;
- m = 11 (about 40 core-hours projected);
- removing the CPLEX caveat (would need an exact MMS(n,6/7) re-verification).
