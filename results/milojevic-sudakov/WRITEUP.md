# Milojević–Sudakov: P[Σ wᵢvᵢ ≥ p] ≥ p for p ≤ 1/3

**Source:** A. Milojević and B. Sudakov, *On the probability a weighted Bernoulli sum exceeds its mean*, arXiv:2606.30287 (29 Jun 2026). The same question was Problem 3 of First Proof batch 2 (arXiv:2606.18119).

**Conjecture 1.** Let w₁,…,w_m > 0 with Σwᵢ = 1, and let vᵢ be i.i.d. Bernoulli(p). Then for every 0 ≤ p ≤ 1/3,

  α_w(p) := P[Σ wᵢvᵢ ≥ p] ≥ p.

Write α(p) = inf_w α_w(p). The single weight w = (1) shows α(p) ≤ p, and G denotes the set of *good* p, those with α(p) = p.

**Known before this note.** See STATUS_CHECK.md.
- 1/n ∈ G: Alon–Emek–Feldman–Tennenholtz (AEFT).
- (0, 10⁻⁴⁶] ⊂ G: MS, using Pokrovskiy's linear MMS bound.
- 2/n ∈ G for n ≥ 6: ProofCouncil, in the First Proof report.
- Conjecture 1 fails on (1/3, 1) \ {1/2}: MS Prop. 7.

**Status: still open. This note gives structural reductions, new good parameters, and a computer-assisted proof for m ≤ 9.**

---

## 1. Multiplicativity and a reduction to (1/6, 1/3]

**Theorem 1 (thinning).** If q, r ∈ G, then qr ∈ G. More generally α(qr) ≥ α(q)·α(r), so β(p) := α(p)/p is supermultiplicative. The same holds with the number of weights bounded by m.

