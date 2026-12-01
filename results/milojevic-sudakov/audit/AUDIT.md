# Adversarial audit: Milojević–Sudakov partial results (2026-11-30)

Scope: WRITEUP.md, STATUS.md, STATUS_CHECK.md, certs/, scripts/check_cert.py,
formal/Formal/MilojevicSudakov/Product.lean. I wrote the math re-derivations and
`audit/indep_check.py` before reading scripts/.

## Verdict summary

| Claim | Verdict |
|---|---|
| Thm 1: G closed under products; α(qr) ≥ α(q)α(r) | **CONFIRMED** (the Lean file covers only the G-closure form) |
| Lemma 2: 1/2 ∈ G | **CONFIRMED** (Lean) |
| Lemma 3: closure under left limits | **CONFIRMED** (Lean) |
| Thm 4(a),(b): reduction to (1/6,1/3]; left-density equivalence | **CONFIRMED** (Lean) |
| Thm 4(c): inf of α(p)/p is attained on (1/6,1/3] | **CONFIRMED** (on paper; not in Lean) |
| Cor 5: k/n ∈ G for 3≤k≤7, n≥f(k) | **CAVEATS**: the logic is right, but k=6,7 rest on floating-point CPLEX runs |
| Thm 6: conjecture for ≤ 9 weights | **CONFIRMED** (independently re-proved for m ≤ 7; a latent checker gap does not fire) |
| Lean file | **CONFIRMED**: compiles, standard axioms only |
| Novelty | see §6 |

## 1. Product closure (Theorem 1). CONFIRMED

