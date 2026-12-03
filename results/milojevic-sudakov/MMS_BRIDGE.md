# MMS bridge: Fan–Chen and the Milojević–Sudakov conjecture (2026-12-02/03)

**Bottom line.**
1. **p ≤ 1/4 is solved, conditional on Fan–Chen.** If Fan–Chen (arXiv:2611.41040) is correct, then (0, 1/4] ⊂ G, so Conjecture 1 holds for every p ≤ 1/4.
   - This corollary is **not ours**. Milojević–Sudakov state "MMS ⇒ p ≤ 1/4" (arXiv:2606.30287, p. 2), and Fan–Chen state it as unconditional (their Cor. 5.2 and the paragraph after it).
   - We only record a short derivation, and note that it needs Fan–Chen only for k ≥ 8. That part of their proof is independent of Hartke–Stolee's CPLEX runs.
2. **The proposed extension to the "restricted class" does not work as posed.**
   - The class y ≥ 0, Σy = 1 (x_j ≥ −1/n) is *projectively the whole* MMS class. So "restricted MMS(n,k)" is just MMS(n,k).
   - MMS(n,k) is **false** at n = 3k+2 for every k ≥ 10. More generally it is false for 3k < n < N_k ≈ 3.1479k.
   - So c = 2 is impossible, and pointwise MMS can never give good values above 1/α ≈ 0.3177.
3. **The correct restricted statement already exists**: Milojević–Sudakov's Conjecture 3 (O(1) nonnegative entries, all negative entries equal).
   - We located where Fan–Chen's proof uses n ≥ 4k.
   - In a k → ∞ feasibility study, **Fan–Chen's architecture cannot reach 1/3**:
     - it stalls at n/k ≈ 3.80 (≈ 3.65 with a Berry–Esseen input, and ≈ 3.45 even with an ideal counting gate);
     - and it stalls there only conditionally on an unproved gate lemma.
   - **No proof of the full conjecture was obtained. Nothing here needs an audit flag.**
4. **Computations.**
   - Exact Hartke–Stolee-style verification of MMS(n,8) for n = 26..31 is out of reach: HS needed 2.5–19 CPU-days per case already at k = 7.
   - Done instead:
     - exact exhaustive search over all ≤3-valued vectors (k = 8: n = 26..31; k = 9: n = 29..35): no counterexample;
     - randomized 4–5-valued search: no counterexample;
     - positive control: MMS(31,10) and MMS(32,10) are refuted.
   - Fan–Chen spot checks: ~15.5k exact random tests of their general lemmas found no violations, and all of their computer-checked algebraic claims re-verify.

Scripts: `scripts/mms_bridge/`. Fan–Chen source: `dl/fanchen/` (PDF and TeX).

---

## 1. What is now known for p ≤ 1/4

**Corollary (conditional on Fan–Chen, Thm 1.1, for k ≥ 8).** (0, 1/4] ⊂ G.

*Proof.*
- **Colouring criterion** (First Proof 3A, Prop. 1; equivalently MS Claims 5–6): MMS(n,k) implies k/n ∈ G.
  - Colour [m] uniformly with n colours and take a uniform k-set S of colours. Then v_i = 1[c(i) ∈ S] are i.i.d. Bern(k/n).
  - For every colouring, MMS applied to x_j = y_j − 1/n gives P_S[y(S) ≥ k/n] ≥ k/n.
- **Choice of (n,k).** Fix p ∈ (0, 1/4]. For integers k ≥ 8 put n_k = ⌈k/p⌉. Then:
  - n_k ≥ k/p ≥ 4k, so Fan–Chen give MMS(n_k, k) and hence q_k := k/n_k ∈ G;
  - q_k ≤ p and q_k ≥ k/(k/p + 1) → p.