*Proof.* Let u ~ Bern(q)^m and u' ~ Bern(r)^m be independent. Then vᵢ := uᵢu'ᵢ are i.i.d. Bern(qr).
- Condition on u'. Let R = supp u' and W' = w(R).
- On the event {W' ≥ r}, apply Conjecture 1 at q to the positive weights (wᵢ/W')_{i∈R}. This gives P[Σ_{i∈R} wᵢuᵢ ≥ qW' | u'] ≥ q, and qW' ≥ qr.
- Hence P[w·v ≥ qr] ≥ q·P[W' ≥ r] ≥ q·r, using Conjecture 1 at r. ∎

As a finite identity, the coupling is the thinning formula

  Σ_{S⊆U} f(S)(qr)^{|S|}(1−qr)^{|U∖S|} = Σ_{T⊆U} r^{|T|}(1−r)^{|U∖T|} Σ_{S⊆T} f(S) q^{|S|}(1−q)^{|T∖S|}.

**Lemma 2.** 1/2 ∈ G. For S ⊆ U, w(S) + w(U∖S) = 1, so at least one of S and U∖S is good; then sum over the complementation involution. (MS note this exception; we give a proof.)

**Lemma 3 (left limits).** If there are qₙ ∈ G with qₙ ↑ p, then p ∈ G.
- Use monotonicity in the Bernoulli parameter for up-sets.
- For fixed w, the events {w·v ≥ qₙ} and {w·v ≥ p} coincide once qₙ exceeds every subset sum that is below p.
- In Lean we prove this monotonicity by thinning again, not by a coupling argument.

**Theorem 4 (reduction).**
- (a) Conjecture 1 on (1/6, 1/3] implies Conjecture 1 on [0, 1/3]. For p ≤ 1/6, write p = 2⁻ᵏ·r with r ∈ (1/6, 1/3] and apply Theorem 1 with Lemma 2.
- (b) More strongly, Conjecture 1 is equivalent to: **G ∩ (1/6, 1/3] is dense (from the left) in (1/6, 1/3]**.
- (c) inf_{(0,1/3]} α(p)/p = inf_{(1/6,1/3]} α(p)/p. So any bound α(p) ≥ c·p proved on (1/6, 1/3] holds on all of (0, 1/3].
- The window (1/6, 1/3] cannot be shrunk by this method. A point of (1/6, 1/3] is a product of two good parameters below 1 only if it is 1/4 = (1/2)(1/2), because G ∩ (1/3, 1) = {1/2}.

**Lean.** `formal/Formal/MilojevicSudakov/Product.lean` contains the finite-sum forms of Theorem 1 (`holds_mul`), Lemma 2 (`holds_half`), Lemma 3 (`holds_of_approx`, including the monotonicity `bmeas_mono_p`) and Theorems 4(a)/(b) (`holds_of_sixth_third`, `holds_of_dense`).
- `Holds p` is Conjecture 1 at p for all finite positive weight vectors, indexed by finite subsets of ℕ.
- The file has no sorry and no native_decide. Its axioms are propext, Classical.choice and Quot.sound.
- Checked with `lake env lean`.

## 2. New good parameters from the solved cases of MMS

Full MMS(n,k) implies k/n ∈ G with no t-scaling:
- Colour [m] uniformly with n colours, and pick a uniform k-set S of colours. Then vᵢ = 1[c(i) ∈ S] is i.i.d. Bern(k/n).
- For every colouring, MMS applied to x_j = y_j − 1/n, where y_j is the weight of colour class j, gives P_S[y(S) ≥ k/n] ≥ C(n−1,k−1)/C(n,k) = k/n.

MMS is proved for all n ≥ f(k) with f(3) = 11 (Chowdhury; Marino–Chiaselotti) and f(4), f(5), f(6), f(7) = 14, 17, 20, 23 (Hartke–Stolee, Eur. J. Combin. 2014). Hence:

**Corollary 5.** k/n ∈ G whenever 3 ≤ k ≤ 7 and n ≥ f(k). The same holds for all finite products of such numbers with each other, with 1/n, with 2/n (n ≥ 6) and with 1/2.
- Examples: 3/11, 2/7 = 4/14, 5/17, 3/10 = 6/20 and 7/23 ≈ 0.3043.
- These lie well inside (1/4, 1/3], beyond MS's conditional "p ≤ 1/4 under MMS".
- MS cite only Pokrovskiy (p ≤ 10⁻⁴⁶). The First Proof report lists only 1/n and 2/n.

This is a cheap observation, but these values do not appear to be recorded anywhere. By Theorem 4(b), the open problem is exactly to make the good set dense in (1/6, 1/3]. That needs MMS-type information with k → ∞ at ratios n/k ∈ [3, 6); only n ≥ 10⁴⁶k is known.

## 3. Computer-assisted proof for m ≤ 9 weights, all p ∈ (0, 1/3]

**Theorem 6.** Conjecture 1 holds for every weight vector with at most 9 nonzero entries, and every p ∈ [0, 1/3].

*Method.* Exact branch and bound on regions of (w, p)-space.

Setup:
- WLOG w₀ ≥ … ≥ w₈ ≥ 0, since zero entries allow fewer weights.
- WLOG w₀ < p, since otherwise P ≥ P[v₀ = 1] = p.

Branching:
- Each branch decides one subset S: either w(S) ≥ p ("in") or w(S) ≤ p ("out").
- In-decisions propagate to every T that dominates S. Here T dominates S if w(T) ≥ w(S) for all sorted w, which is checked by comparing prefix counts.
- The true family F = {S : w(S) ≥ p} therefore contains the closure of the in-sets.

Each leaf is closed by one of three exact certificates:
- `inf`: a rational Farkas certificate shows the region is empty.
- `third`: a dual certificate shows p ≥ 1/3 on the region, so p = 1/3 ∈ G (AEFT).
- `poly`: certified dual bounds p ∈ [a, b], plus an exact Sturm-sequence check that μ_p(closure of the in-sets) − p ≥ 0 on [a, b].

Dual bounds are exact. Floating HiGHS duals are rationalised and the residual is absorbed through the box 0 ≤ x ≤ 1, so the bounds are valid for any rational multipliers.

| m | branch nodes | inf | third | poly |
|---|---|---|---|---|
| 4 | 6 | 3 | 3 | 1 |
| 5 | 8 | 2 | 4 | 3 |
| 6 | 20 | 3 | 11 | 7 |
| 7 | 134 | 53 | 61 | 21 |
| 8 | 324 | 51 | 176 | 98 |
| 9 | 2905 | 802 | 1502 | 602 |

**Checking.**
- `scripts/gen_cert.py m certs/m{m}.json` builds the tree, using HiGHS only as a guide.
- `scripts/check_cert.py certs/*.json` is an independent checker. It does not import the generator's helpers. It uses its own prefix-count dominance test, its own LP-bound arithmetic in `fractions`, and sympy exact root counting.
- All six certificates pass; m = 8 and 9 together take about 10 s.
- Sanity checks:
  - Tampered certificates are rejected.
  - Raising the p-range to 0.4 makes the same search find the known counterexample (w = (1/3,1/3,1/3), p ∈ (1/3, 0.4)).

A float-only run for m = 10 (388,843 nodes, about 28 min, not certified) also found no violation.

## 4. Numerical picture

- With all wᵢ < p, the infimum of α_w(p) is still p. It is approached by one weight a ↑ p plus a diffuse remainder.
- Write T' for the remainder renormalised to total weight 1. Then the margin is (1−p)·P[T' ≥ p/(1−a)] − p·P[T' < (p−a)/(1−a)].
- So there is no slack to exploit in general; the difficulty is a tail-comparison inequality for the remainder.
- Among configurations bounded away from that boundary, the tightest seen is n weights just below p = 1/n⁺:
  - n = 4 gives P[Bin(4,1/4) ≥ 2] = 67/256 against 1/4.
  - n = 3 is exactly the MS counterexample above 1/3.
- `scripts/explore*.py` contain these searches.

**Equivalent reformulation.** Peel off the largest weight a < p. Let Y be the rest renormalised, so its maximum weight is at most a/(1−a). Then Conjecture 1 ⇔

  (1−p)·P_p[Y ≥ p/(1−a)] ≥ p·P_{1−p}[Y > (1−p)/(1−a)].

This compares the relative upper tails of Bern(p)- and Bern(1−p)-weighted sums. It fails for p ∈ (1/3, 1/2) (Y = (1/2, 1/2)) and is the natural target for a full proof.

## 5. What was not achieved

- No proof for unbounded m on any interval of p beyond what MMS gives.
- No counterexample.
- Making the good set dense in (1/6, 1/3] is the whole problem (Theorem 4b). The MS authors expect this to be about as hard as MMS.

## Files
- `STATUS_CHECK.md` — literature and race check (2026-11-29).
- `scripts/common.py`, `scripts/gen_cert.py` — certificate generator.
- `scripts/check_cert.py` — independent checker.
- `certs/m4..m9.json` — certificates.
- `scripts/dfs_float.py`, `scripts/explore*.py` — exploration.
- `formal/Formal/MilojevicSudakov/Product.lean` — Lean proofs of Theorems 1 and 4 and Lemmas 2 and 3.

**Novelty caveats for the audit.**
- Theorem 1 is elementary. It is not in MS or the First Proof report, but the AEFT paper's full text was not checked.
- Corollary 5 is an immediate combination of MS's observation with the known values of f(k).
- Theorem 6 is a finite computation.

## Audit corrections (2026-11-30, see audit/AUDIT.md)
- **Maths CONFIRMED.** Theorems 1 and 4, Lemmas 2 and 3, Theorem 6 (m ≤ 9; also independently re-proved for m ≤ 7 by the auditor's own exact checker), and Lean.
- **NOT NEW:**
  - Theorem 1 (product closure) and the reduction to [1/6, 1/3] are in First Proof batch-2 Submission 3A (ProofCouncil, Proposition 2 and Corollary). Its reviewers called the closure "a nice observation not readily available in the literature".
  - Lemma 3 is MS's own limit argument.
- **What remains ours:**
  - the quantitative supermultiplicativity of the worst-case probability (not written down elsewhere);
  - Corollary 5: good values k/n from proven small-k MMS cases (Chowdhury f(3) = 11; Hartke–Stolee f(4..7)). Caveat: k ≥ 6, i.e. 3/10 and 7/23, rests on Hartke–Stolee's floating-point CPLEX runs;
  - Theorem 6 for m = 8, 9. Barritz (Zenodo 23779015, Oct 2026; AI-assisted, candidate status) did m ≤ 7.
- **Lean covers less than the earlier wording said:** only that G is closed under products, not the quantitative α(qr) ≥ α(q)α(r) nor Theorem 4(c).
- **Checker fix:** poly_ok now adds a midpoint test for the zero-at-both-endpoints case. All certificates m4–m9 still pass.

## Round 2 (2026-12-02)

### (1) m = 10 certified
- New parallel generator `scripts/gen_cert_par.py`, which writes the same certificate format.
  - Branching order "C" (by size, then reverse index sum) halves the tree: m = 9 has 2941 nodes instead of 5811.
  - The generator's `nonneg_on` in `common.py` now has the same midpoint patch as the checker.
- **m = 10:** 97,837 branch nodes, 89,726 poly leaves, 7,432 p = 1/3 leaves and 680 empty leaves (195,675 nodes in total, 24 MB). Generation took 35 min on one core.
  - The independent checker `scripts/check_cert.py` (patched `poly_ok` with the midpoint test) verifies it: see `certs/check_m10_log.txt`.
- m = 4..9 were regenerated with the new order (`certs/v2/`), and both the v1 and v2 certificates pass the patched checker.
- **Theorem 6 now covers ≤ 10 weights.**
- m = 11 is not attempted. Extrapolating the tree growth (×66 from m = 9 to m = 10) gives roughly 40 core-hours in Python.

### (2) New good parameters / intervals
- **Theorem 5 (MMS values) in full.** The known good set in (1/6, 1/3] is now exactly a finite list:
  - 1/3, 1/4, 1/5;
  - 2/7, 2/9, 2/11 (First Proof 3A);
  - **44 new values** k/n with 3 ≤ k ≤ 7 and n ≥ f(k), listed in `paper/main.tex`, Table 1.
- 21 of the 44 have a representation with k ≤ 5, so they rest only on exact proofs (Chowdhury f(3) = 11; Hartke–Stolee exact GLPK runs for k = 4, 5). The other 23, including 3/10 and 7/23, need k ∈ {6, 7}, which rests on Hartke–Stolee's floating-point CPLEX runs.
- Products of two values ≤ 1/3 are ≤ 1/9, so no product lands in (1/6, 1/3] except 1/4.
- **3/10 is good** (3/10 = 6/20 and MMS(20,6) holds). First Proof 3A had explicitly flagged 3/10 as needing "genuinely averaged information", because pointwise MMS(10,3) fails.
- **Intervals near 1/3: not achievable by local arguments.** By the pivot-plus-dust example (3A), inf{F_w(p) − p : all wᵢ < p} = 0 for every p ∈ (0, 1/3]. So no slack exists at any good point, and continuity or perturbation cannot produce an interval.
- By density ⇔ conjecture, intervals need MMS-type information for unboundedly many k at ratios n/k ∈ [3, 6). Exact MMS(n,8) verification (C(26,8) ≈ 1.6M k-sets) was judged out of reach for this round.

### (3) Audit caveats addressed
- Prior work is credited throughout: First Proof Submission 3A (colouring criterion, 2/b, product closure, closedness, reduction to [1/6, 1/3], pivot form, pivot-dust sharpness, ≤ 5-coordinate enumeration) and Barritz (m ≤ 7, surplus 3/256).
- The HS CPLEX caveat is stated. f(3) = 11 is credited to Chowdhury.
- Checker gap: patched in both the checker and the generator.
- **Lean extended:** `holdsWith_mul` (quantitative α(qr) ≥ α(q)α(r)) and `ratio_of_sixth_third` (Theorem 4(c): a bound α ≥ c·p on (1/6, 1/3] propagates to (0, 1/3]).
  - Axioms are standard only.
  - Still not in Lean: the bounded-m version, Theorem 5 and Theorem 6.

### Paper
`paper/main.tex` (amsart) with `paper/refs.bib`, compiled to `paper/main.pdf` (pdflatex + bibtex, no undefined references).

## Round 3 (2026-12-03): Fan–Chen and the MMS route — see MMS_BRIDGE.md

### (1) p ≤ 1/4: settled conditional on Fan–Chen (not our result)
- **Source.** Fan and Chen, arXiv:2611.41040 (30 Nov 2026), claim MMS for all n ≥ 4k.
- **Consequence.** MS already noted that MMS ⇒ Conjecture 1 for p ≤ 1/4, and Fan–Chen state this as their Cor. 5.2. Conditional on Fan–Chen, (0, 1/4] ⊂ G.
- **Our derivation.** Colouring criterion with n_k = ⌈k/p⌉, plus closure under left limits (paper, Corollary 3.1).
  - It uses Fan–Chen only for k ≥ 8, and that part is free of HS's CPLEX runs.
- **Reframing.** Conditionally, Conjecture 1 ⇔ G is dense from the left in (1/4, 1/3].
- **Known good values in (1/4, 1/3]:**
  - 1/3 (AEFT) and 2/7 (3A);
  - our 12 Table-1 values: 7/27, 6/23, 5/19, 4/15, 7/26, 3/11, 5/18, 7/25, 7/24, 5/17, 3/10, 7/23.
  - The 32 Table-1 values below 1/4 are superseded (conditionally).
- **Fan–Chen spot checks.** No gap found. All explicit and computer-assisted inequalities re-verify (sympy and grid), and ~15.5k random exact tests of their general lemmas pass. Not independently verified in full.

### (2) Limits of the MMS route (paper §6)
- **Proved (Prop. 6.1).** MMS(n,k) fails whenever 3k < n < α₀k, where α₀ ≈ 3.1479 is the root of (α−1)³ = α².
  - Witness: the Bier–Manickam/MS 3-negatives vector. MS and HS state it asymptotically; we check every pair (n,k).
  - Hence the colouring criterion certifies no p ∈ (1/α₀, 1/3).
  - Also MMS(3k+2, k) fails for all k ≥ 10, so the hoped-for c = 2 is impossible.
- **Observation.** The class y ≥ 0 (x_j ≥ −1/n) is projectively the whole MMS class. The genuinely restricted statement is MS's Conjecture 3.
- **Evidence only.** A k → ∞ feasibility study of Fan–Chen's inequalities shows:
  - a small-x₁ hole for T = n/k < 2 + 2cos(π/7) ≈ 3.802;
  - closure on [3.80, 4) only if an unproved counting lemma holds at ratio (2.8, 3);
  - with Berry–Esseen (sparse class), ≈ 3.65; with an ideal counting input, ≈ 3.45.
  - So Fan–Chen-type methods appear capped near p ≈ 0.27.

### (3) Computations
- **Exact exhaustive ≤3-valued search:** no MMS counterexample for k = 8 (n = 26..31) or k = 9 (n = 29..35). Positive control: k = 10 is refuted at n = 31 and 32.
- **Randomized 4–5-valued search:** no counterexample found.
- **Not done:** exact HS-style verification of MMS(n,8) for 26 ≤ n ≤ 31. Estimated at weeks to months; it would need a C/C++ + HiGHS implementation.
