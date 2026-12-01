# Triage: formal-conjectures, non-Erdős pool (top 15)

**Date:** 2026-11-29.

**Pool.** `sources/formal-conjectures/FormalConjectures/` at FC commit 7efc6d1, excluding ErdosProblems, Millennium and HilbertProblems. That leaves about 590 files tagged `research open`:

| Source | Open files |
|---|---|
| OEIS | 230 |
| Wikipedia | 184 |
| GreensOpenProblems | 65 |
| Paper | 37 |
| Arxiv | 31 |
| Books | 7 |
| Mathoverflow | 7 |
| Other | 7 |
| WrittenOnTheWallII | 6 |
| Kourovka | 5 |
| OptimizationConstants | 4 |
| Subsets | 4 |
| OpenQuantumProblems | 3 |
| LittProblems | 1 |

**Method.**
- Extracted every open theorem docstring and scanned all of them.
- Read about 40 files in full.
- Ran web/arXiv/GitHub status checks on every shortlisted item.
- Did small probe computations (noted inline). Scripts are in /tmp/fctri, which is scratch and was not kept.

## What we learned about the pool

1. **WrittenOnTheWallII is picked clean.**
   - 58 of 65 are marked solved. Almost all fell in 2026 to a swarm of individual GitHub repos, each a counterexample with Lean (KitaKen1, Kuberwastaken, VictorLiwentao, chelokot, QDKStorm, …) plus `google-deepmind/alphaproof-nexus-results`.
   - The 6 left (40, 72, 84, 133, 189, 199) survived exhaustive searches on ≤ 10–15 vertices.
   - Significance is low: these are machine-generated conjectures. Only #84 makes the list, because it has a proof route.
2. **OEIS was systematically attacked by AlphaProof Nexus.** DeepMind published the attempted list on the `auto_oeis` branch, plus about 40 solved files. Most of what remains are Zhi-Wei Sun "a(n) > 0" Goldbach-type claims, or primes-in-sequence claims. Both are infeasible or insignificant. No OEIS item makes the top 15.
3. **Green's 100 problems are a hot target in 2026.** Example: three 2026 papers on Problem 27 alone (Cao–Yuan, He, Hou–Yang, one with Lean). No-three-in-line (Problem 72) is being raced right now: Prellberg's CP-SAT work covers n ≤ 60 (arXiv 2602.07751), and MathWorld (not cross-checked) reports n ≤ 78 except 75 and 77 as of Oct 2026. Every Green item needs a fresh arXiv check on the day of the attempt.
4. **OpenQuantumProblems are being picked off.** The AME cases are falling to individuals and pipelines: AME(9,6), AME(11,4), AME(11,10), AME(12,5) were all closed in 2026. AlphaProof Nexus also touched MonochromaticQuantumGraph and OQP-35.
5. **Wikipedia items are almost all first-tier or infeasible.** Examples: Hadamard 668, R(5,5), Conway-99, snake-in-the-box n=9, square packing of 11, Steiner t ≥ 6. Steiner t ≥ 6 is also an Epoch FrontierMath open problem, so AI labs are on it. None is attackable in a laptop-day.
6. **The best opportunities are less-trafficked named problems with a concrete finite or elementary core.** Examples: Kourovka, recent arXiv conjectures by strong authors, Tao's optimisation constants where the current bound rests on non-rigorous numerics, and Green's explicitly computational asks.

Scores: **S** = significance, **A** = attackability, **N** = novelty risk (5 = high risk), **L** = Lean-readiness. All on a 1–5 scale.

---

## Ranked shortlist

### 1. Kourovka 20.51 (MacHale): every odd t > 3 is k(G) for a non-abelian group of odd order
- **File:** `Kourovka/20_51.lean`
- **Statement:** For every odd t > 3, is there a finite non-abelian group G of odd order with exactly t conjugacy classes?
- **Why significant:** It is in the Kourovka Notebook (20th issue, 2022), the curated list for group theory. It is still unsolved in v50 (2 Nov 2026), which we checked in the PDF. It has a sister problem, 20.52: |G| − k(G) = 16m for every m. A full answer is a clean paper.
- **Attack.**
  1. Use the class-number formula for G = A ⋊ H with A and H abelian of coprime orders: k = (1/|H|)·Σ_{h,h'∈H} |C_A(⟨h,h'⟩)|. This gives large parametrised families:
     - Frobenius groups F_q ⋊ C_d: k = d + (q−1)/d.
     - C_n ⋊ C_3 with fixed part f: k = f(n+8)/3.
     - C_9-actions with mixed fixed spaces: k = (c(b+8)+72)/9.
     - Products with odd abelian groups, which multiply k.
  2. Use GAP SmallGroups to tabulate the k-values of all odd orders up to 2000 or so.
  3. Look for a family with an additive free parameter, i.e. one that avoids "primes of a special form". If one exists, the answer is a full proof.
  4. If not, we can still get:
     - an unconditional verification for all odd t ≤ 10^9 or more;
     - a density-one theorem, via a Bombieri–Vinogradov sieve on q = d(t−d)+1;
     - a full result conditional on Bateman–Horn.