- **Conclusion.**
  - If q_k = p for some k, we are done.
  - Otherwise some subsequence increases strictly to p, and the left-limit lemma gives p ∈ G. (The lemma is MS's limiting argument; it is `holds_of_approx` in our Lean file.) ∎

**Remarks.**
- **Attribution.** The statement is MS's conditional corollary ("if MMS is true, then Conjecture 1 holds for all p ≤ 1/4"). Fan–Chen claim it outright via a stability version (Cor. 5.2). Our contribution is nil beyond the bookkeeping below.
- **Only k ≥ 8 is needed.** For k ≥ 8, Fan–Chen's proof of Thm 1.1 uses only the following:
  - their spectral and moment lemmas;
  - Lemma 2.2 (the 7/8 bound at N = 3k+1);
  - the Appendix bound g(N,k) > (41/54)·C(N−1,k−1) for 3k+2 ≤ N < 4k;
  - the divisible case;
  - the Manickam–Miklós reduction n → n−k.

  It does **not** use Hartke–Stolee's CPLEX computations; those enter only for k ∈ {4,5,6,7}. So the corollary inherits no floating-point caveat.
- **Effect on our paper.**
  - All 21 + 23 Table-1 values ≤ 1/4 become redundant.
  - The known good set in (1/4, 1/3] is now finite: 1/3, 2/7 (3A), and the Table-1 values above 1/4. These are 5/19, 4/15, 3/11, 5/18, 5/17 (exact), and 7/27, 6/23, 7/26, 7/25, 7/24, 3/10, 7/23 (via HS k = 6, 7).
  - Theorem 4(b) now reads: Conjecture 1 ⇔ G ∩ (1/4, 1/3] is dense from the left in (1/4, 1/3].

## 2. Assessment of Fan–Chen (arXiv:2611.41040, posted 30 Nov 2026)

**Claims.**
- Thm 1.1: MMS for all n ≥ 4k, with uniqueness of the extremal family (G = S_1).
- Thm 1.2: |G Δ S_1| ≤ C(|G| − C(n−1,k−1)) for an absolute constant C.
- Applications: perfect fractional matchings, and P(Y ≥ 0) ≥ p for p ≤ 1/4.

**Architecture.** The hard range is 4k < n < 5k. The other cases follow from n = 4k (divisible) and the Manickam–Miklós induction n → n−k. In the hard range, write:
- b = number of negative sets in the star S_1;
- c = number of nonnegative sets outside S_1.

Assume b > 0 and c ≤ b, and derive a contradiction:

1. **Counting gate (§2).**
   - Each negative star member {1} ∪ B has a complement of positive weight. That complement contains ≥ g(n−k, k) nonnegative k-sets. This gives the pair count b·g(n−k,k) ≤ c·C(n−k−1,k−1).
   - Maximality of x_1 adds that every k-set containing B is negative.
   - A spectral bound in the Johnson scheme then gives Prop 2.1: the "count-linear" inequality, with K = UP, ω-shift, Kneser eigenvalues (−1)^j q_j, and U*U eigenvalues (1−j/k)(1−j/m).
   - The gate needs g(N,k) > (41/54)·star for N = n−k ∈ (3k, 4k) (Prop 2.3). Sources:
     - Lemma 2.2 (7/8 bound at N = 3k+1, a symmetric three-block partition argument);
     - HS for k ≤ 7;
     - the Appendix for k ≥ 8.
   - Result (Lemma 2.4): β̂ = (n−1)β/k > 16/9 + 1/k.
2. **Moment machinery (§3).** Normalize: Σx = 0, no zero k-sums, E F₊ = λ. Then:
   - First-moment exchange (Lemma 3.1): x_1·β̂ ≤ 1, and a bound on E(Y − s)₊.
   - Second-moment exchange bounds on d₊ (Lemma 3.2: a lower bound via exchanging into positive sets, an upper bound via an exchange identity).
   - A disjoint-set spectral bound on w = d₊/d (Prop 3.3).
   - An exact fourth-moment formula (Lemma 3.4).
   - Hölder: d₋ − s ≤ (EY⁴/λ)^{1/3}·(E(Y−s)₊)^{2/3}.
   - Lemma A.2, a two-variable rational inequality "verified by exact computer calculation", closes the contradiction (Prop 3.5).
3. **Assembly.** Thm 1.1 follows; Thm 1.2 by a compactness and limiting argument; Cor. 5.2 by n → ∞ with k = ⌊pn⌋ (Csóka-style).

**What we checked** (scripts in `scripts/mms_bridge/`).
- **By hand, line by line:**
  - Prop 2.1, all steps: operator factorisation K = UP; eigenvalues; ‖U‖₀; the choice of ω; the Cauchy–Schwarz step; the identity γ = (c/b)rβ; the final AM–GM to (1+r)[1+4r+(8−9r)β]/8; and eq. (2.4).
  - Lemma 2.2 and eq. (2.5).
  - Lemma 2.4.
  - The derivation of (3.12) from Lemma 3.2.
  - The Appendix proof of Prop 2.3, including Kd² ≤ 3d − 3, d₊³ ≥ 3d₊ − 2, the d₋ bound and the J(x_1) inequality.
  - The small-k equality case.
  - The limit argument in Cor. 5.2 (b ≤ liminf b_n and limsup c_n ≤ c are correct).
- **Exactly, with sympy (`fc_exact_checks.py`).** All pass:
  - the four Appendix numerators (tQ/2 − P, 4/9(1 − t/2) − P, J(1/2), J(7/10) in x = k − 8) have degrees 2, 3, 3, 3 with coefficients of one sign, and the quotients are positive;
  - x_1 ≤ 1/κ ≤ 0.6923 < 7/10;
  - q(4/9) > 0 on r ∈ [1/3, 1/2] (margin 1/729 at r = 1/3, tight but positive);
  - the Lemma 2.4 algebra for n ≥ 4k+2;
  - the inequality in (2.5);
  - B_k = 112/165, 349/525, 167/255, the θ values, and all strict inequalities in the k = 4, 5, 6 equality cases (exact rationals).
- **Lemma A.2 (`fc_Fva.py`).**
  - Dense grid plus 1-D minimisation: F(v,a) > 0 on the stated region, with minimum ≈ 6.1·10⁻⁴.
  - The minimum is attained at the endpoint a = 9/(16+9v) = 1/κ. There 1 − κa = 0 and positivity is immediate.
  - The H₀ step (4 ≤ 4v + 79v² + 21v³ is impossible for v ≤ 1/7) holds.
  - This is numerical, not a proof. The paper's "exact computer calculation" is not supplied as code.
- **Random tests (`fc_lemma_tests.py`).** About 15,500 random normalized vectors with N ≤ 16, from six distributions including sparse, two-valued and Cauchy, all enumerated exactly. No violations of any of:
  - E F² = λd;
  - |x_j| ≤ 1;
  - (3.3) and (3.4);
  - (3.5) for several h;
  - (3.6) for several H;
  - (3.9) and the ≥ k/[2(N−1)] count;
  - the fourth-moment formula, EY⁴ ≤ λ(Kd² − d₊³), and d ≤ 4K;
  - (3.11);
  - for n ≥ 4k, both (2.1) and (2.3), with g replaced by the true minimum over the complements actually used.

**Assessment.**
- No gap found in what we checked. The argument is coherent, the spectral and moment inequalities are true on every test vector, and every explicit computer claim re-verifies.
- **Not verified by us:**
  - the T-monotonicity claims inside Lemma A.2's proof (derivative signs);
  - a fully rigorous (interval or exact) proof of F(v,a) > 0;
  - the stability compactness argument in detail;
  - the cited inputs (divisible case, EKR/Hilton–Milner, Chowdhury for k ≤ 3).
- **Caveats.**
  - Thm 1.1 for k ∈ {6,7} (and the uniqueness cases (17,4), (21,5), (25,6)) rests on HS's floating-point CPLEX runs.
  - The paper is two days old, not refereed, and AI-assisted (ChatGPT; their statement).
  - **Status: plausible, not independently confirmed.**

## 3. Extending to 3k + c ≤ n < 4k: obstacles

### 3.1 The "restricted class" x_j ≥ −1/n is the full class
- If Σx = 0, then y = 1/n + t·x satisfies y ≥ 0 and Σy = 1 for all small t > 0.
- y(S) ≥ k/n ⇔ x(S) ≥ 0, so the counts of nonnegative k-sums agree. Hence restricted-MMS(n,k) ⇔ MMS(n,k).
- In particular, the usual counterexample family *is* in the class. MS / Bier–Manickam take y = 1/(n−3) on n−3 coordinates and y = 0 on the other 3 coordinates. For n > 3k it has exactly C(n−3,k) nonnegative k-sums. In colouring terms this is the injective colouring of n−3 equal weights.
- **The premise "the restricted class excludes the usual counterexamples below 4k" is false.**

### 3.2 c = 2 fails for large k; pointwise MMS caps out at 1/α ≈ 0.3177
- Let N_k be the least N > 3k with C(N−3,k) ≥ C(N−1,k−1). This is HS's Conjecture 2: f(k) = N_k.
- Exact values (`nk_table.py`):

  | k | 4–9 | 10 | 20 | 50 | 100 | 400 |
  |---|---|---|---|---|---|---|
  | N_k − 3k | 2 | 3 | 4 | 8 | 16 | 60 |

  N_k/k → α ≈ 3.14790, the root of (α−1)³ = α².
- So **MMS(3k+2, k) is false for every k ≥ 10**. Example: C(29,10) = 20,030,010 < C(31,9) = 20,160,075 at (n,k) = (32,10).
- Even if HS Conjecture 2 holds (f(k) = N_k), the colouring criterion plus closure yields only (0, 1/α] ⊂ G. The window (1/α, 1/3) ≈ (0.3177, 0.3333) is unreachable by *any* pointwise-MMS input.

### 3.3 The right restricted statement
- **"Averaged MMS" is not easier.** Averaged over colourings, P_S[y(S) ≥ k/n] equals P[Σ w_i v_i ≥ k/n] exactly. So "averaged MMS at (n,k) for all w" *is* Conjecture 1 at p = k/n, not a finite statement.
- **First Proof 3A's remark at (10,3).** Pointwise MMS(10,3) fails, which is why 3A said 3/10 needs averaged information. 3/10 is in fact recovered pointwise via MMS(20,6), because the ratio 1/3.33 lies below 1/α.
- **The genuinely restricted pointwise class is MS's Conjecture 3:** n ≥ (3+ε)k with k large; at most C of the x_i are nonnegative; all negative x_i are equal. In y-language: the y with at most C nonzero coordinates, n → ∞.
  - MS Thm 4: Conjecture 3 for n ≥ ck implies Conjecture 1 for p < 1/c.
  - This class excludes the 3-negatives family, which needs n−3 positive entries.
- **A side observation on colourings** (simple to check; 3A treats only the uniform case).
  - Any colour space (Ω, π) and random set S with π(S) = p almost surely makes v_i = 1[c(i) ∈ S] i.i.d. Bern(p). Given S, each v_i is Bern(π(S)) independently.
  - So "weighted-design MMS" (for all y ∈ Δ(Ω): P_S[y(S) ≥ p] ≥ p, which forces P(j ∈ S) = p for every j) also certifies p ∈ G.
  - Any *uniform-block-size* design still fails above 1/α: averaging over 3-sets Z, P[S ∩ Z = ∅] averages to ≈ (1−p)³.
  - Non-uniform π is unexplored.

### 3.4 Where Fan–Chen use n ≥ 4k, and what survives at T = n/k ∈ (3,4)
Uses of n ≥ 4k (or p ≤ 1/4):
- **(a) Prop 2.1.** Needs m = n−k ≥ 3k (for q₂ ≤ r² and ‖U‖₀ ≤ 1 − 2/m) and r ≤ 1/3. As k → ∞ the same formula holds for any r < 1/2 (q_j → r^j, ‖U‖₀ → 1). This use is harmless asymptotically.
- **(b) The gate input.** For n ∈ (3k, 4k), the complement has N = n−k ∈ (2k, 3k).
  - There, general MMS fails badly: the 2-negatives family gives G = (τ−1)²/τ, and the 3-positives family gives G = 3/τ − 2/τ², with τ = N/k.
  - The only proven bound is Prop 3.3: G ≥ ≈ 1/2.
  - Lemma 2.2 (7/8) is specific to N = 3k+1 and does not transfer.
- **(c) Prop 3.5 and Lemma A.2.** They use p ≤ 1/4 (sign of the (1−t) coefficient; this survives for p ≤ 1/3), θ ∈ [7/48, 3/16] so K ≤ 9/16, r > 1/4 for w ≥ 2/5, and T ∈ [4+v, 5] throughout Lemma A.2.

**Asymptotic feasibility study** (`fc_feasibility.py`, `fc_threshold.py`, `fc_be.py`; v = 1/k → 0, t = 1, grid evidence, not proofs).
- We encoded Fan–Chen's inequalities (3.12), (3.10)/(3.11), (3.9), Hölder (3.15) with K = max(3θ, 1−3θ), and Lemma 3.4, as constraints on (x_1 = a, d₊, d₋), with β̂ ≥ κ.
- Let κ_need(T) be the least κ making the system infeasible. Let κ_avail(T, G) be the β̂ that the count-linear gate (before AM–GM) yields from a gate value G.
- Sanity check: at T = 4, κ_need = 1.68 < 16/9 and κ_avail(4, 41/54) = 1.78, consistent with Fan–Chen.

Findings:
1. **The small-x_1 hole.**
   - With a ≤ r = 1/(T−1), inequalities (3.10)+(3.12) force w(1−r) ≤ 1/T, while (3.9) forces w ≥ w_lo(T).
   - These conflict only if T > **T_W = 2 + 2cos(π/7) ≈ 3.8019**, the root of T³ − 7T² + 14T − 7.
   - Numerically, for T ≤ 3.78 the system is feasible for every κ up to the grid's upper limit of 4. The hole cannot be closed by any counting input.
   - Not an artefact: the 3-negatives vector satisfies every Fan–Chen inequality with b > 0 and c < b for T ∈ (3, α). Its normalized x_1 → 0 and β̂ → T(1 − (1−1/T)³) ≈ 2.12–2.15. So any extension below α must put structure into the *moment* inequalities, not only into the gate.
2. **For T ∈ [3.80, 4) the architecture closes (asymptotically) if the gate holds.** Specifically it needs g(N,k) ≥ G_need·C(N−1,k−1) at τ = T−1 ∈ (2.8, 3):

   | T | 3.80 | 3.85 | 3.90 | 3.95 | 4.00 |
   |---|---|---|---|---|---|
   | G_need | 0.782 | 0.770 | 0.760 | 0.749 | 0.738 |
   | conjectured extremal 3/τ − 2/τ² | 0.816 | 0.806 | 0.797 | 0.787 | 0.778 |

   The margin is ≈ 0.035–0.04. A gate lemma "g(N,k) ≥ (3/τ − 2/τ² − δ)·star for N/k ∈ [2.8, 3]" (unproved) would therefore plausibly give MMS for n ≥ 3.81k (k large). That means Conjecture 1 on (0, 0.262], a thin gain over 1/4.
3. **With sparsity (MS Conjecture 3 / Bernoulli limit).**
   - Normalized x_1 = a ≥ 2√(p(1−p))·w_1/‖w‖₂. Berry–Esseen (constant 0.56) then excludes a < a_BE(T) ≈ 0.24–0.27, because otherwise P[F > 0] > p.
   - Adding this constraint:
     - with the conjectured sparse gate G = 3ρ − 2ρ² (ρ = 1/(T−1); tight for w = (1/3,1/3,1/3)), the scheme closes for T ≳ 3.65 (fails at 3.6, closes at 3.7);
     - even with the ideal gate G = 1, it fails for T ≲ 3.45, because κ_need rises steeply (2.48 at T = 3.4, 3.56 at T = 3.05) while κ_avail ≤ T.
   - So **Fan–Chen's method, even fed by sparsity and a perfect counting gate, cannot approach T = 3, i.e. p = 1/3.**

**Status: obstacle, not a proof.**
- What is needed near T → 3: new moment inequalities that see the "few positives, equal negatives" structure. Examples: anti-concentration beyond Berry–Esseen in the middle regime, or exchange identities restricted to the sparse class.
- A gate lemma at ratio (2,3) is needed as well.
- The p-range achievable by Fan–Chen-type arguments looks like (0, ≈0.27] at best.

## 4. Computations

| item | script / output | result |
|---|---|---|
| N_k table, k ≤ 400 | `nk_table.py` | N_k = 3k+2 for 4 ≤ k ≤ 9; > 3k+2 from k = 10; N_k/k → α = 3.14790 |
| exact min over all ≤3-valued vectors (Fractions; every cell of the 1-parameter arrangement) | `three_valued.py` → `tv8.txt`, `tv9.txt`, `tv10.txt` | k = 8, n = 26..31 and k = 9, n = 29..35: minimum = C(n−1,k−1), attained by the star. k = 10: counterexamples at n = 31 (ratio 0.917) and n = 32 (ratio 0.9936); OK at n = 33 |
| randomized 4–5-valued local search | `multi_valued_search.py` → `mv*.txt` | ~33M evaluations, (8,26), (8,27), (9,29): no count below star |
| Fan–Chen general lemmas, random exact tests | `fc_lemma_tests.py` | ~15.5k vectors, no violation |
| Fan–Chen computer claims | `fc_exact_checks.py`, `fc_Fva.py` | all reproduce (§2) |
| Fan–Chen extension feasibility | `fc_feasibility.py`, `fc_threshold.py`, `fc_be.py` | §3.4 |

**Not done: exact verification of MMS(n,8) for n = 26..31 (and k = 9).**
- Why it is out of reach:
  - This is the only exact route, since the restricted class equals the full class.
  - HS's branch-and-cut needed 2.5–19 CPU-days *per n* at k = 7 (CPLEX plus stochastic propagation).
  - k = 8 has ≈ 5× more k-sets (C(31,8) ≈ 7.9M versus C(29,7) ≈ 1.6M) and a deeper shift poset. Weeks to months on 3 threads is a realistic estimate.
- Implementation requirements: it would need a C/C++ implementation with HiGHS and a rational dual re-check.
- Payoff if done:
  - from k = 8: 4/13 = 8/26 ≈ 0.3077 (above 7/23), plus 8/27, 8/29, 8/31;
  - from k = 9: 9/29 ≈ 0.3103, 9/31, 9/32, 9/34, 9/35;
  - all are still below 1/α, so this does not change the asymptotic picture.
- The structured searches above are evidence, consistent with HS Conjecture 2 (f(8) = 26, f(9) = 29), and not proofs.
