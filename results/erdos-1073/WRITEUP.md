# Erdős #1073: composite divisors of n!+1

**Problem.** Let A(x) = #{u < x composite : u | n!+1 for some n}. Is A(x) ≤ x^{o(1)}?
(This is the wording of erdosproblems.com/1073 and of formal-conjectures `Erdos1073.erdos_1073`, FC commit 7efc6d1b.)

**Summary of findings.**
1. **Rigorous, elementary results:**
   - every prime factor of u exceeds n, and n < √u (§1);
   - A(x) → ∞, with A(x) ≫ log x / log log x (§1);
   - an upper bound with a modest log-power saving over the trivial x (§2):
     > A(x) ≪ x / √(log x · log log x).

   None of this comes close to x^{o(1)}. The structural lemmas and A(x) → ∞ are formalised in Lean (§5).
2. **Heuristic and data: the answer should be NO.**
   - A random model, corrected for three deterministic families of solutions of n! ≡ -1 (mod p), predicts
     > A(x) ~ C·√x/(log x)² with C ≈ 18.8.
   - The model matches exact counts to within 7% for every decade from 10^4 to 10^12, and to within 2.6% for every decade from 10^8 on (§3, §4).
   - Already the OEIS data to 10^8 shows A(x)(log x)²/√x ≈ 24 to 25, flat over five decades.
   - So A(x) = x^{1/2+o(1)} conjecturally, which is far from x^{o(1)}.
   - A rigorous disproof would need a lower bound A(x) ≥ x^c, i.e. infinitely many n for which n!+1 has two prime factors whose product is ≤ (n!)^{o(1)}. That is far beyond current technology.
3. **Computation:** I found all u ≤ 10^12, extending OEIS A256519 (719 terms, < 10^8) to 29,985 terms. Soundness was checked independently. Completeness matches the OEIS b-file exactly below 10^8.

---

## 1. Elementary structure

**Lemma 1.** If u | n!+1 and p is a prime dividing u, then p > n.

*Proof.* If p ≤ n then p | n!, and p | n!+1, so p | 1. ∎

**Corollary 2.** If u is composite and u | n!+1, then n < P⁻(u) ≤ √u. Here P⁻ denotes the least prime factor.

So the condition "for some n" may be replaced by "for some n < P⁻(u)". This shows A256519 is the same set: its definition is (c−k)! ≡ −1 (mod c) with 1 < k < c.

**Proposition 3 (trivial lower bound).** For every prime p ≥ 5, u_p := (p−1)!+1 is composite and is counted, with witness n = p−1. Hence A(x) ≥ #{p ≥ 5 : (p−1)! + 1 < x} ≫ log x / log log x. In particular A is unbounded.

*Proof.* By Wilson's theorem, p | u_p. Also u_p ≥ 2(p−1)+1 > p, since (p−1)! ≥ 2(p−1) for p ≥ 5. So u_p is a proper multiple of p, hence composite. ∎

**Lemma 4 (deterministic solutions mod p).** Let p be an odd prime.
- (a) Wilson reflection: k!·(p−1−k)! ≡ (−1)^{k+1} (mod p) for 0 ≤ k < p.
- (b) n = p−1 always solves n! ≡ −1 (mod p).
- (c) If n is odd and n! ≡ −1 (mod p), then (p−1−n)! ≡ −1 (mod p). So odd solutions come in pairs.
- (d) If p ≡ 3 (mod 4), then ((p−1)/2)!² ≡ 1, so ((p−1)/2)! ≡ ±1 (mod p). By Mordell's theorem the sign is −1 exactly when h(−p) ≡ 1 (mod 4), for p > 3. So n = (p−1)/2 is a solution for about half of these primes.

*Proof.*
- (a) Induct on k; the step uses p−1−k ≡ −(k+1).
- (b) This is (a) with k = 0.
- (c) From (a), n!(p−1−n)! ≡ 1 for odd n.
- (d) Write (p−1)! = (−1)^{(p−1)/2}((p−1)/2)!² and apply Wilson. ∎

## 2. An unconditional upper bound

**Theorem 5.** A(x) ≪ x / √(log x · log log x).

*Proof.* Let z ≥ 2 be a parameter. Each u counted by A(x) has a witness n < P⁻(u) (Corollary 2). Split according to whether P⁻(u) > z.

**(i) P⁻(u) > z.** These u are among the integers below x with no prime factor ≤ z. By the standard upper-bound sieve (Brun or Selberg; e.g. Tenenbaum, *Introduction to Analytic and Probabilistic Number Theory*, Part III §6), there are Φ(x, z) ≪ x / log z of them, uniformly for 2 ≤ z ≤ x.

**(ii) P⁻(u) ≤ z.** Then the witness satisfies n < z, and n ≥ 2, because 0!+1 = 1!+1 = 2 has no composite divisor. By Lemma 1, u is a product of primes > n that divide N = n!+1.

Count those primes. If there are ω of them, then (n+1)^ω ≤ N ≤ (n+1)^n, using n! ≤ n^n and n^n + 1 ≤ (n+1)^n. So ω ≤ n.

