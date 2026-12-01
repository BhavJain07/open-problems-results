# Kourovka 20.51: odd class numbers of non-abelian groups of odd order

**Problem (D. MacHale, Kourovka Notebook 20.51, 20th issue 2022; still open in v50, Nov 2026).**
Is it true that for every odd integer t > 3 there is a finite non-abelian group G of odd order
with exactly t conjugacy classes?

Notation:
- k(G) is the number of conjugacy classes of G.
- 𝒦 is the set of all t for which such a G exists.

Since |G| − k(G) ≡ 0 (mod 16) when |G| is odd (Burnside), every element of 𝒦 is odd.

## Summary of results

| | Statement | Status |
|---|---|---|
| Thm 1 | k(G × C_s) = s·k(G). Hence 𝒦·(odd) ⊆ 𝒦, and **20.51 is equivalent to: every prime t ≥ 5 lies in 𝒦** | proved, Lean |
| Thm 2 | k(C_p ⋊ C_n) = n + (p−1)/n for a Frobenius group with prime p and n ∣ p−1. More generally, n·k = \|A\| + n² − 1 for any fixed-point-free C_n acting on an abelian A, and q·k = \|A\| + (q²−1)\|C_A(σ)\| for any C_q (q prime) acting on an abelian A | proved; Frobenius case in Lean |
| Thm 3 | **Every odd t with 5 ≤ t ≤ 10^10 lies in 𝒦.** Witness: C_P ⋊ C_n with P = n(t′−n)+1 prime, where t′ is a prime factor ≥ 5 of t, and C_19 ⋊ C_3 when t is a power of 3 | computation, independently re-checked |
| Thm 4 | #{prime t ≤ N : t ∈ 𝒦} ≫ N/(log N)^{3/2}, unconditionally (from the C_3 family and Iwaniec's theorem) | proved (uses Iwaniec 1974) |
| Cor 5 | 𝒦 has lower asymptotic density ≥ 0.9349 among the odd integers | proved (from Thm 1 + Thm 3) |
| Thm 6 | Conditional: if every prime t ≥ 5 has an odd n, 3 ≤ n < t, with n(t−n)+1 prime (true for t ≤ 10^10), then 20.51 has answer YES | proved, **Lean** (`kourovka_20_51_of_primes`) |

**Verdict: PARTIAL.** The answer is YES for all t ≤ 10^10 and for a lower-density ≥ 93.49% set of
odd t. Heuristically it is YES with overwhelming margin: a prime t has about c·t/log t
admissible n. A full unconditional proof would need, for every prime t, a prime value of
the quadratic polynomial n ↦ n(t−n)+1 or of one of its norm-form analogues. This is a
problem in the area of Hardy–Littlewood conjecture F, and we could not settle it.

---

## 1. Reduction to prime t (Theorem 1)

**Lemma 1.1.** For finite groups G and H, k(G × H) = k(G)·k(H). In particular,
k(G × C_s) = s·k(G).

*Proof.* The conjugacy classes of G × H are exactly the products of a conjugacy class of G with a
conjugacy class of H. (In Lean we use commProb(G×H) = commProb(G)·commProb(H) together with
commProb(G) = k(G)/|G|.) ∎

If G is non-abelian of odd order and s is odd, then G × C_s is non-abelian of odd order. Hence
d ∈ 𝒦 and s odd imply ds ∈ 𝒦.

**Theorem 1.** 𝒦 ⊇ {odd t > 3} if and only if every prime p ≥ 5 lies in 𝒦.

*Proof.* (⇐) Let t > 3 be odd. If some prime p ≥ 5 divides t, then t = p·(t/p) with t/p odd,
so t ∈ 𝒦. Otherwise t = 3^a with a ≥ 2, so t = 9·3^{a−2}, and 9 = k(C_19 ⋊ C_3) by Theorem 2.
(⇒) is trivial. ∎

## 2. Class-number formulas (Theorem 2)

**Lemma 2.1 (general split metabelian formula).** Let G = A ⋊ H with A and H abelian (any
orders). Then

  k(G) = (1/|H|) Σ_{h,h′∈H} |A / ((h−1)A + (h′−1)A)|.