- **Probe result.** Frobenius families plus odd abelian factors already cover every odd t ≤ 10^5 except 947 values. My prime enumeration was truncated, so the true gap set is smaller. This suggests the answer is YES.
- **Novelty check:**
  - Kourovka v50 shows 20.51 open.
  - No arXiv paper found. Buckley–MacHale (IMS Bull. 71, 2013) asks the related "r(G) = 2k" question.
  - A Kourovka 21.88 solution from 2026 cites the same circle of ideas, so check it before the attempt.
- **Lean:** The statement is already in FC. For any single t, a witness group is decidable. The universal statement needs a family-level Lean proof, about the semidirect-product class count, which is moderate work.
- **Expected outcome:** full solution (maybe 35%); otherwise a strong partial (verified range plus density-one or conditional result).
- **Scores:** S4 A4 N2 L4.

### 2. Union-closed sets constant (Tao constant 6a): certify and beat 0.38271
- **File:** `OptimizationConstants/6a.lean`. The open target is `c6a_lower_bound_improved : 0.38272 < C6a`.
- **Statement:** Every union-closed family has an element in at least a C-fraction of its sets. Improve the lower bound on C.
- **Why significant:** This is Frankl's conjecture: Gilmer's breakthrough, then Alweiss–Huang–Sellke, Chase–Lovett, Sawin, Yu, Cambie, Liu. It is on Tao's optimisation list.
  - Liu's 0.38271 (arXiv 2306.08824) holds **"under numerically verified hypotheses"**, which a rigorous analysis would have to discharge.
  - So a rigorous interval-arithmetic certification of the coupling inequality would be new. Pushing the constant past 0.38272 with a certified computation would be a real improvement.
- **Attack.**
  1. Re-derive Liu's conditionally-i.i.d. coupling functional.
  2. Optimise over richer auxiliary-variable couplings with more mixture atoms, using numerical optimisation.
  3. Certify the resulting one- and two-dimensional inequality with interval branch-and-bound (Arb/mpmath-iv or a C++ interval library).
  4. Lean: formalise the final real-variable inequality, which is feasible with interval tactics if it is low-dimensional. The entropy reduction itself is a big formalisation, so expect "certificate + checker" rather than full Lean.
- **Novelty check:** I found no improvement after 2023. Liu's 2025 talk still quotes 0.38271. The area has been quiet since 2023, but strong people know it well.
- **Expected outcome:** improved constant (certified). Odds of beating 0.38272 are about 30%. A rigorous certification of 0.3827 alone is about 60% likely, and is a modest note.
- **Scores:** S4 A3 N2 L2.

### 3. Berndt–Bhat–Meyer–Xie–Zaharescu Conjecture 1.1: S(k) > 0 for odd primes k
- **File:** `Arxiv/2501.03234/ArithmeticSumS.lean`. Also Conjectures 4.1–4.3: S(k) > k, > 2k, > 3k beyond 5, 233, 3119.
- **Statement:** S(k) = Σ_h Σ_j (−1)^{j+1+⌊hj/k⌋} is positive for odd primes k. This is the theta-function analogue of Dedekind sums.
- **Why significant:** It comes from a Berndt–Zaharescu group, who say it "appears to be very difficult to prove". A proof is a natural paper in analytic number theory. The significance is moderate, not huge.
- **Attack.**
  1. Swap the order of summation and evaluate the inner sum over h in closed form. It is a sawtooth/character-type sum.
  2. Express S(k) through the Fourier series of the square wave. Expect a main term c·k·log k (or similar), with an explicit error term.
  3. Prove main term > |error| for k > K0 with explicit constants.
  4. Compute S(k) exactly for all primes k < K0 (my quick probe: S(p) ≈ 2.5–3.5p for p < 140, so very far from 0).
  5. If the main term has the conjectured growth, the same argument should also settle 4.1–4.3.