Re-derivation. Take u ~ Bern(q)^m and u' ~ Bern(r)^m independent, and set v = u∘u' ~ Bern(qr)^m.
Then w·v = Σ_{i∈R} wᵢuᵢ with R = supp u'.
- On {W' := w(R) ≥ r} we have W' > 0. Apply the q-statement to the positive normalised weights (wᵢ/W')_{i∈R}, which number at most m. This gives P[Σ_R wᵢuᵢ ≥ qW' | u'] ≥ α(q). Since qW' ≥ qr, the event is contained in {w·v ≥ qr}.
- Hence P[w·v ≥ qr] ≥ α(q)·P[W' ≥ r] ≥ α(q)α(r).

Edge cases:
- Only "≥" is used, and in the same direction both times, so ties cause no problem.
- r = 0 is trivial. R = ∅ falls in {W' < r}.
- The threshold change from p to qr is handled exactly by qW' ≥ qr.
- No hypothesis q, r ≤ 1/3 is needed, which is why 1/2 can be used.

Lemma 2 is correct: S and U∖S cannot both have weight < 1/2. Lemma 3 is correct. For fixed w the events {w·v ≥ qₙ} and {w·v ≥ p} coincide once qₙ is above every subset sum that is < p; then monotonicity or continuity in the parameter finishes it.

MS Prop. 7 checks out, so G ∩ (1/3,1) = {1/2}:
- 3p² − 2p³ < p on (1/3,1/2).
- p² < p on (1/2,1).

Hence the remark "the window cannot be shrunk by products" is correct.

## 2. Reduction (Theorem 4). CONFIRMED
- (a) Any p ∈ (0,1/6] equals 2⁻ᵏr with r ∈ (1/6,1/3]. Then apply Theorem 1 with Lemma 2 k times.
- (b) Left-density plus Lemma 3 gives G ⊇ (1/6,1/3], and then (a) applies. The converse is trivial.
- (c) β(p/2) ≥ β(p)·β(1/2) = β(p), since β(1/2) = 1.

The method gives no more than this. It is an equivalent reformulation, not progress on the hard core. The writeup says so.

## 3. MMS-derived values (Corollary 5). CAVEATS

Direction:
- The colouring c: [m] → [n] is uniform, and S is a uniform k-subset of colours chosen independently. So vᵢ = 1[c(i) ∈ S] are i.i.d. Bern(k/n).
- MMS(n,k), applied to xⱼ = yⱼ − 1/n (with Σxⱼ = 0), gives P_S[y(S) ≥ k/n] ≥ C(n−1,k−1)/C(n,k) = k/n for every colouring.
- So MMS(n,k) ⇒ k/n ∈ G. This is the k=1 case of the AEFT/MS argument, without MS's t-scaling. The t-scaling is only needed because MS's Conjecture 3 is restricted.
- The full MMS (arbitrary reals) at a single (n,k) suffices. The direction is right.

Cited theorems. I checked these against Hartke–Stolee, arXiv:1302.3636 (dl/hs.txt).
- f(k) is defined there as the least integer such that MMS holds for **all** n ≥ f(k). That is exactly what Corollary 5 needs.
- f(3) = 11 is due to Chowdhury, PhD thesis UCSD 2012. HS App. B also gives a computer proof that f(3) ≤ 11.
- HS prove f(4..7) = 14, 17, 20, 23 (Thms 12 and 15). They use Chowdhury's lemma ĝ(n,k)=0 ⇒ ĝ(n+k,k)=0, so only n ∈ [f(k), f(k)+k−1] has to be checked.
- Minor attribution point: Marino–Chiaselotti proved k=3 only for n ≥ 12 (the 4k range). The value f(3) = 11 is Chowdhury's.

All listed values are ≤ 1/3. The largest is 7/23 ≈ 0.3043. The full list is 3/11 ≈ .273, 2/7 = 4/14 ≈ .286, 5/17 ≈ .294, 3/10 = 6/20 and 7/23. In general k/f(k) = k/(3k+2) < 1/3.

**Caveat (rigor of inputs):**
- HS §4.2: "For k ∈ {4, 5}, we were able to verify the statements using the exact arithmetic solver supplied with GLPK, but for k ≥ 6 this method was too slow and instead was verified using the floating-point linear programming software CPLEX."
- So 3/10 (= 6/20) and 7/23, the headline values above 1/4, rest on a floating-point computation. It is published (Eur. J. Combin. 2014), but it is not an exact certificate.
- 3/11, 2/7 and 5/17 rest on human or exact-arithmetic proofs.
- WRITEUP §2 should say this. It is still fair to call the values "proved" in the sense of the cited published theorem.

**Minor:**
- WRITEUP says MS's statement is "conditional p ≤ 1/4 under MMS". That is accurate.
- The new values above 1/4 are isolated points. With Theorem 1 they do not give any interval, as the writeup acknowledges.

## 4. Computer-assisted m ≤ 9 (Theorem 6). CONFIRMED

**Their checker.** I re-ran `python3 scripts/check_cert.py certs/m4..m9.json`. All six passed, with exactly the node counts in the WRITEUP table (about 39 s wall time here, not the stated "about 10 s"; immaterial).

**Soundness review of check_cert.py:**
- The base region is w₀ ≥ … ≥ w_{m−1} ≥ 0, p ≤ 1/3, p ≥ w₀, and the box [0,1]^{m+1}. The constraint p ≥ w₀ is closed; the case w₀ ≥ p is trivial. Σw = 1 enters through the free multiplier λ.
- Bound arithmetic: target·x = Σyⱼcⱼ·x + λΣw + r·x, with yⱼ ≥ 0 asserted and r·x ≥ Σmin(rₖ,0) on the box. This is valid for any rational multipliers.
- Branches use the closed half-spaces w(S) ≥ p and w(S) ≤ p. These cover the region, and the preorder walk with `pos == len(nodes)` checks the tree shape.
- `third` is p ≥ 1/3, so p = 1/3, which is covered by 1/3 ∈ G (AEFT, or the k=1 case of the colouring argument).
- `poly` uses the up-closure, under prefix-count dominance, of the in-sets. On the region these really satisfy w(S) ≥ p, so μ_p(true F) ≥ μ_p(closure). I re-derived the dominance criterion.
- **Latent gap.** `poly_ok` returns True when g(lo) ≥ 0, g(hi) ≥ 0 and there is no interior root of the square-free part. If g(lo) = g(hi) = 0 with lo < hi and no interior root, g could be negative on all of (lo, hi), and the test would wrongly accept.
  - g(0) = 0 always, so this is not far-fetched when lo = 0.
  - `audit/check_cert_gap.py` re-runs their checker with an extra midpoint test and counts this case. It occurs **0 times** in m4..m9, and every accepted poly leaf passes the midpoint test.
  - So the certificates are sound, but the checker should be patched.
- Tamper tests on m7.json were all rejected: dropping a node, poly→bogus third, changing a branch subset, zeroing an inf multiplier, and trivialising the lo certificates.

**Independent proof (`audit/indep_check.py`).** Pure Python and fractions, with its own exact Bland simplex and an exact Bernstein/de Casteljau positivity test.
- It does not use the WLOG w₀ < p, and it makes no use of their certificates.
- It runs a DFS over all 2^m subsets with closed in/out half-spaces and dominance forcing. At each leaf it computes the exact LP range [pmin, pmax] and checks μ_p(In) − p ≥ 0 on that range.
- The only leaves that fail are those whose region forces p = 1/3 exactly, where singleton ties w(S) = p are put in "out". Those are covered by 1/3 ∈ G.

Results:

| m | leaves | poly ok | p = 1/3 leaves | bad | time |
|---|---|---|---|---|---|
| ≤5 | 74 total | | | 0 | <1 s |
| 6 | 322 | 286 | 36 | 0 | 4 s |
| 7 | 5481 | 5038 | 443 | 0 | 233 s |
| 8 | stopped (projected hours) | | | | |

Sanity check: with PMAX = 2/5 it finds the MS counterexample (w = (1/3,1/3,1/3), p ∈ [1/3, 2/5]). Logs are in `indep_m1_m6.log` and `indep_m7_m8.log`.

So Theorem 6 is independently confirmed for m ≤ 7. For m = 8, 9 it rests on their certificates, whose checker logic I reviewed and found sound modulo the latent gap above, which does not fire.

## 5. Lean. CONFIRMED
- `lake env lean Formal/MilojevicSudakov/Product.lean` exits 0 (about 3 min).
- `#print axioms` for `holds_of_dense` and `holds_mul` gives [propext, Classical.choice, Quot.sound]. `holds_of_dense` transitively uses `holds_half`, `holds_of_approx` and `holds_of_sixth_third`.
- grep finds no sorry, admit, native_decide or axiom.

Statements:
- `Holds p` means: for every finite U ⊆ ℕ and w > 0 on U with Σ_U w = 1, p ≤ Σ_{S⊆U} 1[p ≤ w(S)] p^|S|(1−p)^|U∖S|. This is exactly MS Conjecture 1 at p. An empty U is vacuous, since its sum is 0 ≠ 1.
- `holds_mul` (with q, r ∈ [0,1]), `holds_half`, `holds_of_approx` (approximants q ≤ p), `holds_of_sixth_third` and `holds_of_dense` match Theorem 1 (G-closure part), Lemma 2, Lemma 3 and Theorem 4(a)/(b).

Not formalised, and the WRITEUP wording "finite-sum forms of Theorem 1" slightly overstates this:
- the quantitative α(qr) ≥ α(q)α(r);
- the bounded-m version;
- Theorem 4(c);
- Corollary 5 and Theorem 6 (expected).

## 6. Novelty: UNRESOLVED (partial check only)

I checked the local copies: MS arXiv:2606.30287 v1 (`audit/paper.txt`) and the First Proof batch-2 report (`dl/fp2.txt`, §3.3 and §5.3).

- **MS paper.** It has no product, thinning or halving observation, and no use of the small-k values f(k).
  - MS prove only 1/n (AEFT), p ≤ 10⁻⁴⁶, "≤ 1/4 under full MMS", and Prop. 7.
  - MS's own left-limit argument is the same as Lemma 3, so Lemma 3 is **not new**.
  - The 1/2 exception is noted in MS. Submission B in the First Proof report also "correctly handles the elementary cases p = 1/2 and p = 1".
- **First Proof report, Problem 3.**
  - Submission A (ProofCouncil) proves 1/k, 2/k (k ≥ 6) and the counterexamples. It does not make the MMS connection.
  - **Risk for Theorem 4.** Submission B "the reduction itself is already standard" and Submission C "the remaining argument, which reduces the cases p ∈ [0, 1/3] to these two lemmas, is straightforward" both mention unspecified *reductions*. I could not see the submissions or reviews (submission-3B/3C-reviews.pdf). If either is a halving/product reduction, Theorems 1 and 4 are not new. They must be checked before any novelty claim.
- **Not checked:** the AEFT full text (SIAM J. DM 2013), the MathStackExchange question 265163 thread, Fokkink–Meester–Pelekis, and 2026 citing papers. A web search was started but its results were not available when this audit was closed.
- **Overall assessment.**
  - Theorem 1 is a one-line coupling that experts would regard as folklore-level.
  - Corollary 5 is an immediate combination of MS's coupling (at k=1) with Hartke–Stolee's table. As far as I can see it is new as a recorded statement, but it is cheap.
  - Theorem 6 (m ≤ 9) is a finite computation, and nothing found records it.
  - None of these advances the core difficulty: density in (1/6,1/3].

## Required fixes
1. WRITEUP §2: state that f(6)=20 and f(7)=23 (hence 3/10 and 7/23) rest on floating-point CPLEX verification (HS §4.2). Credit f(3)=11 to Chowdhury, not Marino–Chiaselotti.
2. `check_cert.py` `poly_ok`: add an interior-point test when g(lo)=g(hi)=0. The current certificates are unaffected.
3. WRITEUP "Lean" bullet: say that Lean proves the G-closure form only, not α(qr) ≥ α(q)α(r), the bounded-m version, or Theorem 4(c).
4. Novelty: obtain First Proof submissions 3B/3C and the AEFT full text before claiming Theorem 1 or Theorem 4 as new. Lemma 3 is MS's own argument.
