# Master shortlist (merged from triage/*.md, 2026-11-29)

The intake statuses are stale. Already solved or actively claimed, so skip: 742, 848, 1041, 506, 617(r=5), 1011, 934, 82, 371, 431, 952, 970, 689, 306, 341, 985, 655, 654, 1084, 1207, 1133, 1150, 521, 260, 670, 827(k=4), 604, 510.
Forum posting on erdosproblems.com is currently suspended site-wide, so recent results may be invisible. Every attempt re-checks arXiv and GitHub.

## Batch 1 (launched)
| # | Problem | Attack | Why |
|---|---|---|---|
| 85 | C4-free min-degree f(n): is f(49) < f(48)? | SAT + symmetry breaking; table for n ≈ 40–60 | 0 computation posted; a result either way |
| 902 | Schütte tournaments: smallest S_4 tournament (best known: 67, Paley) | SAT/sweep over circulant tournaments on Z_N, N < 67; then local search | 4 comments, no computation posted |
| 366/364/137 | Consecutive powerful / 3-full numbers | Enumerate 3-full numbers to ~1e28 and test neighbours (rigorous frontier 1e22) | Any hit settles it in Lean; otherwise a new verified range |
| 1073 | Composite u dividing n!+1: is A(x) ≤ x^{o(1)}? | Elementary power-saving bound (prime factors > n ⇒ n < √u) + extend A256519 | 0 comments, nobody working on it |
| 103/99 | Min-diameter unit-separated point sets: h(n)→∞? Must optimisers contain a unit triangle? ($100 for a counterexample to #99) | Exact triangular-lattice search (ILP/clique) n ≤ ~150 + basin-hopping off-lattice | ~0 activity |

## Reserve (next batches)
488 (certified primitive-set sweep), 475 (Graham rearrangement p ≤ 37), 699 (sieve to 1e12), 580 (SAT n = 22–23 with LRAT), 1088 (f_d(4)), 661, 653/959, 273 (covering-system search), 585, 84, 813, 1016, 1159, 1055, 385/430, 128 (flag algebras), 64, 743 (cross-check), 1160.

## Results log
- **#902: PARTIAL.** No Cayley S_4 tournament on any group of odd order 47–65 (16 groups); QR_67 is the unique S_4 circulant on Z_67. The cyclic part confirms Fisher 1996 / Wilder 2026; the non-cyclic groups and the uniqueness appear new. Audit running.
- **#1073: PARTIAL.** Strong heuristic plus data suggest A(x) ~ 18.8·√x/(log x)², i.e. the answer is likely NO. Terms computed to 10^12 (29,985; OEIS had 719). Lean: A unbounded plus Wilson-type lemmas. The upper bound is weak. Possible OEIS b-file submission (needs the user's OK).
- **#475:** launched.
- **#366/364/137: PARTIAL.** Verified to 10^31 (previously 10^22): only (8,9) and (12167,12168). Cross-checked against OEIS A362973 counts. Lean proves the test lemmas. Expected negative; modest. Not yet audited.
- **#103/#99: PARTIAL.** Lean: a free point ⇒ h(n) = ⊤; rigorous h(8) = ⊤. Census of n = 4..50 best configurations (all n ≥ 10 contain a unit triangle; half have free points, half are rigid). Exact lattice table and rational upper bounds. Numerical beyond n = 8. Not audited.
- **#902 AUDIT: CONFIRMED** (independent DFS; all 16 groups; certificates sound). Novelty caveat: Z67 uniqueness may be implicit in Fisher 1996, so say 'certifies' rather than 'new'. The non-cyclic orders 55/57/63 appear new (modest).

## Significance-first batch (from triage/formal-conjectures-other.md)
- Launched: Kourovka 20.51 (MacHale: odd t > 3 as k(G) for non-abelian odd-order G); Berndt et al. Conj 1.1 (S(k) > 0).
- Queue, in order: union-closed constant (certify Liu's 0.38271 and push past it); Gowers–Long F(n) ≤ n^{3/2} (exact small F(n) by SAT); Green 14 (W(3,r) ≥ 2r² colourings); ETP 677→255 (finite magma search, background); Sidon autocorrelation lower bound; Fox–Kleitman SAT; Catch-Up game.
- Swept by others in 2026 (avoid): WrittenOnTheWallII (58/65 solved), OEIS (AlphaProof Nexus), no-three-in-line race, AME quantum states, Steiner t ≥ 6.
- **#475: PARTIAL (a replication).** Every prime p ≤ 41 verified (strong form), with an independent re-checker; this replicates Wilder 2026 (unrefereed). Lean: p ≤ 11 via decide +kernel. Next would be p = 43 (about 10 h).
- **Berndt S(k) > 0: NO PROGRESS.** Prior work exists: Fraser 2026 (GitHub) has the same upper bound, positivity beyond an ineffective threshold, and a check to 6e6. Gap: an explicit threshold ≲ 1e7. Our identities S(k) = 8Σs(j,2k) − 4Σs(j,k) may be new (not checked).
- **Union-closed: ALREADY SOLVED ELSEWHERE.** Costa–Sadhu 2610.02295 and Jiang 2609.08291 certify and improve the constant to 0.382885, at the method's ceiling C*. Ours is an independent re-certification; three richer relaxations fail to beat C*. Lean: the reduction, the ceiling and the Bernstein certificates. The FC entry c6a_lower_bound_improved appears settled (reporting upstream needs the user's OK).
- **Lesson (2026-11-29):** curated public lists (Erdős, formal-conjectures, Tao's constants) are being raced. 3 of 9 picks were already taken by 2026 AI-assisted work. Shift sourcing to less-raced places: open-questions sections of recent papers, Kourovka, Open Problem Garden, MathOverflow.

## Less-raced batch (triage/less-raced.md)
Kourovka is heavily raced too: about 35 of the 150 problems in the 21st issue were solved in 2026. Launched: L3 (the last open 5-vertex case of F_e(3,3;H)), L4 (an 8-chromatic 2-planar graph?).
Queue: L5 (Robinson's Ψ conjecture, GAP sweep), L6 (RP⁵ minimum vertices: 24?), L7 (Milojević–Sudakov, p ≤ 1/3), L9 (icosahedron with rational points; filler), L1 (Kotzig K_64 perfect starters; background), L2 (Folkman F_e(3,3;4) on G127; background), L8 (all-even point sets).
- **#580: PARTIAL, NEW.** Certified n ≤ 23 (previously n ≤ 21, Marshall Oct 2026). Vertex form; 434 SAT instances, dual-certified (cake_lpr LRAT + drat-trim DRAT); 57 encoding tests plus an independent encoding for n ≤ 13. Pushing to n = 24–25. Needs an audit.
- **Kourovka 20.51: PARTIAL, NEW.** Reduced to prime t (Lean); every odd t ≤ 1e10 attained (2 independent programs); infinitely many prime t via Iwaniec 1974; lower density ≥ 0.935; conditional full theorem in Lean; t ≤ 200 unconditional in Lean. A full proof needs Conjecture-F-type primes. Audit launched.
- **Folkman F_e(3,3; co-(P2∪P3)): CLAIMED SOLVED (non-constructive).** Exists, via an elementary lemma plus Reiher–Rödl's girth Ramsey theorem (2308.15589 Thm 1.6). Also: an r-colour iff-K4-minor criterion and the full 5-vertex classification. Lean is conditional on the Reiher–Rödl hypothesis. Audit launched (risk: folklore).
- **#85: PARTIAL.** For n = 49: any δ ≥ 7 C4-free graph has exactly one degree-8 vertex and lies in 17 core cases plus 3 stalled cases (DRAT-checked, resting on hand lemmas). For n = 46: 7-regular, a triangle-configuration structure; one case stalled. New observation: f(46), f(49), f(51), f(53) are all open and each could break monotonicity. Undecided.
- **RP⁵/RP⁶: ALREADY SOLVED ELSEWHERE.** Chang arXiv:2610.25171 (min 24 for RP⁵; unrefereed, Codex-assisted); Kolosov's 44-vertex RP⁶ (Sep 2026). Possible follow-up: an independent audit of Chang's computation.
- **Folkman AUDIT: proof CONFIRMED, novelty DISPUTED.** The general criterion is in Wigderson's PCMI 2025 notes (Reiher–Rödl). Ours is a bridging observation settling a named open problem: worth a 2–3 page note plus emails to the posers (needs the user's OK).
- **Kourovka 20.51 AUDIT: maths CONFIRMED, novelty corrected.** Buckley–MacHale 2013 already have the family and a check to 1e7; Left to Solve has a Lean reduction (Nov 27). New here: 1e10, the Iwaniec infinitude, density ≥ 0.935.
- **Milojević–Sudakov: PARTIAL, NEW.** The good-p set is closed under products (Lean); reduction to (1/6, 1/3] (Lean); new good values 3/11, 2/7, 3/10, 5/17, 7/23 from MMS cases; a computer-assisted proof for ≤ 9 weights (exact certificates plus an independent checker). Raced (First Proof P3). Needs an audit.
- **Icosahedron (MO 452847): ALREADY SOLVED ELSEWHERE.** Levit arXiv:2611.11577 (Nov 8 2026; answer NO, Lean-checked, Codex/Claude-assisted). Even individual MathOverflow questions are being raced.
- **Milojević–Sudakov AUDIT: maths CONFIRMED.** Product closure and the reduction are already in First Proof 3A (ProofCouncil). New: m = 8, 9 certificates (Barritz did ≤ 7), MMS-derived good values. Checker gap patched.
- **ETP 677⇒255: PARTIAL.** Lean fibre-reduction lemma (possibly folklore): a minimal counterexample has no quotient onto an idempotent base. Certified exclusion over B31 bundles: fibres 2–4 fully DRAT-verified; 5–6 partial. Beyond Reinke's Nov 2025 report. Crowded (ICARM database, order 12 in progress).
- **#580 UPDATE: n ≤ 25.** n ≤ 23 SAT-only; n = 24, 25 SAT for 550/551 trees plus Bazgan–Li–Woźniak Thm 4 for P12. Dual-certified (LRAT + DRAT). Audit launched.
- **Track A (formalise solved Erdős problems): EXHAUSTED.** plby/lean-proofs and lefttosolve2 cover nearly all 186. Pivot: freshly posed (Oct–Nov 2026) problems with finite or constructive full-solution potential.
- **Kotzig K64: PARTIAL.** Symmetry bound: any perfect 1-factorisation of K64 has ≤ 63 automorphisms (Burnside part in Lean). Calibrated cost model: about 1,500 core-years for the Wolfe–Pike method. Negative non-exhaustive runs. Side result: a non-abelian (Z13⋊Z3) starter gives a P1F of K40 (possibly first non-abelian example; unchecked).
- **#580 AUDIT: CONFIRMED n ≤ 25 (vertex form), appears new.** Fixes applied. Outreach target: FC PR #7133 / erdosproblems forum (needs the user's OK).
- **Fresh triage done** (triage/fresh.md). Fresh arXiv problems are swept daily by AFTD and lefttosolve2. Launched: F2 five sages (2610.33032), F1 non-reconstructible signed graphs (2611.13901), F3 covering-number Vizing generalisation (2611.15599).
- **All-even: ALREADY SOLVED ELSEWHERE (main target; 316-pt counterexample by byigitt, GPT-6.2-assisted, 2026-11-27).** Ours: a SMALLER 164-point counterexample (T-symmetric), plus an explicit planar non-rigid set; the half-turn obstruction is in Lean (no all-even set has a half-turn symmetry); exhaustive negative boxes ≤ 6×5×5; the weak conjecture is still open. Unaudited.
- **2-planar χ: PARTIAL.** No 8-chromatic 2-planar graph on ≤ 14 vertices (Gallai joins plus exhaustive search); optimal 2-planar graphs with ≤ 30 faces are 6-colourable; P13: the unique 13-vertex example reaching Plummer–Toft equality (possibly new versus DHHKN 1603.06722). Every not-2-planar verdict rests on one enumerator, so it needs an audit. The f = 32 run continues in the background.
- **Covering-Vizing (2611.15599): ALREADY SOLVED ELSEWHERE** one day earlier: lavidal/SolvedConjectures (Lean disproof, 4×7 circle-metric counterexample), re-checked independently. Follow-up launched: the graph distance-k domination version (unasked).
- **Šoltés fraction > 4/5: NO PROGRESS.** Exhaustive search to 9 vertices; symmetric port constructions miss (closest Δ = +99 on PG(2,4)); Lean statement plus kernel-checkable tooling ready. Needs a census of 5- or 6-valent girth-7–8 symmetric graphs (GAP).
- **2-planar AUDIT: nothing refuted.** An independent checker confirms the not-2-planar verdicts; P13 is not in the literature (expert check advised).
- **Signed reconstruction: n = 8 SETTLED (all reconstructible).** Answers Bondy–Mercier's 8-vertex question; any counterexample needs n ≥ 12. Weak-iso variant: 7,085 counterexamples (one pair in Lean). Audit launched.
- **Signed reconstruction AUDIT: CONFIRMED** (independent full recomputation). The Bondy–Mercier 8-vertex question is answered: no counterexample.
- **Distance-r Vizing (graph follow-up): PARTIAL.** Certified small ranges; packing bound plus monotonicity in Lean; any counterexample needs a large factor. Single implementation, not audited.
- **Group testing 329: NO PROGRESS** on the open question. Side result: a Lean kernel proof of A(11) ≥ 328 (first machine-checked; about 45 min).
- **Five sages: NO PROGRESS** (unresolved; heuristics lean NO). Lean statement, checker and the 4-symbol control.
- **#580 m = 13: stopped as infeasible** (71/1301 trees dual-certified; claim stays n ≤ 25). New streaming certification pipeline plus build provenance. INCIDENT: the first watchdog version paused the user's blocks.py job for about 8 min; now restricted to our own binaries.
- **Five sages round 2: unsettled.** The cube tree is about 10^13–10^14 CPU-seconds; a 45 CPU-hour portfolio found no answer. Needs a cluster or new maths. Parked.
- **Fresh-72h sweep: no full answer.** PCHP (2611.38955): no counterexample up to n ≤ 9 (exhaustive) and structured families to n = 24; YES for ≤ 2 cycles; Lean statement plus the n = 3 case. Side checks negative. New racers: incrediblecrab/armchair-mathematics, WSGMReallyAi, tomato414941. (The 'public repo' warning was a false alarm: authenticated code search shows the owner's private repos.)
- **Milojević–Sudakov ROUND 2 (2026-12-02): still PARTIAL.**
  - m = 10 is certified: 195,675 nodes, and the patched independent checker accepts it in 24 minutes.
  - 44 good p in (1/6, 1/3) from the colouring criterion plus the MMS cases for k ≤ 7. 21 of them are exact; 23 rely on Hartke–Stolee's CPLEX runs.
  - No interval: local arguments are ruled out by the zero-slack example.
  - Lean: holdsWith_mul and ratio_of_sixth_third. Paper: milojevic-sudakov/paper/main.pdf (6 pp).
- **Distance-r Vizing ROUND 2 (2026-12-02): PARTIAL.**
  - The 87 r = 3 pairs are solved by integer programming at zero gap; all have optimum 9.
  - New "profile method": certifies the inequality for a fixed G against ALL partners H with γ_r(H) ≥ m.
  - Counterexample needs |factor| ≥ 14 (r = 2) or ≥ 17 (r = 3, 4).
  - Cycle results.
  - Lean: distVizing_path (path factor, all n, r) and the averaging bound; standard axioms only, verified.
  - Paper: covering-vizing-graph/paper/paper.pdf (6 pp).
  - AUDIT CONFIRMED (audit2/AUDIT.md): independent Python re-implementation agrees on 24 cases; the reduction is valid; 5 ILP pairs re-solved by SAT. Fixed a use-after-free on the inconclusive path and softened the control wording.
- **Erdős #85 ROUND 2 (2026-12-02): NEW VALUE, AUDIT CONFIRMED (audit2/AUDIT.md; CaDiCaL re-solve, symmetry breaking proved sound, positive controls).**
  - Claim: f(46) = 7, i.e. R(C4, K_{1,39}) = 46. It was 46 or 47 in DS1.18 and Boza v2.
  - Proof: hand lemmas, then two SAT cases with DRAT checked by drat-trim; the 3-triangle case relies on symmetry breaking.
  - f(49): 52 of 126 sub-cases certified UNSAT (about 50–100 CPU-hours left).
  - f(51) and f(53): no witness found.
- **Kourovka 20.51 ROUND 2 (2026-12-02): PARTIAL.**
  - Verified to 3.2·10^11 with two independent programs, byte-identical in all 31 chunks.
  - Density ≥ 0.9434.
  - The prime-n version (H1) holds to 10^10.
  - Buckley–MacHale Problem 7, read literally, is false (n = 21; every n ≡ 21 mod 30). Hand-checked; in Lean.
  - Paper: kourovka-20.51/paper/main.pdf.
- **2-planar χ ROUND 2 (2026-12-02): PARTIAL.**
  - Theorem B: f ≤ 32 done; f = 34 needs about 10^6 CPU-s.
  - New edge lemma: at most 5n−11 edges for n ≤ 19 (pentangulation dual argument; hand-checked).
  - New Theorem A′: no 2-planar graph with α ≤ 2 on n ≥ 15.
  - n = 15: the a = 2 case is done; a = 1 and the connected-complement case are open.
  - Paper: two-planar-chi/paper/paper.pdf (7 pp).
  - Full re-check DONE: all 156 distinct obstructions agree under the second enumerator (155 Python, 1 C port; the C port matches Python on 182 graphs).
- **M–S × MMS bridge (2026-12-03): NEGATIVE.**
  - Fan–Chen (2611.41040) claims MMS for n ≥ 4k, which gives (0, 1/4] ⊂ G. That is MS's own corollary (and FC Cor. 5.2); Fan–Chen is plausible, no gap found, unrefereed.
  - Extension to (1/4, 1/3] fails as posed: restricted MMS = MMS, and pointwise MMS fails for 3k < n < N_k (N_k/k → 3.148), so the colouring route caps at about 0.318. Fan–Chen-type moments cap near 0.27 (numerical).
  - The paper is being updated to cite Fan–Chen and reframe around (1/4, 1/3]. Details: milojevic-sudakov/MMS_BRIDGE.md.
- **Erdős #734 (Erdős–Purdy PBD) 2026-12-03: NO PROGRESS.**
  - No construction or impossibility proof; our obstructions are subsumed by Davis (itsdavis.com, Nov 2026) and Blokhuis–Szőnyi–Wilbrink.
  - Heavily raced. Lean basics and a C checker remain in erdos-734/. No paper.
- **Erdős #195 (2026-12-03): PARTIAL (obstruction).**
  - Ho's ℕ method proves a stronger "symmetric-centre" (SC) property. No listing of ℤ satisfies SC for any binary designation, so Ho-type constructions cannot work for ℤ.
  - Lean: Erdos195.Designation.no_SC_listing, standard axioms only.
  - Still open; unclaimed as of 2026-12-03. No paper.
- **#85 f(49) progress (2026-12-03 08:40):** 100/126 one-degree-8 cases certified UNSAT (streamed LRAT), plus the ≥2-degree-8 case.
  - If all are UNSAT: f(49) = 7 (and f(48) = 8, so f is non-monotone at 48→49), R(C4,K1,42) = 49. A witness would instead give f(49) = 8.
  - Scheduler PID 70968 running at ≤3 threads; ETA 3–6 days, or much less with more cores.
- **Soltész MO 210811 (2026-12-03): PARTIAL (evidence).**
  - No minimally t-tough graph with t ≤ 1/2 and δ ≥ 2 on n ≤ 12 vertices. n ≤ 11 by two independent methods with exact count agreement; n = 12 by one method (110.6M graphs).
  - Lemmas: witness-set components; leaf blocks have ≥ 7 vertices, so any counterexample with a cut vertex needs n ≥ 13.
  - Lean statement plus the ε = 1/2 reduction. Open, unclaimed. No paper.
- **Tamura–Shafer (2026-12-03): NEW, AUDIT CONFIRMED.**
  - P(S) ≅ P(T) implies S ≅ T for all |S| ≤ 7. Two independent C programs plus an independent auditor's code; self-duality brute-forced; invariants tested for equivariance.
  - Paper: tamura-shafer/paper. Race: kogaion lists it as a candidate; a Zenodo user is working through Lyapin's list.
- **Erdős #719 (Erdős–Sauer, r = 3), 2026-12-03: PARTIAL / REPLICATION.**
  - Independent LRAT-certified proof for n ≤ 8 (no Turán tables or Parker needed); Zeraoulia's n ≤ 9 re-derived.
  - n = 10 reduced to S(10,88,5) and S(10,91,6); SAT runs unfinished (stop at 16:00).
  - Annealing found no counterexample at n = 10, 11. Still open; no paper.
- **Tamura–Shafer round 2 (2026-12-03): AUDIT CONFIRMED (audit/AUDIT2.md, all 7 claims); paper v2 written.**
  - Order 8 settled for all non-3-nilpotent S: 22.5M classes, two independent programs, counts match OEIS.
  - Theorem (all orders): 3-nilpotent S with row/column-monochromatic tables are globally determined.
  - Negative: singletons are not intrinsic in P(S) (order-5 example).
  - Frame certificate independently re-proves the order-7 3-nilpotent part.
  - Order 8 remains open only for 3-nilpotent, non-monochromatic S.
