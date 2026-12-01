PARTIAL (audited: maths confirmed; product closure is prior work (First Proof 3A); new = m≤9 certificates, MMS-derived good values, quantitative supermultiplicativity)

The Milojević–Sudakov Conjecture 1 (arXiv:2606.30287) is **still open**. It was also First Proof batch-2 Problem 3, so it is raced by AI labs.

**New results (rigorous):**
1. **Multiplicativity.** The set G of good p is closed under products, and α(qr) ≥ α(q)α(r). It is also closed under left limits, and 1/2 ∈ G.
2. **Reduction.** The conjecture on (1/6, 1/3] implies it on [0, 1/3]. Equivalently, the conjecture holds iff G is left-dense in (1/6, 1/3]. Also, the worst ratio α(p)/p over (0, 1/3] is attained in (1/6, 1/3].
   - Items 1 and 2 are formalised in Lean: `formal/Formal/MilojevicSudakov/Product.lean`. No sorry, standard axioms only.
3. **New good parameters.** k/n ∈ G for 3 ≤ k ≤ 7 and n ≥ f(k), where f = 11, 14, 17, 20, 23 (the MMS cases solved by Chowdhury and by Hartke–Stolee). Products of these are also good. Examples include 2/7, 3/10, 5/17 and 7/23 > 1/4.
4. **Computer-assisted proof for small m.** The conjecture holds for all weight vectors with at most 9 weights and all p ≤ 1/3. This uses exact branch-and-bound certificates (`certs/`), checked by an independent checker (`scripts/check_cert.py`). A float-only run for m = 10 found no violation.

**Not achieved:** a proof for arbitrary m on any p-interval, or a counterexample.

See WRITEUP.md. Novelty still needs an adversarial audit; in particular, the AEFT full text has not been checked for the product observation.
