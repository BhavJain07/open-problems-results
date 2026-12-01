# Triage: the 46 "decidable / falsifiable / verifiable" Erdős problems

Date: 2026-11-29. Sources: `sources/erdosproblems/data/problems.yaml` (EP commit 3d9fd1c), formal-conjectures files (FC commit 7efc6d1), the erdosproblems.com page, forum thread and proof-claims page for every problem (all fetched today), and targeted arXiv/web searches.

Hardware assumed: one M3 Pro (11 cores, 18 GB RAM, ~12 GB free disk), about 250 core-hours per day.

## Headline

- **None of the 46 can be settled on this hardware.**
  - **"Decidable" problems** (19, 475, 551, 556, 580, 742, 848, 506): the finite remainder lies below an ineffective or astronomically large n0 that comes from the regularity method or absorption. Small cases only extend a verified range.
  - **"Falsifiable" and "verifiable" problems:** almost all are believed true (or believed to have no example). A search can only push a frontier, and many frontiers were pushed hard in 2026 by AI-assisted forum users with GPUs or clusters.
- **Already solved, or effectively solved, though the database label is stale.** Do not touch these.
  - #742 (Das–Fox, arXiv 2610.39032, plus an AI Lean proof).
  - #848 (all-N Lean proof by A. C. Li; independently cross-checked).
  - #1041 (disproved by a degree-7 counterexample from ani/GPT-6, Sep 2026; Lean by W. Cook; FC already marks it solved).
  - #506 (full AI-assisted claim with Lean by R. Wrona, Aug 2026, awaiting review; StijnC has a similar result).
  - #617 r=5 (Xia–Szeider, arXiv 2610.24484, SMS + DRAT; the general-r question remains open, but r=6 is far out of reach).
- **Forum posting is suspended site-wide.** Every thread currently says "The ability to post new comments has been suspended". That matters for stage 5, and it means recent results may never have been posted. #583 n=12 (herong, run in Sep 2026, outcome never posted) is the clearest case.
- **Lean caveat that applies to every "exhaustive search" result.** Kernel-checked enumeration beyond about 10^7–10^9 cases is unrealistic.
  - For SAT, Lean's verified LRAT checker (`Std.Tactic.BVDecide`) can check UNSAT proofs. At the scale of GB-sized proofs, though, that realistically needs `native_decide`, which adds the `Lean.ofReduceBool` axiom and breaks our "standard axioms only" rule. The CNF encoding would also have to be proved faithful in Lean, which is the expensive part.
  - So most partial results below would be "certificate + independent checker", with Lean covering only the reduction lemmas and small cases, not the full formal-conjectures statement.

Scores: **F** = feasibility on our laptop (5 = easy). **R** = risk that it is already done or being finished, or that the result is not novel (5 = high). **V** = value of the realistic outcome (5 = high). For problems we skip, V is the value of the realistic outcome, not of settling the problem.

## Full table (46)