Count prime factors of u. Since u < x and every prime factor exceeds n, Ω(u) ≤ K_n := ⌊log x / log(n+1)⌋.

So u corresponds to a multiset of at most K_n elements drawn from at most n primes. The number of such multisets is at most C(n+K_n, n). Hence

  A(x) ≤ Φ(x, z) + Σ_{2 ≤ n < z} C(n + K_n, n).

Now take log z = L := ½√(log x · log log x), and bound C(n+K, n) with K = K_n in three cases.
- **n ≤ (log x)^{1/3}.** Here K ≤ 2 log x, so C ≤ (n+K)^n ≤ (3 log x)^n = x^{o(1)}.
- **(log x)^{1/3} < n ≤ K.** Then C ≤ 2^{n+K} ≤ 4^K = x^{log 4 / log(n+1)} ≤ x^{5/log log x} = x^{o(1)}.
- **n > K.** Then C ≤ (e(n+K)/K)^K ≤ (2en/K)^K = exp(K log n − K(log K − 1 − log 2)). Since K log n ≤ log x, this is at most x·exp(−K(log K − 1.7)). The function K ↦ K(log K − 1.7) is increasing, and K_n ≥ K_z for n < z. So this case contributes at most z·x·exp(−K_z(log K_z − 1.7)).

  Evaluate this at n = z. There K_z = (2 + o(1))√(log x / log log x) and log K_z = (½ + o(1)) log log x. So K_z log K_z = (1 + o(1))√(log x · log log x) = (2 + o(1))L, and K_z = o(L). The contribution is therefore ≤ x·exp(L − (2 − o(1))L) = x·e^{−(1−o(1))L}.

Summing over the fewer than z values of n, case (ii) contributes at most z·x^{o(1)} + x·e^{−(1−o(1))L}. Here z·x^{o(1)} = x^{o(1)} because L = o(log x). Both terms are o(x / log z). So

  A(x) ≪ x / log z ≍ x / √(log x · log log x). ∎

**Remarks.**
- **The method stops at x / log x.** Part (i) cannot do better than x / log x even with z = x^δ: the obstruction is semiprimes pq with p ≍ √x. Heuristically, these are exactly where almost all of A(x) lives (§3). Any power saving needs real information on the joint solvability of n! ≡ −1 modulo p and modulo q with n < p. A per-prime bound such as #{n < p : n! ≡ −1 (mod p)} ≪ p^{2/3} (from Lemma 4(a)-type gap arguments; Garaev–Luca–Shparlinski) does not supply it.
- **Novelty.** I expect Theorem 5 is folklore-level. I found no statement of any upper bound for A(x) in the literature.

## 3. Heuristic: A(x) ≈ 18.8 √x/(log x)²

**Naive random model.** For composite u with P⁻(u) = p, treat n! mod u, for n < p with n!+1 ≥ u, as uniformly random units. The probability that some n works is then ≈ p/φ(u).

The dominant terms are u = pq with p < q. They contribute

  E₂(x) = Σ_{p<q, pq<x} p/((p−1)(q−1)) ≈ Σ_{p≤√x} log(log(x/p)/log p) ~ 8√x/(log x)²,

with the mass coming from p = √x·e^{−s}, s = O(1), so q ≍ p ≍ √x. Two other cases are negligible:
- prime squares p² contribute ~ log log x;
- Ω(u) ≥ 3 contributes O(x^{1/3+o(1)}).

The naive model **underpredicts the data by a stable factor ≈ 2.4** (§4). The factor is explained by the deterministic solutions of Lemma 4:
- **Wilson (n = p−1).** p | (p−1)!+1 always holds, so u = pq is counted whenever q | (p−1)!+1. This has probability ≈ 1/q, the same size as the random contribution. In the data, 1960 of the 4562 u ≤ 10^10 have witness n = P⁻(u) − 1.
- **Half factorial, p-side.** For p ≡ 3 (mod 4), n = (p−1)/2 solves the congruence mod p with probability ½. This adds ¼ on average. Check: for primes p ≤ 10^5, the mean number of solutions n < p−1 is 1.245, against ≈ 1 for a random model.
- **Half factorial, q-side.** For q ≡ 3 (mod 4) with q < 2p+1, n = (q−1)/2 < p solves mod q with probability ½.

**Corrected model.** The corrected expectation is

  F(x) = Σ_{p<q, pq<x} [ (p−n₀)/((p−1)(q−1)) + (1 + ½·1_{p≡3 (4)})/(q−1) ] + ½ Σ_{q≡3 (4)} Σ_{(q−1)/2 < p < q, pq<x} 1/(p−1) + (prime squares).

Asymptotically, F(x) ~ (8·(1 + 1 + ¼) + 0.83)·√x/(log x)² ≈ 18.8·√x/(log x)². Convergence is slow, with relative corrections of order 1/log x: the value at x = 10^10 is ≈ 23.7·√x/(log x)². The code is `code/heur.c`. It computes the sums exactly over primes q ≤ 5·10^9 and uses Mertens' theorem beyond that.

**Conjecture.** A(x) ~ C√x/(log x)² with C ≈ 18.8. In particular A(x) = x^{1/2+o(1)}, and the answer to Erdős's question is **no**.