*Proof.* Use k(G) = #{commuting pairs}/|G|. Write elements as ah with a ∈ A, h ∈ H, and
write A additively.
1. Since H is abelian, (ah)(a′h′) = (a′h′)(ah) holds iff (h′−1)a = (h−1)a′.
2. For fixed (h, h′), this is the kernel of the homomorphism A² → A given by
   (a, a′) ↦ (h′−1)a − (h−1)a′.
3. The image of that map is (h−1)A + (h′−1)A, so the kernel has order
   |A|² / |(h−1)A + (h′−1)A|.
4. Summing over (h, h′) and dividing by |A||H| gives the formula. ∎

**Corollary 2.2 (H = C_q, q prime).** Let σ generate H = C_q acting on an abelian group A. Then

  q·k(G) = |A| + (q² − 1)·|C_A(σ)|.

*Proof.*
1. The pair h = h′ = 1 contributes |A|.
2. Every other pair generates H, and (h−1)A + (h′−1)A = (σ−1)A.
3. |A/(σ−1)A| = |ker(σ−1)| = |C_A(σ)|. ∎

**Corollary 2.3 (Frobenius kernels).** Let H = C_n act fixed-point-freely on an abelian group A,
that is, C_A(h) = 0 for every h ≠ 1. Then n·k = |A| + n² − 1, so

  k = n + (|A| − 1)/n.

In particular, for a prime p and n | p − 1, the Frobenius group C_p ⋊ C_n has k = n + (p−1)/n.

*Proof.*
1. For (h, h′) ≠ (1, 1), the subgroup ⟨h, h′⟩ is cyclic and non-trivial, say ⟨g⟩.
2. Then (h−1)A + (h′−1)A = (g−1)A, and (g−1)A = A because g − 1 is injective, hence bijective.
3. So each of the n² − 1 pairs (h, h′) ≠ (1, 1) contributes |A/A| = 1, and the pair (1, 1)
   contributes |A|.
4. Therefore n·k = |A| + n² − 1. ∎

**Sources of fixed-point-free modules.** Let n be odd and α ∈ ℤ[ζ_n] with gcd(N(α), n) = 1.
1. The ring A = ℤ[ζ_n]/(α) has order |N(α)|.
2. Multiplication by ζ_n is fixed-point-free on A, because 1 − ζ_n^j divides n.
3. So every ideal norm N > 1 coprime to n with N odd gives
   **t = n + (N−1)/n ∈ 𝒦**, realised by A ⋊ C_n.
4. For n = 3 the norm form is x² + xy + y². Hence: *every t with 3t − 8 = x² + xy + y² lies
   in 𝒦*. Since 3t − 8 ≡ 1 (mod 3), it is coprime to 3.

**Two further families,** derived from Lemma 2.1 and used in the exploratory search:
- **H = C_3 × C_3 acting on three modules** A_1, A_2, A_3 with distinct kernels, of orders
  3a_i + 1:

    k = 9 + 3e_1 + e_2 + 3e_3,

  where the e_i are the elementary symmetric functions of the a_i.
- **H = C_9 acting on** A_1 (kernel C_3, order m_1) ⊕ A_2 (faithful and fixed-point-free,
  order m_2):

    9k = m_1(m_2 + 8) + 72.

**Verification.** `src/bruteforce.py` builds each group explicitly as pairs (a, h). It counts classes by orbit closure under conjugation by the generators, which uses no
formula. It checks 215 groups:
- Frobenius groups C_p ⋊ C_n for 20 primes p ≤ 181 and every divisor n of p − 1;
- fixed-point-free cyclic composite kernels;
- 40 random A ⋊ C_q with mixed fixed points, including non-coprime 3-parts;
- the C_3 × C_3 and C_9 families.

All 215 agree with the formulas.

`src/spotcheck.py` also brute-forces the non-diagonal norm-form groups (ℤ/r)² ⋊ C_3 for
r = 5, 11, 17, giving k = 11, 43, 99 = (r² + 8)/3.

## 3. Computation to 10^10 (Theorem 3)