- **Novelty check:** No follow-up or proof found (arXiv and Google). The paper is v3 with no citing resolution.
- **Lean:** The statement is in FC. The finite range is a `decide`/`norm_num` computation. Any analytic tail bound with explicit constants is formalisable but laborious.
- **Expected outcome:** full solution of 1.1 (about 50%, if the closed form is tractable), likely together with 4.1.
- **Scores:** S3 A4 N2 L3.

### 4. Gowers–Long / Loh: F(n) ≤ n^{3/2} for 2-increasing sequences of triples
- **File:** `Arxiv/1609.08688/sIncreasingrTuples.lean`. Related: Green 88 (`GreensOpenProblems/88.lean`, pairwise 2-comparable sets ≤ N^{2−δ}).
- **Statement:** The longest sequence of triples in [n]^3 in which each earlier triple is smaller than each later triple in at least two coordinates has length ≤ n^{3/2}.
- **Why significant:** This is Po-Shen Loh's problem, studied by Gowers–Long (CPC 2021). It is equivalent to a Ramsey/Ruzsa–Szemerédi-type problem, and Green's Problem 88 is its relative. A counterexample at any n kills the conjecture as stated. Exact values are new data.
- **Attack.**
  1. Compute F(n) exactly by SAT/ILP with symmetry breaking (S_3 on coordinates, reversal), using CaDiCaL plus DRAT, for n = 5…12.
  2. Run local search for long sequences at n = 9, 16, 25, to see whether n^{3/2} is beaten or exactly attained at squares.
- **Probe result:** branch-and-bound gives F(2) = 2, F(3) = 4, F(4) = 8, so it is exactly tight at n = 4.
- **Novelty check:** No small-value tables found in the Gowers–Long abstract or on the web. The authors may well have checked small n, so read the paper before the attempt.
- **Lean:** The statement is in FC. A counterexample is a finite list, checkable with `decide`. Upper-bound values need SAT certificates, so Lean covers only the small cases.
- **Expected outcome:** partial (new exact values plus structure of extremal sequences). There is a small chance (about 10%) of a counterexample, which would be significant.
- **Scores:** S3 A4 N2 L4.

### 5. Green 14 variant: write down a colouring showing W(3, r) ≥ 2r²
- **File:** `GreensOpenProblems/14.lean`, `green_14_variant_2r2`.
- **Statement:** Give an explicit red/blue colouring of [2r² − 1], for some r, with no red 3-AP and no blue r-AP.
- **Why significant:** Green asks for it verbatim. Green (2021), Hunter and Cao (arXiv 2609.31798, k^{Ω(log k)}) show w(3,k) is superpolynomial, but nobody has exhibited any r where the ratio reaches 2. An explicit certificate is a clean, checkable and very visible result.
- **Attack.**
  1. Build structured candidates: Green/Hunter random-quadric constructions made explicit and tuned, plus Behrend/Salem–Spencer digit sets with randomised blocking.
  2. Run large-scale local search (tabu/SA over 3-AP-free sets hitting all r-APs) for r = 50…2000.
  3. Track the best ratio N/r² against r, to see whether ratio 2 is in reach.
  4. Verify certificates in C. Lean `decide` works only for r ≲ 100. Beyond that we need a reflective checker, or the verdict is "certificate + independent checker".
- **Novelty check:** No explicit construction found. Kim (arXiv 2610.32000) is about multicolour W(r,k), not this question. AKS14 tables have ratio ≈ 1 for k ≤ 40, which is the honest obstacle.
- **Expected outcome:** improved explicit lower bounds (likely); a ratio-2 colouring is a long shot (about 10–15%).
- **Scores:** S4 A2 N2 L3.

### 6. Equational Theories Project: does 677 imply 255 in finite magmas?
- **File:** `Other/EquationalTheories_677_255.lean`
- **Statement:** Is there a finite magma satisfying Eq. 677 but not Eq. 255?
- **Why significant:** It is the last open implication of Tao's ETP finite graph (Zulip thread "FINITE: 677 -> 255"; blueprint chapter 13). It is very visible, and a counterexample is a finite table that Lean checks with `decide`.
- **Attack.**
  1. Use the blueprint's reformulation (Lemma 13.1): 255 fails iff some x has no y with y◇x = x. Lemma 13.3 says linear models are immune.
  2. Search non-linear structures: cohomological or twisted extensions of linear 677 models over F_p (Lemma 13.4 says linear fibres preserve 255, so twist non-linearly).
  3. Search left-quasigroup models (677 makes left multiplication invertible), with Mace4/SAT plus symmetry breaking, at sizes beyond the community's exhausted range.
