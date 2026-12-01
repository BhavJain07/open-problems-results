PARTIAL (audited: maths CONFIRMED; novel parts = 1e10 verification, Iwaniec infinitude, density ≥ 0.935; reduction and family are prior work)

Kourovka 20.51 (MacHale) is still open in v50 (see STATUS_CHECK.md). We did not settle it.

Proved results:
1. **Reduction (Lean).** 20.51 holds iff every prime t ≥ 5 is k(G) for some non-abelian G of odd
   order. The proof uses k(G × C_s) = s·k(G) and 9 = k(C_19 ⋊ C_3).
2. **Formula (Lean).** k(C_p ⋊ C_n) = n + (p−1)/n. On paper we also prove general formulas for
   A ⋊ H with A and H abelian, and for fixed-point-free and norm-form modules. These are
   brute-force checked on 218 groups.
3. **Computation.** Every odd t with 3 < t ≤ 10^10 is attained by C_P ⋊ C_n × (abelian).
   - For each of the 455,052,509 primes 5 ≤ t ≤ 10^10 there is an odd n ≤ 413 with
     n(t−n)+1 prime.
   - Two independent programs agree: Miller–Rabin with a segmented sieve, and BPSW with a bit
     sieve. Their hashes match.
4. **Infinitely many primes.** ≫ N/(log N)^{3/2} primes t ≤ N are attained, via the family
   3t − 8 = x² + xy + y² and Iwaniec (1974), Thm 1(ii).
5. **Density.** The attained set has lower density ≥ 0.93497 among odd integers.
6. **Conditional (Lean).** If every prime t ≥ 5 has an odd n, 3 ≤ n < t, with n(t−n)+1 prime,
   then the formal-conjectures statement `kourovka_20_51` holds. This is
   `kourovka_20_51_of_primes`.
7. **Small range (Lean).** The statement holds unconditionally for t ≤ 200 (`kpred_le_200`).

Lean file: `formal/Formal/Kourovka/K2051.lean`. It is sorry-free and uses only the standard
axioms.

What is missing is a uniform "prime value of a quadratic polynomial" statement, which is in the
territory of Hardy–Littlewood conjecture F.