| # | Statement (one line) | What settles it / real partial result by computation | Frontier (as of 2026-11-29) | F | R | V | Verdict |
|---|---|---|---|---|---|---|---|
| 19 | EFL: n edge-disjoint K_n's have χ = n ($500) | All n below KKKMO's (ineffective, huge) n0; partial: next n by SAT | n ≤ 12 (Romero–Alonso-Pecina; SMS+DRAT, Kirchweger–Peitl–Szeider SAT'23) | 1 | 2 | 2 | Skip: n=13 is very likely beyond a laptop-day |
| 475 | Graham: every A ⊆ F_p^* has an ordering with distinct partial sums | All p < p0 (four-paper combination, p0 unstated and huge); partial: exhaustive for all p ≤ P | t ≤ 12 (Costa–Pellegrini), t ≥ p−3 (HOS19); no published all-subset check for small p found | 4 | 3 | 2 | **Shortlist #5** |
| 506 | Minimum number of circles determined by n points, not concyclic | Small n | Wrona (Aug 2026) claims all n with Lean; m(5..8) = 5, 8, 11, 17 known | 3 | 5 | 1 | Drop: claimed solved |
| 551 | R(C_k, K_n) = (k−1)(n−1)+1 for k ≥ n ≥ 3 | All n below KLS21's n0; partial: one (k,n) case | n ≤ 7 done (Chen–Cheng–Zhang 2008); n=8, k ≈ 8..33 open | 1 | 2 | 2 | Skip: one case means C_8-free graphs on 49 vertices with α ≤ 7, too hard for SAT |
| 556 | R_3(C_n) ≤ 4n−3 for n ≥ 4 | Finite n below a regularity n0; partial: R_3(C_9) ≤ 33 | Exact for n ≤ 8 (A389335) | 1 | 2 | 2 | Skip: 3-colourings of K_33, much harder than R(3,3,3) |
| 580 | EFLS: ≥ n/2 vertices of degree ≥ n/2 ⇒ contains every tree on ≤ n/2 vertices | n below Zhao's (ineffective) n0; partial: next n by SAT | n ≤ 19 (Rafik, CaDiCaL+DRUP, Zenodo); n ≤ 21 (J. Land, forum Jul 2026) | 3 | 3 | 2 | **Shortlist #1** |
| 742 | Murty–Simon: diameter-2-critical ⇒ ≤ n²/4 edges | — | Solved for all n (Das–Fox 2610.39032; Lean by jstar) | – | 5 | 0 | Drop |
| 848 | Max A ⊆ [N] with ab+1 never squarefree is {n ≡ 7 mod 25} | — | Effectively solved: threshold 2.64e17 plus all-N Lean (Li), cross-checked by Hughes and a second Codex proof | – | 5 | 0 | Drop |
| 23 | Triangle-free on 5n vertices ⇒ ≤ n² edge deletions make it bipartite | Counterexample; partial: exact a(N) | a(N) for N ≤ 23 (McKay, A389646); Ferudun 2606.28041 claims n ≤ 40 via flag-algebra certificate | 2 | 3 | 2 | Skip. Possible side job: re-check Ferudun's rational certificate |
| 64 | E–Gyárfás: min degree ≥ 3 ⇒ a cycle of length 2^k ($1000) | Counterexample; partial: raise the minimal cubic counterexample bound | Cubic ≥ 30 (Markström 04); forum claims general cubic n ≤ 34 and cubic bipartite ≥ 64 (sallerk, unverified); claw-free ≥ 114 | 2 | 3 | 3 | **Shortlist #7** |
| 107 | Happy Ending: f(n) = 2^{n−2}+1 ($500) | f(7)=33 is only a data point; a counterexample needs a 33-point set with no convex 7-gon | f(6)=17 (1500 CPU-h in 2006); SAT for 33 points only on subfamilies (Dumitru 2512.24061) | 1 | 1 | 4 | Skip: infeasible |
| 114 | EHP: z^n − 1 maximises lemniscate length ($250) | Explicit N0 from Tao's large-n proof plus certified small n | Tao: all large n (non-explicit); MendozaLab interval proof n ≤ 14 (a bug found and patched; GitHub issues open) | 2 | 3 | 2 | Skip: bottleneck is maths (explicit N0), not compute |
| 128 | Erdős–Rousseau: every ⌊n/2⌋-set spans > n²/50 edges ⇒ triangle ($250) | Counterexample; partial: improve the constant via flag-algebra SDP | Razborov 27/1024 ≈ 0.02637; Sarid claims 0.0262 (Aug 2026, flag algebras, Lean modulo a theorem) | 3 | 3 | 2 | **Shortlist #6** |
| 149 | Strong chromatic index ≤ (5/4)Δ² | Counterexample; first test is a Δ=4 graph with sq = 21 | Δ ≤ 3 done; Δ=4: sq ≤ 21 vs conjectured 20 | 3 | 1 | 1 | Skip: long-shot search, negative result worth ~0 |
| 151 | Clique transversal τ(G) ≤ n − H(n) | Next n needs R(3,10) | Proven n ≤ 39 (veljjanoski, Sep 2026) | 1 | 2 | 1 | Skip: blocked on R(3,10) |
| 167 | Tuza: ν_Δ ≤ k ⇒ τ_Δ ≤ 2k | Counterexample; partial: degree-bounded cases | Computer-assisted Δ ≤ 7 (2608.06538), Δ ≤ 10 (2610.15269), plus three more 2026 arXiv papers | 2 | 4 | 2 | Skip: crowded |
| 242 | Erdős–Straus 4/n = 1/x+1/y+1/z | Counterexample | n ≤ 10^18 (Mihnea–Dumitru 2025) | 1 | 2 | 1 | Skip |
| 287 | Σ1/n_i = 1 ⇒ some gap ≥ 3 | Counterexample | M > 3.74e60 with Lean (Pr_Huang, Sep 2026); "good prime" chains are trivial to extend | 5 | 3 | 0 | Skip: extensions are cosmetic |
| 375 | Grimm's conjecture | Counterexample | 10^13 (yygotm, 434 thread-h, Oct 2026) | 1 | 2 | 1 | Skip |
| 398 | Brocard: n! + 1 = x² only n = 4, 5, 7 | Solution | n ≤ 10^15 (Epstein–Glickman 2020) | 1 | 1 | 1 | Skip |
| 458 | lcm(1..p_{k+1}−1) < p_k·lcm(1..p_k) | Counterexample | 10^20, by reduction to prime-gap data (bhowerton, Jun 2026) | 1 | 2 | 1 | Skip |
| 488 | Multiples of finite A: \|B∩[1,m]\|/m < 2\|B∩[1,n]\|/n for m > n ≥ max A | Counterexample A; partial: certified for every A ⊆ [2,N] (B is periodic, so each A is a finite check) | Heuristic checks of ~25k systems (MalekZ); \|A\|=2 proved (Blair, Codex); worst ratios seen ~1.37 | 4 | 2 | 2 | **Shortlist #3** |
| 583 | Gallai: connected graph splits into ≤ ⌈n/2⌉ paths | Counterexample; partial: next n | n ≤ 11 verified (sallerk, herong); n = 12 run by herong, ~15 h, outcome not posted | 3 | 4 | 1 | Skip: n=12 likely duplicated, n=13 out of reach, no Lean |
| 617 | No balanced r-colouring of K_{r²+1} (r ≥ 3) | Next r | r ≤ 5 proved (r=5: Xia–Szeider Oct 2026, SMS+DRAT); r=6 is K_37 with 6 colours | 1 | 5 | 1 | Drop |
| 628 | Erdős–Lovász Tihany | Counterexample; partial: double-critical order 14 | Order 13 done (BitterLemma, Aug 2026); order 14 ≈ 10^4 core-h | 1 | 3 | 1 | Skip |
| 677 | lcm(n+1..n+k) ≠ lcm(m+1..m+k) for m ≥ n+k | Same-k counterexample | No same-k solution known; no search range posted | 5 | 1 | 1 | Optional cheap side search; a hit is improbable |
| 699 | For i < j ≤ n/2, some prime p ≥ i divides gcd(C(n,i), C(n,j)) | Counterexample; partial: certified range | n ≤ 10^7 (Cong Lu); proved for j ≤ 3i/2 and n = 2j (GPT-5.6/Price); counterexamples need a prime-free window (n−i, n] | 4 | 2 | 2 | **Shortlist #4** |
| 701 | Chvátal's conjecture | Counterexample; partial: next ground-set size | n = 8 verified, proof-producing MILP (2608.06432, Aug 2026, cluster) | 1 | 3 | 1 | Skip: n=9 far out of reach |
| 723 | Projective planes have prime-power order | Order-12 search | Order 10 done (Lam; Bright SAT) | 1 | 1 | 5 | Skip: order 12 needs orders of magnitude more compute |
| 743 | Gyárfás tree packing | Counterexample; partial: next n | n ≤ 11 (Guichard–Massman 1990); n = 12 (kwaczynski, Sep 2026, ~220 core-h, single implementation, asks for cross-check) | 3 | 3 | 2 | **Shortlist #8** (independent reproduction) |
| 779 | Primorial P_n + p prime for some p_n < p < P_n | Counterexample | n ≤ 4600 (A005235) | 1 | 1 | 0 | Skip |
| 982 | Convex n-gon: some vertex sees ≥ ⌊n/2⌋ distinct distances | Counterexample (algebraic point set) | No explicit computational frontier; (13/36+ε)n bound | 2 | 2 | 2 | Skip: realisability search is hard to certify |
| 993 | Independence sequence of trees/forests is unimodal | Counterexample; partial: n = 33 | Trees n ≤ 32 (1.1e11 trees, ~27 h, Aug 2026) | 3 | 3 | 1 | Reserve: incremental, no Lean |
| 1020 | Erdős matching conjecture | Counterexample, or settle one open (n,k,r) | r=3 done; r=4 open roughly 4.01(k+1) < n < 5(k−1), i.e. smallest about (n, k) = (49, 11) by our estimate (to re-check) | 1 | 2 | 3 | Skip: ILP over ~2e5 edges is not a laptop job |
| 1041 | Lemniscate path of length < 2 joining two roots | — | Disproved (ani, deg-7 counterexample, Sep 2026; Lean by W. Cook) | – | 5 | 0 | Drop |
| 1082 | No 3 collinear ⇒ ≥ ⌊n/2⌋ distinct distances | Counterexample; partial: n = 16 needs no-3-collinear 16 points with ≤ 7 distances ruled out | n ≤ 15 (sallerk, from known g(k), Aug 2026) | 1 | 2 | 3 | Skip: g(7)-type search too large |
| 1160 | n ≤ 2^m ⇒ g(n) ≤ g(2^m) (number of groups) | Counterexample; partial: m = 12 | m ≤ 11 (Leandre Jack, Sep 2026) | 2 | 1 | 2 | **Shortlist #9** (theory plus GAP, not brute force) |
| 7 | Covering system with distinct odd moduli > 1 | Example (wins $2000 from Selfridge); partial: rule out more lcm values | Conflicting 2026 claims: lcm > 10^4 (Lean, 2607.25628); lcm ≥ 11,486,475 (ResearchGate, unverified); ω(lcm) ≥ 9 (Schroeder, Lean, Sep 2026), which if correct already excludes 11,486,475 (ω = 6) | 1 | 2 | 4 | Skip: next lcm values ≥ 3·10^9 residues, beyond SAT/ILP |
| 137 | Product of k ≥ 3 consecutive integers powerful? | Example | No search bound posted; abc ⇒ finite; unconditional for n < k^{5+δ} | 3 | 1 | 1 | Fold into the #364/#366 engine (k=3) |
| 307 | (Σ_P 1/p)(Σ_Q 1/q) = 1 for finite prime sets | Example | ≥ 59 primes, ∏P ≥ 2e56 (Lean barrier) | 1 | 1 | 1 | Skip |
| 364 | Three consecutive powerful numbers | Example | Rigorous: A060355 complete to 10^22 (pairs); 7.38e28 rests on Alekseyev's conjectured Pell table | 3 | 2 | 2 | **Shortlist #2** (with 366) |
| 366 | n 2-full and n+1 3-full | Example (trivially Lean-checkable) | None below 10^22 (A060355); reverse direction has only (8,9) and (23³, 23³+1) | 3 | 2 | 3 | **Shortlist #2** |
| 647 | Some n > 24 with m + τ(m) ≤ n+2 for all m < n | Example | 10^22 (GPU, veljjanoski); kernel-checked 10^13 (eerot, Oct 2026) | 2 | 4 | 1 | Skip: saturated |
| 672 | Product of a coprime AP of length ≥ 4 a perfect power | Example needs k ≥ 35 | Impossible for k ≤ 34 (GHP09) | 1 | 1 | 1 | Skip |
| 835 | χ(J(2k,k)) = k+1 for some k > 2 | Example: 17 disjoint S(15,16,32) at k = 16 | k ≤ 9 impossible; k = 10, 12 excluded; k = 16 first open; some group-invariant cases ruled out | 1 | 2 | 2 | Skip: no Steiner system with t ≥ 6 is explicitly known; side results only |
| 850 | Erdős–Woods with three consecutive radicals equal | Example | No sporadic pair with y ≤ 1.4e12 (Hercher 2506.01099, GPU) | 2 | 1 | 2 | **Shortlist #10** (reserve) |

## Ranked shortlist

Ranking is by expected value of a *new, checkable* result per laptop-day, discounted for duplication risk and for how much of it Lean can actually hold. **No item settles its problem.** These are honest partial results, and a few are lottery tickets with a real but small chance of a disproof or an example.

### 1. #580 (Erdős–Füredi–Loebl–Sós), push the verified range to n = 22 (and 23)
- **Why:** this is the only "decidable" problem in the batch where the frontier moves one n at a time by SAT, with a published, audited reduction (Rafik, Zenodo 10.5281/zenodo.21348157). J. Land reached n ≤ 21. The certificate format (DRUP/LRAT) is already our pipeline's native format.
- **Algorithm:**
  1. Re-implement Rafik's reduction: the host graph reduces to core configurations with |L| = |S| = n/2 large-degree and small sides.
  2. For n = 22, take each of the 235 trees on 11 vertices and each reduced host class, and encode "host avoids T" as CNF (CaDiCaL/kissat).
  3. Use symmetry breaking via lex-leader on the S-side, or SMS.
  4. Prove UNSAT and emit LRAT, checked with cake_lpr or lrat-check.
  5. Odd n = 23 should follow from n = 22 as before. Verify this, don't assume it.
- **Runtime:** unknown until a pilot. n=19 was small; each step multiplies instance size. Budget 2 h to reproduce n = 21 first, then decide. Abort if n = 21 takes more than 6 h.
- **Certificate:** CNF files, an LRAT proof per instance, and the generator source. An independent checker re-derives the case split.
- **Lean:** there is **no formal-conjectures file for 580**, so we must write the statement ourselves (fidelity risk; the audit must check it). A realistic target is `∀ G on n ≤ 22 vertices, hypothesis → contains every tree with ≤ n/2 vertices`. Lean would check (a) that the reduction is correct (hard, combinatorial) and (b) the LRAT proofs, via `bv_decide`'s checker. Doing (b) at scale needs `native_decide`, which conflicts with our standard-axioms rule. Expect "Lean for the reduction, external LRAT for the cases".
- **Risks:** Land or Rafik may already be at n = 22 (forum frozen, so we cannot tell); the reduction may not scale.

### 2. #366 / #364 (with #366.weaker and #137 k=3), a fast, certified consecutive-powerful search from 10^22 to about 10^28
- **Why:**
  - A hit is a one-line Lean proof: `erdos_366 : ∃ n > 0, (2).Full n ∧ (3).Full (n+1)` (or `erdos_366.variants.weaker`, consecutive 3-full numbers) by `norm_num`/`decide` on explicit factorisations.
  - Small reverse-direction examples exist ((8,9) and (12167, 12168)), so a sporadic forward pair is not absurd, though abc says there are finitely many.
  - The rigorous frontier is only 10^22. The 7.38e28 figure for #364 is explicitly conjectural (OEIS A076445 comments).
- **Algorithm (#366, both directions, plus 3-full/3-full pairs):**
  1. Enumerate every 3-full m ≤ N (m = a³b⁴c⁵, b and c squarefree and coprime; about 4.6·N^{1/3} numbers, so about 1e10 at N = 1e28). Use __int128.
  2. Test m − 1 and m + 1 for powerfulness by early-abort trial division (reject at the first p with p ∥ x), then a square/cube test on the cofactor. With B = N^{1/5}, a cofactor whose primes all exceed B is powerful only if it is a perfect square or a perfect cube.
  3. Estimated cost is about 10^3 small-prime trials per candidate, or 10^13 cheap operations: hours on 11 cores. Use a batch remainder tree if needed.
- **Algorithm (#364):** this needs odd powerful pairs at distance 2 (n ≡ 0 mod 4). Make the Pell/continued-fraction method rigorous:
  1. Cover X² − bd·Y² = ±2b by convergents when 4b < d, and swap the roles of b and d otherwise.
  2. Fall back to direct enumeration when the squarefree cube-kernel is large (balance point B ≈ N^{1/5}, cost about N^{2/5}).
  3. Target a rigorous 10^26 first. This is the engineering-heavy half; do it only if the #366 run goes smoothly.
- **Certificate:** for negatives, the enumeration code plus a count reconciled against the known asymptotic and the A060355 terms below 10^22 (this does not reach Lean). For a hit, the explicit factorisation (Lean, trivial).
- **Risks:** low duplication risk, since the forum is dormant. The value of a negative result is modest ("no example below 10^28").

### 3. #488 (density of multiples), certified for every A ⊆ [2, N]
- **Why:**
  - For fixed A, B is periodic mod L = lcm(A). Write F(m) = |B∩[1,m]| = δm + c(m mod L) with |c| bounded. The condition then reduces to a finite computation: brute force m up to an explicit M_A, plus the bound F(m)/m ≤ δ + C_A/m beyond M_A.
  - It is enough to check primitive A, because dropping multiples only lowers max A and so strengthens the statement.
  - Nobody has posted an exhaustive certified sweep; the existing evidence is heuristic (MalekZ, ~25k systems).
- **Algorithm:**
  1. Enumerate primitive subsets of [2, N] (A051026-sized; N ≈ 40–60 is tractable).
  2. For each A: compute δ by inclusion–exclusion over the antichain, take min_{n ≥ max A} 2F(n)/n against sup_{m>n} F(m)/m with exact rationals, and prune with the trivial bound sup F(m)/m ≤ F-based estimates.
  3. Report the worst ratio found.
- **Runtime:** minutes to hours depending on N; the risk is large L for big primitive sets, which needs a non-periodic bound argument.
- **Certificate:** per-A worst-case (n, m) pair, the ratio, and M_A; an independent checker in a second language.
- **Lean:**
  - Target `erdos_488` restricted to `A ⊆ Finset.Icc 2 N`, i.e. `∀ A ⊆ Icc 2 N, ...` with the FC body copied verbatim.
  - Needs a Lean lemma for the periodic tail bound, plus `decide` over the finite part. For N ≈ 15–20 this is plausibly kernel-checkable with standard axioms; larger N needs `native_decide`.
- **Risks:** low duplication risk; a counterexample is very unlikely, and the value is "bounded verification" only.

### 4. #699 (prime ≥ i dividing gcd(C(n,i), C(n,j))), certified range far beyond n ≤ 10^7
- **Why:**
  - Known structure collapses the search. A counterexample needs a prime-free window (n−i, n] (MaxDKaos), so i ≤ the maximal prime gap below n. It also needs V_i(n) | C(j,i) (Bloom), and the j ≤ 3i/2 and n = 2j cases are already proved.
  - So for n ≤ X only the n just after prime gaps of length ≥ i matter. With prime-gap enumeration up to 10^12–10^13 (segmented sieve, hours) and the finitely many i < gap per n, the remaining checks are tiny.
- **Algorithm:**
  1. Segmented sieve. For each gap (q, q'), every n in (q, q'] and every i ≤ n − q, use Kummer/Legendre carries to check whether some prime p ≥ i divides both binomials.
  2. Bound j via the V_i(n) | C(j,i) criterion and the size bounds (Del Pin / MaxDKaos).
  3. Note that the strict p > i version has the known exception (28, 5, 14), which is a useful regression test.
- **Runtime:** ~a day for n ≤ 10^12 is a guess, so pilot at 10^9.
- **Certificate:** for each surviving (n,i,j), a witness prime p. The reduction lemmas (prime in window ⇒ divides both, etc.) are the real content.
- **Lean:**
  - Witnesses are checkable through Mathlib's Kummer (`Nat.Prime.multiplicity_choose` / `padicValNat_choose`).
  - The statement would be `erdos_699` restricted to `n ≤ X`. Lean can hold the reduction plus a few thousand witnesses, but not the 10^12-wide sieve; that part stays external.
- **Risks:** low duplication risk (thread quiet since Jul 2026), but the result is clearly incremental.

### 5. #475 (Graham's rearrangement), exhaustive for all primes p ≤ 37 (maybe 41)
- **Why:** the problem is "decidable" only below an astronomical p0, but no all-subset small-p verification turned up. It would be a clean statement: "true for every p ≤ 41 and every A".
- **Algorithm:**
  1. Quotient by multiplication by F_p^* (and optionally the A ↦ −A symmetry), giving 2^{p−1}/(p−1) orbits: about 1.9e9 at p = 37 and 2.7e10 at p = 41.
  2. Skip the known-true ranges t ≤ 12 and t ≥ p − 3.
  3. For each orbit representative, run a randomised greedy plus DFS for a valid ordering; this typically succeeds instantly.
- **Runtime:** p ≤ 37 takes hours; p = 41 about a day.
- **Certificate:** the generator, with per-set orderings regenerated on demand. Lean only up to p ≈ 13–17, by `decide` with explicit orderings.
- **Lean:** **there is no FC file for 475**, so we must write the statement (small risk; it's a simple statement).
- **Risks:** novelty. A small-p check may exist in the sequencing literature (Alspach, Ollis, Costa–Pellegrini), so check that before running. The value is low because the gap to p0 is unbridgeable.

### 6. #128 (Erdős–Rousseau), improve 27/1024 by flag-algebra SDP
- **Why:**
  - This is a real numeric partial result with a rational, independently checkable certificate.
  - The target 1/50 is far (Razborov 0.02637; Sarid claims 0.0262).
  - A laptop can run order-7/8 triangle-free flag SDPs (CSDP/SDPA-GMP, Flagmatic-style).
- **Plan:**
  1. Reproduce Razborov's setup ("sparse halves" via flags), then go one order higher.
  2. Round to exact rationals and verify with an independent checker.
- **Runtime:** hours per SDP; the order-8 SDP may hit the 18 GB RAM limit.
- **Lean:**
  - The FC statement (constant 1/50) stays open. A bound like "every ⌊n/2⌋-set > c·n² edges ⇒ triangle, for c = 0.026x" needs a new Lean statement.
  - Checking flag-algebra certificates in Lean is a known heavy lift (it has been done, but takes weeks).
- **Risks:** Sarid is in the same lane; gains may be in the fourth decimal. Medium.

### 7. #64 (Erdős–Gyárfás, $1000), raise the minimal cubic counterexample bound past 34
- **Why:** this is the famous, prized problem in the batch. A clean "no cubic counterexample on ≤ N vertices" with N ≥ 36–40 is a recognisable step: Markström's 30 has stood since 2004, and the forum's 34 is uncorroborated past 28.
- **Algorithm:**
  - Canonical-augmentation generation of cubic graphs (genreg/minibaum style) that prunes as soon as a C4 or C8 appears (cycles are permanent under augmentation), and C16 once n ≥ 16. This is drastically sparser than girth-5 enumeration (8.6e12 graphs at n=34 without C8 pruning).
  - An alternative is an SMS encoding: cubic, no C4/C8/C16, Hamiltonian-free not assumed.
  - Cross-check the counts at small n against sallerk's data.
- **Runtime:** unknown, so pilot. If the C8 pruning works as hoped, n = 36 is plausibly hours and n = 40 days.
- **Certificate:** generator plus counts. SMS can give DRAT plus a separately checked symmetry argument (as in Xia–Szeider). Lean is not realistic for the enumeration route.
- **Risks:**
  - Several "working on it" users, plus a claimed full proof (Duran-Ballester; 135/180 Lean nodes) that would make this moot if accepted.
  - A minimal counterexample need not be cubic, so the result is about a subclass only.

### 8. #743 (tree packing), independent reproduction of n = 12
- **Why:** the n=12 result (kwaczynski, Sep 2026) rests on one implementation, which the author says is "not independently verified" and "reproducible on a laptop over a few days". A second, independently written verifier is a real contribution. It is not new mathematics.
- **Plan:**
  - Write a fresh solver (a different algorithm from theirs, e.g. SAT/exact-cover per tree sequence with memoised isomorphism classes; do not read their code until our result is in).
  - Run all sequences T_2..T_12 up to symmetry.
  - Est. 60–100 M3 core-hours, i.e. 6–10 h wall.
- **Certificate:** an explicit packing per sequence class (each checkable). Lean for the full set is impractical (about 5.9e12 sequences before reduction).
- **Risk:** low that someone else does it first; also low value. n = 13 (10–100×) is out of reach.

### 9. #1160 (g(n) ≤ g(2^m)), extend to m = 12
- **Why:** it is checked for m ≤ 11 by table lookups (Jack, Sep 2026), and Bloom flagged it as "perhaps in range of clever modern computations". m = 12 needs g(n) ≤ g(4096) for every n ≤ 4096.
- **Ingredients:**
  1. A rigorous lower bound for g(4096). Higman's class-2 count gives about 2^{(2/27)m²(m−6)} = 2^{64} at m=12; better bounds come from counting exponent-4 class-2 groups.
  2. Monotonicity on powers of two: g(2^11) ≤ g(2^12) via G ↦ G × C_2, injective by Krull–Remak–Schmidt cancellation. This is cheap and handles the unknown g(2048).
  3. g(n) for n ∈ (2000, 4096) that are cubefree or otherwise in the GAP SmallGroups library.
  4. Explicit upper bounds for the remaining non-library orders (3072 = 2^10·3, 2560, 3584, 2^9·…). This step is the real obstacle and is theory, not compute.
- **Lean:** poor. It depends on group-count tables and GAP.
- **Verdict:** a worthwhile maths-plus-compute attempt with low competition, but F2.

### 10. #850 (three-term Erdős–Woods), re-search to beyond 1.4e12 (reserve)
- **Plan:** reimplement Hercher's radical-hashing search on CPU (11 cores). Matching 1.4e12 is already a check of a single (GPU) source; 10^13 is a stretch.
- **Lean:** a hit would be trivially checkable (three radical equalities), but none is expected.
- **Verdict:** keep as a background lottery ticket.

**Cheap optional background runs** (minutes to hours, near-zero expected value, trivial Lean if they hit): #677 same-k lcm collisions (k ≤ 30, n, m ≤ 10^8 using n+1 | d(d+1)…(d+k−1)); #137 k = 4, 5 powerful products, a by-product of the #366 enumerator.

## Key risks across the shortlist
1. **Duplication with no visibility.** The forum is frozen, and 2026 saw many AI-assisted users run exactly these computations (#580 Land, #583 herong, #743 kwaczynski, #993 n=32). Before each attempt, search arXiv, Zenodo and GitHub for the newest frontier.
2. **Stale database labels.** Five of the 46 are effectively solved (742, 848, 1041, 506, 617 r=5) although the label says decidable or falsifiable. Treat the label as unreliable.
3. **Lean ceiling.** Only hits (examples or counterexamples: #366, #364, #850, #677) give clean Lean proofs of the actual FC statements. Every negative or exhaustive result is a bounded variant, and needs either a new statement (audit for fidelity) or `native_decide` (breaks our standard-axioms rule).
4. **Missing FC files.** 475, 580, 149, 167 and 993 have no FC Lean file in the pinned commit, so we would author the statement ourselves.
5. **Unverified frontier claims we relied on.**
   - A060355 completeness to 10^22, which is the base for #366/#364.
   - The conflicting #7 claims (ω(L) ≥ 9 versus 11,486,475).
   - sallerk's general-cubic n ≤ 34 for #64.
   - Our own estimate of the smallest open case for #1020.
   - Each of these must be re-checked at the attempt's status-check stage.
