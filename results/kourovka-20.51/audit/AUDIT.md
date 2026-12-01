# Adversarial audit: Kourovka 20.51 partial result

Date: 2026-11-29. Auditor files are all in `kourovka-20.51/audit/`. They were written before reading `../src/`.
- `acover.c`: independent full-range cover search to 10^10, plus the density log-sum.
- `abrute.py`, `abrute2.py`: brute-force class counts.
- `K2051_axioms.lean`: the Lean file plus `#print axioms` and a statement-shape `example`.
- `*.out`: outputs.

## Verdict summary

| # | Claim | Verdict |
|---|---|---|
| 1 | Reduction to prime t (Thm 1) | **CONFIRMED** (mathematics). **Not novel**, see §7 |
| 2 | Class-number formulas (Thm 2, Cor 2.2, 2.3, norm-form modules, C3×C3 / C9 families) | **CONFIRMED** |
| 3 | Every odd 5 ≤ t ≤ 10^10 is attained (Thm 3) | **CONFIRMED** by an independent full re-run |
| 4 | ≫ N/(log N)^{3/2} prime t ≤ N attained, via Iwaniec 1974 Thm 1(ii) (Thm 4) | **CONFIRMED**, with one minor wording error |
| 5 | Lower density ≥ 0.93497 (Cor 5) | **CONFIRMED** |
| 6 | Lean: sorry-free, standard axioms, verbatim FC statement, conditional theorem | **CONFIRMED** |
| 7 | Novelty / STATUS_CHECK literature claims | **DISPUTED**: there is significant prior work that STATUS_CHECK misses or misdescribes |

Overall: the mathematics is correct and I could not break it. The novelty and prior-work section must
be rewritten.

---

## 1. Reduction (Thm 1): CONFIRMED

- k(G × C_s) = s·k(G).
- G × C_s is non-abelian of odd order whenever G is non-abelian of odd order and s is odd.
- Every odd t > 3 either has a prime factor p ≥ 5, giving t = p·(odd), or equals 3^a with a ≥ 2,
  giving t = 9·3^{a−2}.
- 9 = k(C_19 ⋊ C_3) = 3 + 18/3.

Brute-force checks (`abrute.out`):
- C_19 ⋊ C_3 has order 57, is non-abelian, and has k = 9.
- (C_19 ⋊ C_3) × C_s gives k = 27, 45, 81 for s = 3, 5, 9.

Edge cases:
- t = 5: C_7 ⋊ C_3, which is the only witness with n = 3.
- t = 7: C_13 ⋊ C_3 and C_11 ⋊ C_5.
- t = 3^a: handled by 9·3^{a−2}.
- t = 3: correctly excluded.

The Lean proof (`kpred_of_prime_dvd`) handles the "only prime factor is 3" branch by
`Nat.eq_prime_pow_of_unique_prime_dvd` and k ≥ 2. Burnside's congruence (|G| ≡ k(G) mod 16 for odd
|G|) is stated correctly.

## 2. Class-number formulas: CONFIRMED

I re-derived Lemma 2.1 (commuting-pair count in A ⋊ H with A and H abelian), Cor 2.2 and Cor 2.3 by
hand. I also re-derived the C_3×C_3 formula k = 9 + 3e1 + e2 + 3e3, using the subgroup lattice: 1
trivial pair, 8 pairs per order-3 subgroup and 48 generating pairs. The C_9 formula
9k = m1(m2+8) + 72 checks out the same way.

Independent brute force (`abrute.py`, `abrute2.py`) uses orbit closure under conjugation by
generators on an explicit Z^d/L ⋊ C_n. No formula is used. Results:
- Frobenius C_P ⋊ C_n: 59 cases (18 primes P ≤ 271, all odd n | P−1 with n ≥ 3). 0 failures. All
  are non-abelian of odd order.
- Norm-form groups Z[ω]/(x+yω) ⋊ C_3, for (u,v) ∈ [−4,4]² of the Iwaniec family F: 79 cases, k = t
  in all.
- 298 general Eisenstein α with odd N(α) coprime to 3: 3k = N + 8 in all. This includes non-cyclic A
  such as (Z/7)², F_25, F_121 and F_289.