- **Novelty check:** Open per the blueprint and the ETP paper (arXiv 2512.07087). Dozens of strong people with automated tools have tried, so the odds are low.
- **Expected outcome:** counterexample (about 5–10%); otherwise nothing publishable.
- **Scores:** S4 A2 N3 L5.

### 7. Sidon autocorrelation constant C_1a (Tao constant 1a): certified lower bound > 1.292
- **File:** `OptimizationConstants/1a.lean`. Targets: `mem_Ioc_c1a` (lower bound, 1.292, PBV2026) and `mem_Ico_c1a` (upper bound, 1.5028628587, Together AI 2026).
- **Statement:** Bound the constant inf ‖f∗f‖_∞ over nonnegative f with ∫f = 1 on [−1/4, 1/4].
- **Why significant:** It is a classic Sidon-set constant (Matolcsi–Vinuesa) and on Tao's list.
  - The upper bound is a crowded AI benchmark: AlphaEvolve, TTT-Discover arXiv 2601.16175, and Together AI all have results. Skip it.
  - The *lower* bound needs rigorous branch-and-prune (Cloninger–Steinerberger style; the current 1.292 is Piterbarg–Bajaj–Vincent's multi-scale arcsine method). Improving it is less crowded.
- **Attack.**
  1. Use Cloninger–Steinerberger discretised branch-and-bound with a better pruning bound (PBV multiscale arcsine weights).
  2. Parallelise on the M3 and emit a checkable certificate tree.
- **Novelty check:** PBV2026 is recent and their GitHub is active. Expect a race with them, so N4.
- **Expected outcome:** improved constant (lower bound to about 1.30), maybe 35%.
- **Scores:** S3 A3 N4 L2.

### 8. Fox–Kleitman sharp constant for 3-variable Rado equations (Green 21 variant)
- **File:** `GreensOpenProblems/21.lean`, `green_21.variants.fox_kleitman_sharp`.
- **Statement:** Determine max c(a₁,a₂,a₃) over non-regular 3-variable equations. Fox–Kleitman proved it is ≤ 24.
- **Why significant:** This is Rado's boundedness conjecture in the only solved arity, and Green asks for the sharp value.
- **Attack.** Lower bounds are pure SAT.
  1. For small coefficient triples, show that every m-colouring of [N] has a monochromatic solution (UNSAT plus DRAT), for m = 3, 4, 5.
  2. Any triple forcing m + 1 colours, with m above the current record, is new.
  3. First pin down the literature value (Alexeev–Fox–Graham 2007, Alexeev–Tsimerman, Fox–Radoičić). I could not confirm the current best lower bound or whether "≤ 3 colours suffice" is conjectured.
  4. Upper bounds need a refinement of Fox–Kleitman's argument, which is math rather than search.
- **Novelty check:** No recent work found on the sharp constant specifically. 2024–26 SAT work exists on Rado *numbers*, which is related tooling.
- **Expected outcome:** improved lower bound on the sharp constant (about 25%); a refutation of a Fox–Radoičić-type conjecture would be notable if it exists.
- **Lean:** Lean can state c ≥ m+1 only via compactness from finite UNSAT. That needs a compactness lemma plus a large certificate, so Lean covers the reduction only.
- **Scores:** S3 A3 N2 L2.

### 9. Catch-Up conjecture (Isaksen–Ismail–Brams–Nealen 2015)
- **File:** `Paper/CatchUpConjecture.lean`
- **Statement:** If N(N+1)/2 is even, Catch-Up on {1,…,N} is a draw under optimal play.
- **Why significant:** It is a named conjecture (Brams), verified only for N ≤ 20 by the authors. Press coverage ("game stymies AI", plus.maths) makes it visible. Significance is modest.
- **Attack.**
  1. Write a memoised minimax over (remaining set, score difference, whose turn), canonicalised, extended to N about 40–60.
  2. Extract explicit drawing strategies for both players, e.g. pairing or mirror strategies.
  3. Prove by induction that each strategy guarantees at least a draw.
  4. Lean: game-tree semantics are already in FC, and a strategy-based proof is formalisable.
- **Novelty check:** No general proof found. A 2024 CUNY honours thesis does endgame analysis only.
- **Expected outcome:** full solution (about 30%) or extended verification (sure, minor).
- **Scores:** S2 A4 N2 L4.

### 10. TxGraffiti Conjecture 3: i(G) ≤ μ*(G) for r-regular graphs
- **File:** `Arxiv/2507.17780/3.lean`
- **Statement:** For regular graphs, the independent domination number is at most the minimum maximal matching size (edge domination number).
- **Why significant:**
  - It has been open since 2020 and is listed in Davila–Brimkov–Pepper's 10-year retrospective.
  - The weaker γ ≤ γ_e was just proved for Δ ≥ 7 (arXiv 2608.22498, Aug 2026), but is open for Δ = 3–6 and verified only up to 48 vertices for cubic graphs.
  - So the i-version for cubic graphs is the live case.
- **Attack.**
  1. Exhaustive search over cubic graphs up to n = 26–28 (genreg) and quartic graphs up to about 20.
  2. Targeted search over vertex-transitive, high-girth and Cayley cubic graphs up to about 500 vertices, using exact ILP for i and γ_e.
  3. A counterexample is a finite graph, which Lean checks with `decide` on small orders.
- **Novelty check:** Active neighbouring work (2608.22498). Davila's group surely ran small exhaustive checks.
- **Expected outcome:** counterexample (about 10%); otherwise a minor verified range.
- **Scores:** S2 A3 N3 L4.

### 11. WOWII #84: tree(G) ≥ 2·rad(G)/δ(G)
- **File:** `WrittenOnTheWallII/GraphConjecture84.lean`
- **Statement:** The largest induced tree has at least 2·rad/δ vertices.
- **Why it is here despite low significance:** There is a real proof route.
  - For δ ≥ 2 it is trivial: 2·rad/δ ≤ rad ≤ diam < tree(G).
  - So everything reduces to δ = 1: show tree(G) ≥ 2·rad(G) when G has a pendant vertex.
  - Erdős–Saks–Sós (1986) give an induced tree with ≥ 2r − 1 vertices in any radius-r graph. Clique blow-ups of C_{2k} with a pendant attain tree = 2·rad exactly, so the bound is tight.
  - Plan: adapt the ESS proof to gain +1 from the pendant, or find a counterexample near the tight family.
  - Lean: the statement is in FC. The δ ≥ 2 reduction is easy in Lean; the ESS-style argument is moderate.
- **Novelty check:** WOWII is heavily swarmed, and #84 survived ≤ 15-vertex exhaustive searches. Someone else may prove it soon.
- **Expected outcome:** full solution (about 50%), but low significance (a Graffiti note).
- **Scores:** S1 A4 N4 L4.

### 12. Exact SIC-POVM in dimension 56 (Zauner; OQP 23)
- **File:** `OpenQuantumProblems/23.lean`, `hasSICPOVM_56`. Also 58, 59, 60, 64, 68–72, 75.
- **Statement:** Exhibit (provably) d² equiangular lines in C^56.
- **Why significant:** It is Zauner's conjecture. Each new exact dimension is incremental, but 56 is the smallest open entry in the FC list.
- **Attack.**
  1. Use the Appleby–Flammia–Kopp Stark-unit / ghost-SIC construction: compute the ray class field data for Q(√((d−3)(d+1))) = Q(√3021) at high precision in PARI.
  2. Recognise the fiducial exactly with LLL.
  3. Verify exactly in a CAS.
  4. Lean is impractical: algebraic numbers of very high degree.
- **Novelty check:** Grassl, Scott, Appleby, Kopp and Bengtsson are active. Dimension 56 is missing presumably because of computational size, which may exceed a laptop-day.
- **Expected outcome:** full solution of one dimension (about 15%).
- **Scores:** S3 A2 N3 L1.

### 13. Fonollosa's minimum-modulus conjecture (unique multiset sums)
- **File:** `Arxiv/2607.08366/MinModulus.lean`
- **Statement:** No n-set of residues mod N is "valid" for N < 2^n − 2^{⌊log₂ n⌋}, so {2^k − 1} is optimal.
- **Why significant:** It is very recent (Jul 2026), with low recognition. The author has a Lean development (jarfo/min-modulus) we can build on.
- **Attack:**
  1. Exhaustive search for n ≤ 7–8 to find counterexamples or confirm.
  2. Look for an elementary injection/counting proof.
- **Novelty check:** The author is active, so risk of being scooped.
- **Expected outcome:** small-n verification, possibly a proof.
- **Scores:** S1 A4 N3 L5.

### 14. Irrationality measure of Γ(1/4) (Tao constant 7b): improve 10^143
- **File:** `OptimizationConstants/7b.lean`, `c7b_upper_bound_improved`.
- **Statement:** Reduce the effective upper bound μ(Γ(1/4)) < 10^143 (Bruiltet 2002).
- **Why significant:** The bound is absurdly weak and on Tao's list. Any honest effective re-derivation of Bruiltet/Chudnovsky constants, e.g. to < 10^20, is a citable improvement.
- **Attack:** Redo Bruiltet's simultaneous-approximation argument with sharp explicit constants, computer-assisted bookkeeping and interval arithmetic.
- **Novelty check:** No recent work found (one query only).
- **Expected outcome:** improved constant, plausible but this is mathematics-heavy, multi-day work, likely more than a laptop-day.
- **Scores:** S2 A2 N1 L1.

### 15. Monochromatic quantum graphs, N = 8, D = 3 (Krenn–Gu conjecture)
- **File:** `Paper/MonochromaticQuantumGraph.lean`, `eqSystem8_no_solution_d3`. There is also a real variant.
- **Statement:** Show that the polynomial system over C for GHZ-type monochromatic perfect-matching weightings of K_8 with 3 colours has no solution.
- **Why significant:** It is Krenn's quantum-optics conjecture (prize-backed), with an AlphaProof Nexus collaboration on smaller cases. It has real recognition.
- **Attack:**
  1. Symmetry-reduce the system.
  2. Run Gröbner bases over F_p for many primes, as a heuristic for emptiness.
  3. Seek a Nullstellensatz certificate of low degree (an LP/linear-algebra certificate is checkable in Lean).
  4. The real variant may yield to Positivstellensatz/SOS.
- **Novelty check:** Active (DeepMind, Chandran–Gajjala, Krenn).
- **Expected outcome:** probably no progress on a laptop. The real-case or restricted-support partial results are possible.
- **Scores:** S3 A1 N4 L3.

---

## Considered and rejected (short reasons)

- **WOWII 40, 72, 133, 189, 199:** Swarmed, low significance, no proof idea.
- **Green 72, no-three-in-line:** Being raced right now (Prellberg/Flammenkamp: everything ≤ 78 except 75 and 77, Oct 2026). n = 75 and 77 are a possible quick CP-SAT hit, but each case is tiny news and does not touch the asymptotic question.
- **Green 27, 31 and most of Green's list:** Asymptotic, needing new theory, and/or 2026 papers already in play.
- **Green 82 (cosine zeros) and 37 (AP covers):** Asymptotic; small-n data does not settle anything.
- **Steiner t ≥ 6, Conway-99, Hadamard, R(5,5), MUBs in d=6, snake-in-the-box n=9, square packing of 11:** First-tier or infeasible. Steiner is also an Epoch FrontierMath problem.
- **AME(8,4), (8,6), …:** Actively picked off in 2026. AME(8,4) has no classical-MDS route.
- **Balister–Győri–Schelp (arXiv 2607.08630):** Small s is likely already checked. The new paper solves the two-hole case, so it is active. A possible reserve: verify all zero-sum lists for s ≤ 5 by SAT.
- **Kourovka 1.35c, 1.40, 1.74, 8.8:** Infinite or topological groups; no finite angle.
- **OEIS (230 open):** AlphaProof Nexus swept it. The rest are Goldbach-type or "infinitely many primes" claims. Not worth a slot.
- **Busy Beaver constant 14, Andrews–Curtis, Collatz-like, Rule 30, Barker ≤ 13, Lychrel:** Infeasible.
- **Irving–Leather (max stable matchings at 2^k):** Exhaustive search at n = 16 is infeasible.
- **Gerstenhaber three-matrix problem:** Hard algebra; small n is already done.

## Recommended batch (5 concurrent)

1. Kourovka 20.51.
2. Union-closed 6a (certified 0.3827+).
3. Berndt S(k) > 0.
4. Gowers–Long F(n).
5. Green 14 2r² search (long runs).

Reserves: Catch-Up, ETP 677 → 255 (background SAT), C_1a lower bound, Fox–Kleitman SAT.