**Theorem 3.** For every prime t with 5 ≤ t ≤ 10^10 there is an odd n with 3 ≤ n < t such that
P = n(t−n)+1 is prime. Hence t = k(C_P ⋊ C_n) by Cor. 2.3, and the group has odd order nP.
Consequently, by Theorem 1, **every odd t with 3 < t ≤ 10^10 lies in 𝒦**.

- **Search** (`src/cover.c`). A segmented sieve finds the primes t. For each, we take the least
  odd n with P prime, testing P by deterministic Miller–Rabin with the 12 prime bases ≤ 37 (valid
  below 3.3·10^24).
  - Ranges [0, 5·10^9) and [5·10^9, 10^10) were run as two processes.
  - Every prime t had a witness; no `NOWITNESS` line was printed.
  - The two ranges cover 234,954,221 + 220,098,288 = 455,052,509 primes t,
    which is π(10^10) − 2, so every prime from 5 to 10^10 was processed.
  - The least n is small. n = 3 suffices for 11.5% of the primes and n ≤ 15 for 66%.
    The largest least n is 391 at t = 3,727,879,409 in the lower range and 413 at
    t = 5,608,104,679 in the upper range.
  - The hashes are 37cd5110cc38e6c2 and 68eeffc5f04dcece.
  - All (t, n) with n ≥ 61 are stored in `results/list_{a,b}.txt.gz`.
  - Spot check (`src/spotcheck.py`): 3000 random stored records were re-verified with sympy for
    primality of t and P and minimality of n. There were 0 failures.
- **Independent check** (`src/check.c`). The second program uses different code: an odd-only bit
  sieve and the Baillie–PSW test, which has no counterexample below 2^64. It passes a self-test
  against trial division below 2·10^6 and rejects a list of base-2 strong pseudoprimes. It
  recomputes the least n for every prime t and produces the same order-dependent hash and
  histogram.
  - **Both halves match exactly:** the counts, the max n and the hashes (37cd5110cc38e6c2 and
    68eeffc5f04dcece) agree, and the full n-histograms are identical (`results/check_{a,b}.out`).

## 4. Infinitely many prime t, unconditionally (Theorem 4)

Put x = 3u + 1 and y = 3v in x² + xy + y². This gives the family

  t = F(u, v) = 3u² + 3uv + 3v² + 2u + v + 3,

with 3t − 8 = (3u+1)² + (3u+1)(3v) + (3v)². By §2, every t = F(u, v) ≥ 5 lies in 𝒦.

F meets the hypotheses of Iwaniec, *Primes represented by quadratic polynomials in two
variables*, Acta Arith. 24 (1974), Theorem 1(ii):
- F is primitive: gcd(3, 3, 3, 2, 1, 3) = 1.
- F is irreducible over ℚ. The conic is non-degenerate, since
  D = af² − bef + ce² + (b² − 4ac)g = 3 − 6 + 12 − 27·3 = −72 ≠ 0.
- F depends essentially on two variables: ∂F/∂u = 6u + 3v + 2 and ∂F/∂v = 3u + 6v + 1 are
  linearly independent.
- F represents arbitrarily large odd numbers: F(2j, 0) = 12j² + 4j + 3.
- Δ = b² − 4ac = −27 is not a square.

Iwaniec's theorem then gives N/(log N)^{3/2} ≪ #{p ≤ N prime : p = F(u, v)}. Hence:

**Theorem 4.** ≫ N/(log N)^{3/2} primes t ≤ N lie in 𝒦.

This is far from the full statement. The reciprocal sum over these primes converges, so it does
not by itself give density 1.

## 5. Density (Corollary 5)

An odd t lies in 𝒦 whenever some prime p ∈ [5, 10^10] divides t, or 9 | t. Among odd integers, the
density of the complement is

  (8/9) · ∏_{5 ≤ p ≤ 10^10} (1 − 1/p).

We computed this exactly over all primes (`src/density.c`, long-double log1p sum with an explicit
rounding allowance). Result:

  ∏_{5≤p≤10^10}(1 − 1/p) ≤ 0.0731517,