- Cor 2.2 with fixed points and non-coprime 3-parts (e.g. Z/9 with σ = ×4, Z/27, mixed sums), q = 3
  and q = 5: 23 cases, 0 failures.
- C_9 family: 3 cases agree.

## 3. Computation to 10^10 (Thm 3): CONFIRMED

`acover.c` is my own code:
- segmented byte sieve;
- deterministic Miller–Rabin, with bases 2..17 for P < 3.4·10^14 and 12 bases otherwise;
- trial division by the 12 smallest primes.

It does a **full** re-run over all primes 5 ≤ t ≤ 10^10, split into two processes. This is stronger
than a random spot-check.

**Results** (`acover_a.out`, `acover_b.out`):

| range | primes ≥ 5 | NOWITNESS | max least n |
|---|---|---|---|
| [0, 5·10^9) | 234,954,221 | 0 | 391 at t = 3,727,879,409 |
| [5·10^9, 10^10] | 220,098,288 | 0 | 413 at t = 5,608,104,679 |

- The total is 455,052,509 = π(10^10) − 2. Every prime 5 ≤ t ≤ 10^10 was processed and has a witness.
- **The full least-n histograms are identical** to the project's `results/check_{a,b}.out`, line for line.
- **The full lists of (t, n) with n ≥ 61 are identical** to `results/list_{a,b}.txt.gz`:
  3,340,651 records in the lower half and 3,919,621 in the upper half. So least n agrees for every
  t with n ≥ 61, and the n < 61 counts match bucket for bucket.
  - Caveat on my run: the disk was 99% full, and around 19:58 each of my list files lost one
    contiguous block of buffered writes. The gaps were t ∈ [3.958·10^9, 4.053·10^9] and
    [8.053·10^9, 8.146·10^9].
  - The in-memory histograms were unaffected.
  - I re-ran both windows (`gap_{a,b}.out/.txt`; NOWITNESS 0) and spliced them in. After that,
    both lists match exactly.
- The writeup's statistics are confirmed. n = 3 suffices for 11.47% of primes ("11.5%") and n ≤ 15
  for 66.43% ("66%").
- I did not recompute the project's order-dependent hash; it uses their own formula. Their two
  programs agree on it, and my agreement on histograms and lists is the independent confirmation.

Logic check:
- P = n(t−n)+1 is odd, because t − n is even.
- n | P − 1, so C_n ≤ Aut(C_P) acts fixed-point-freely.
- |G| = nP is odd, and G is non-abelian because n ≥ 3.
- Composite t ≤ 10^10 have every prime factor ≤ 10^10, and the direct-product step keeps G odd and
  non-abelian.

## 4. Iwaniec application (Thm 4): CONFIRMED (minor wording error)

I read the statement from the original scan (Acta Arith. 24 (1974) 435–459, p. 435, matwbn.icm.edu.pl):

> **Theorem 1.** Let P(x,y) = ax²+bxy+cy²+ex+fy+g ∈ Z[x,y], deg P = 2, (a,b,c,e,f,g) = 1, P(x,y) be
> irreducible in Q[x,y], represent arbitrarily large odd numbers and depend essentially on two
> variables. Then (i) N log^{-1} N ≪ Σ_{p≤N, p=P(x,y)} 1 if D = af² − bef + ce² + (b²−4ac)g = 0 or
> Δ = b²−4ac is a perfect square; (ii) N log^{-3/2} N ≪ Σ_{p≤N, p=P(x,y)} 1 ≪ N log^{-3/2} N if
> D ≠ 0 and Δ is different from a perfect square.

The sum runs over primes p ≤ N that are represented, so it counts **distinct** primes, not
representations.

Check for F(u,v) = 3u²+3uv+3v²+2u+v+3:
- (3,3,3,2,1,3) has gcd 1.
- D = 3 − 6 + 12 − 81 = −72 ≠ 0. The 3×3 conic matrix [[6,3,2],[3,6,1],[2,1,6]] has determinant
  144 ≠ 0, so the conic is non-degenerate and F is irreducible over C, hence over Q.
- ∂F/∂u and ∂F/∂v are linearly independent.
- F(2j,0) = 12j²+4j+3 is odd and unbounded.
- Δ = −27 is not a square.