Why the "probably no" is robust: the heuristic needs only that, for typical p < q near √x, the residues n! mod q at the O(1) values of n with n! ≡ −1 (mod p) behave randomly. Even the Wilson family alone gives ≈ 8√x/(log x)², provided (p−1)! mod q is equidistributed, for p < q < x/p.

## 4. Computation

**Algorithm** (`code/incid.c`). Every composite u ≤ X counted has all prime factors q > n. If q > √X, then q ≤ X/(n+1). So it suffices to find all incidences (n, q) with q prime and q | n!+1, in these ranges:
- n < q for q ≤ √X;
- n ≤ X/q for √X < q ≤ X/2.

For q ≤ √X we also record v_q(n!+1), capped at q^k ≤ X, by working mod q^k. The total cost is Σ_q min(q, X/q) = X·log 2 + O(X/log X) modular multiplications. `code/build.py` then forms all products of ≥ 2 prime factors (with multiplicity, ≤ X) from the incidences of each n.

**Runs.**
- X = 10^10: 52 s wall time, 2 threads.
- X = 10^12: 83 min wall time, 2 threads, on an Apple-silicon laptop.

**Checks.**
- **Soundness** (`code/check.c`, independent of the search code): for every listed u, trial division confirms u is composite, the recorded witness satisfies n < P⁻(u), and n!+1 ≡ 0 (mod u) is recomputed directly with 128-bit arithmetic. All lists pass.
- **Completeness:** the list below 10^8 agrees term-for-term with Greathouse's OEIS b-file (719 terms, made by an independent PARI brute force). Completeness above 10^8 rests on the argument above plus the code.

**Counts and model comparison.** In the table, c(x) := A(x)(log x)²/√x.

| x | A(x) (u < x) | c(x) | corrected model F(x) |
|---|---|---|---|
| 10^4 | 28 | 23.8 | 27.3 |
| 10^5 | 60 | 25.1 | 60.3 |
| 10^6 | 131 | 25.0 | 135.4 |
| 10^7 | 290 | 23.8 | 311.4 |
| 10^8 | 719 | 24.4 | 736.3 |
| 10^9 | 1837 | 24.7 | 1789.6 |
| 10^10 | 4562 | 24.2 | 4463.8 |
| 10^11 | 11602 | 23.5 | 11393 |
| 10^12 | 29985 | 22.9 | 29666 |

c(x) drifts down slowly (24.9 at 10^9, 22.9 at 10^12). That is consistent with the model's slow approach to its asymptotic constant ≈ 18.8. The naive model E(x) gives 1883 at 10^10 and 12593 at 10^12. The corrected model leaves out Ω ≥ 3, which accounts for about 1.6% of terms at 10^10.

**Breakdown at 10^10.** Of the 4562 terms:
- 4483 are pq;
- 7 are prime squares p², for p ∈ {5, 11, 13, 47, 71, 563, 613}, with witnesses n = 4, 5, 12, 23, 7, 562, 229 (the Wilson primes 5, 13, 563 appear with n = p−1);
- 62 have three distinct primes, 2 have the form p²q, 7 have four distinct primes, and 1 has five.

Every u ≤ 10^10 has exactly one witness n.

Data files:
- `data/a256519_upto_1e12.txt`: b-file format, "index u", for u ≤ 10^12;
- `data/u_1e12.txt`: "u n", where n is the witness;
- `data/inc_1e12.txt`: the incidences "n q v".

## 5. Lean

The file is `formal/Formal/Erdos/E1073.lean`. It copies `A` and `Nat.Composite` from formal-conjectures at commit 7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc. It checks with `lake env lean` and contains no `sorry`. Every theorem below depends only on [propext, Classical.choice, Quot.sound]. The theorems:
- `lt_of_prime_dvd`: Lemma 1.
- `sq_lt`: n² < u, which is Corollary 2.
- `wilson_mem`, `S_infinite`, `A_unbounded`: Proposition 3. This proves `∀ N, ∃ x, N ≤ A x` against the copied definition.
- `factorial_mul_reflect`, `odd_solution_pair`, `half_factorial_sq_eq_one`, `half_factorial_eq_pm_one`: Lemma 4(a), (c), (d).

**Not formalised:**
- Theorem 5, which needs a sieve upper bound Φ(x, z) ≪ x/log z that is not readily available in Mathlib;
- the heuristic;
- the computation.

The open statement `erdos_1073` itself is not proved. Conjecturally it is false.

## 6. Honest caveats
- The main contribution is the **heuristic plus numerical evidence that the answer is "no"**. The evidence is a corrected random model with an explained constant, matching data from 10^8 to 10^12 to within 2.6%. It is not a theorem.
- I could not read Hardy–Subbarao (2002) or Guy's A2. Either might already contain the √x heuristic or say what Erdős expected. The fact that A256519's data visibly grows like √x/(log x)² has presumably been seen by others, but I found no written record of it.
- Theorem 5 is weak and probably folklore-level. Nothing proved here bears on x^{o(1)} versus x^{1/2}.