which agrees with the Mertens estimate 3e^{−γ}/log(10^10) ≈ 0.07315. So the upper density of
odd t ∉ 𝒦 is at most 0.0650237, and **𝒦 has lower density ≥ 0.93497 among odd integers.**
Upgrading this to density 1 would need Σ_{p∈𝒦} 1/p = ∞, that is, roughly that a 1/log log
proportion of primes lie in 𝒦. Theorem 4 does not give this.

## 6. What a full proof needs, and heuristics

For prime t, membership t ∈ 𝒦 needs a structure that is not a direct product. All the split
metabelian constructions above reduce to "a number of the form n(t−n)+1, or an analogous
expression, is a norm from ℚ(ζ_n)".

The cleanest sufficient condition is that **some n(t−n)+1 with n odd, 3 ≤ n < t, is prime.**
- For fixed t this asks for a prime value of the quadratic polynomial −n² + tn + 1 in a bounded
  range.
- The Hardy–Littlewood/Bateman–Horn heuristic predicts about c·t/log t such n.
- The least such n is tiny in practice: max n = 413 up to 10^10.
- Proving existence for every t is out of reach of current sieve methods. It is a uniform
  "primes in quadratic progressions" statement.

Allowing all n and all norm sets M_n (Cor. 2.3) only adds more chances; it is still not enough to
prove. A positive-proportion statement over prime t looks equally hard, because it involves
twin-prime-type correlations.

## 7. Lean (`formal/Formal/Kourovka/K2051.lean`)

Sorry-free, standard axioms only. Contents:
- `card_conjClasses_frob`: n·k + n² = p + n³ for the explicit affine group ZMod p ⋊ U with |U| = n.
- `card_conjClasses_prod_mul`, `kpred_mul`: multiplicative closure.
- `kpred_frob`, `kpred_of_witness`: Frobenius witnesses give the full Kourovka predicate,
  including non-abelian and odd order.
- `kpred_of_primes`: the reduction to primes (Theorem 1).
- `kourovka_20_51_of_primes`: the formal-conjectures statement, verbatim, under the hypothesis of
  Theorem 6.
- `kpred_5`, `kpred_7`, `kpred_9`.
- `kpred_le_200`: the statement holds unconditionally for every odd t with 3 < t ≤ 200.

The Frobenius witnesses are checked by `norm_num`. The axioms are propext, Classical.choice and
Quot.sound.

The 10^10 computation is not formalised; its certificate is the two independent programs.

## 8. Prior work and novelty

- The Frobenius count k(C_p ⋊ C_n) = n + (p−1)/n and the product rule are classical.
- The reduction of 20.51 to prime t, the verification to 10^10, the norm-form family with
  Iwaniec's theorem, the density bound, and the conditional Lean theorem are not in the
  literature we found. See `STATUS_CHECK.md`.
- None of this is deep. A group theorist would find the reduction and the Frobenius family
  quickly, so the main new content is the large-scale verification and the clean statement of
  what remains (Theorem 6).

## Audit corrections (2026-11-29, see audit/AUDIT.md)
- **All mathematical claims CONFIRMED:** reduction, formulas, the full 1e10 re-run (independent code; histograms and lists match exactly), the Iwaniec application (hypotheses checked against the 1974 scan; only t needs to be prime), the density bound 0.9349764 (also via Dusart), and Lean.
- **Novelty corrected:**
  - Buckley–MacHale (Irish Math. Soc. Bull. 71, 2013, pp. 17–18) already give k = p + (q−1)/p, pose Problem 7 (every odd n > 3 equals p + (q−1)/p with primes p | q−1), and report a computer check to 10^7 (van den Bosch).
  - The direct-product reduction (with 9 from C_19 ⋊ C_3) was posted in Lean by "Left to Solve" (github lefttosolve2/open-math-agents, R1, 2026-11-27); R2 (2026-11-29) allows composite n.
  - **New here:** verification to 10^10 (1000× beyond 10^7), infinitely many prime t via Iwaniec (Thm 4), and the lower density ≥ 0.93497.
- **Wording fix:** in §4, "every t = F(u,v)" should read "every ODD t = F(u,v)" (F(1,0) = 8 is even). Theorem 4 is unaffected.