So case (ii) applies exactly as claimed.

**The "t prime and P prime simultaneously" worry does not arise.** Thm 4 does **not** use the Frobenius
group C_P ⋊ C_n. It uses A = Z[ω]/(α) with α = (3u+1) + 3vω (up to the sign convention for v) and
N(α) = 3t − 8. A is an arbitrary abelian group of order 3t − 8; it can be composite and need not be
cyclic. A ⋊ C_3 has k = 3 + (N−1)/3 = t, and t is the only quantity that must be prime.
- I verified the identity 3F − 8 = (3u+1)² + (3u+1)(3v) + (3v)².
- I brute-forced k = t for 79 values of (u, v).
- 3 ∤ N, so ω acts fixed-point-freely.
- N is odd when t is odd.
- The group is non-abelian once N > 1, i.e. t ≥ 5.

The logic is sound.

Issues:
- **(minor error)** WRITEUP §4 says "every t = F(u,v) ≥ 5 lies in 𝒦". This is false as stated. F takes
  even values (F(1,0) = 8, F(1,2) = 28, …), and then N = 3t − 8 is even, so A ⋊ C_3 has even order
  (my brute force flags 19 such cases). The statement should read "every **odd** t = F(u,v) ≥ 5".
  Theorem 4 is unaffected, because primes ≥ 5 are odd.
- (context) Fuchs–Hsu–Rickards–Schindler–Stange (arXiv:2504.20289) show that Iwaniec-type lower bounds
  can **fail** for *primitive* representations. Primitivity is not needed here, because any (u, v)
  works, so this does not affect Thm 4. It is worth a sentence in the writeup.
- Thm 4 is, as the writeup says, weak: Σ 1/p over these primes converges, so it does not affect the
  density.

## 5. Density (Cor 5): CONFIRMED

Re-derivation: an odd t is covered if 9 | t or some prime 5 ≤ p ≤ 10^10 divides t. The uncovered set
is periodic mod 9·∏p, and by CRT its density among odd integers is exactly (8/9)·∏_{5≤p≤10^10}(1−1/p).
So 𝒦 has lower density ≥ 1 − (8/9)∏.

Two checks:
- **Exact sum:** my own Σ log1p(−1/p) over all 455,052,509 primes, in long double, from `acover`.
  The sum is −2.584655923616 − 0.030565582010, so ∏_{5≤p≤10^10}(1−1/p) = 0.07315158.
  - This sits just below the claimed upper bound 0.0731517.
  - The complement has density ≤ 0.0650236, so the lower density is ≥ **0.9349764**.
- **Analytic:** Dusart's explicit Mertens bound, |∏_{p≤x}(1−1/p) − e^{−γ}/log x| ≤ (e^{−γ}/log x)·0.2/log³x
  for x ≥ 2278383, gives ∏_{5≤p≤10^10} ∈ [0.0731504, 0.0731528]. Hence lower density ≥ 0.934975.
  This agrees with the claimed 0.93497 and does not depend on the exact sum.

## 6. Lean: CONFIRMED

I ran `lake env lean` on a copy of K2051.lean with appended `#print axioms` commands (4 min 40 s).
- It compiles with warnings only: unused variables, deprecated `push_neg`, `haveI` style and one
  unused `done`.
- `kourovka_20_51_of_primes`, `kpred_le_200`, `card_conjClasses_frob` and `kpred_of_primes` depend only
  on [propext, Classical.choice, Quot.sound].
- The FC statement is verbatim. `diff` of the theorem body against
  `sources/formal-conjectures/FormalConjectures/Kourovka/20_51.lean` at HEAD 7efc6d1 is empty, both
  for the docstring copy and for the conclusion of `kourovka_20_51_of_primes`.
- An appended `example` with the exact FC proposition, closed by `kourovka_20_51_of_primes hyp`,
  type-checks.
- The hypothesis is exactly `∀ q, q.Prime → 5 ≤ q → ∃ n, Odd n ∧ 3 ≤ n ∧ n < q ∧ (n*(q−n)+1).Prime`,
  as claimed.
- `KPred` is the FC inner existential with `Type`, `Group`, `Finite`, non-commuting pair, `Odd card` and
  `Nat.card (ConjClasses G) = t`.

Caveat: the Lean development does not formalise Thm 2 beyond the cyclic Frobenius case, nor Thm 4.
The writeup does not claim otherwise.

## 7. Novelty: DISPUTED (STATUS_CHECK.md is wrong on a key point)

1. **Buckley & MacHale, "Conjugate deficiency in finite groups", Irish Math. Soc. Bull. 71 (2013) 13–19.**
   STATUS_CHECK says this paper "contains nothing on 20.51". **That is false.** On pp. 17–18:
   - It states that the non-abelian group of order pq has p + (q−1)/p classes.
   - Problem 7 asks: for odd n > 3, are there primes 2 < p < q with p | q−1 and n = p + (q−1)/p?
     This is exactly the project's sufficient condition with n restricted to primes.
   - It reports "Computer results [2] show that this result is true for all n, 3 < n < 10 000 001",
     where [2] is Ch. van den Bosch, personal communication.
   - It says this would answer "For each odd k > 3, does there exist an odd order nonabelian group with
     exactly k conjugacy classes?", posed by MacHale (cited to the 17th Kourovka edition).
   - It also notes the direct-product multiplicativity, for r(G).

   So the Frobenius family, the arithmetic reformulation and a verification to 10^7 (for every odd n,
   with no reduction needed) were published in 2013, the very paper STATUS_CHECK cites.

2. **Left to Solve / `lefttosolve2/open-math-agents`** (GitHub), 2026-11-27, before this work:
   - `reductions/Kourovka.20.51.kourovka_20_51.R1.lean` (credited @desenyon) is a Lean reduction of the
     FC statement to H1 ∧ H2. H1 says every prime t > 3 is p + (q−1)/p with p, q odd primes and p | q−1.
     H2 is the class count. It uses direct products with C_n and C_19 ⋊ C_3 for 9, which is the same
     reduction as Thm 1.
   - H2 has a Lean proof (`proofs/…R1.H2.lean`, 2026-11-27).
   - R2 (2026-11-29, @shakayami) generalises to cyclic Z/N with fixed-point-free u of odd order d,
     where d need not be prime.
   - GitHub issue 555tery/quandle-orbit-series#73 (2026-11-27) discusses this.
   - senamakel/conjectures-lean notes H1 is "a Bunyakovsky-type statement".

**What remains new** (as far as I can find):
- the 10^10 verification, which extends the 2013 bound of 10^7 by three orders of magnitude and is
  doubly checked;
- Thm 4 (Iwaniec, infinitely many primes; norm-form family with non-cyclic kernels);
- the explicit density bound;
- the general metabelian class formula as a packaged tool (classical in substance);
- allowing composite odd n in the Lean conditional. This is minor, and R2 does something similar.

I searched these sources and found no 20.51 content in any of them:
- arXiv: 2607.17477, 2608.29219 and 2608.03003. The last is on 21.88, a different MacHale problem.
- Kourovka v50, 2 Nov 2026, the latest version: 20.51 is unstarred with no comment.
- GitHub code and issue search.

Required fixes:
- Rewrite WRITEUP §8 and STATUS_CHECK.md to cite Buckley–MacHale 2013 (Problem 7, the 10^7
  computation) and the Left to Solve R1/R2 Lean reductions.
- Downgrade the novelty claims for the reduction, the Frobenius family and the conditional Lean
  theorem.
- Fix the "every t = F(u,v)" parity slip.

## Minor inconsistencies
- The brute-force count is "215 groups" in WRITEUP and "218 groups" in STATUS. The difference is the
  3 spotcheck groups. Harmless.
- The WRITEUP percentages ("n = 3 suffices for 11.5%", "n ≤ 15 for 66%") are confirmed: 11.47% and
  66.43%.
- WRITEUP §5's "(8/9)·∏" derivation and the "Σ_{p∈𝒦} 1/p = ∞ needed for density 1" remark are correct
  as sufficient-condition statements. 𝒦 could also contain t with no prime factor in 𝒦, through
  non-direct-product groups, so this is not a necessary condition.
