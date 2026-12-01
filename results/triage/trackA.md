# Triage: Track A (Lean proofs of Erdős problems solved informally but not yet in Lean)

**Date:** 2026-11-30.

**Pool:** `trackA_candidates.json`, 186 problems. The snapshot marked each one solved/proved/disproved, with an FC statement and no recorded Lean solution.

**Scratch location:** /tmp/trA_dl. It was not kept.

## Bottom line

**The pool is exhausted.** After re-checking (data below), **none of the 186 problems is a clean "first Lean proof" target for us**. The table below accounts for every problem. Only two items survive as things we could plausibly be first to finish:
- the Erdős 92 main question (assembly work);
- the "all A" form of Erdős 402 (hard).

Everything else is either already formalised or far beyond a laptop-day. A ranked list of the 15 residual items follows. It is honest about novelty: most are "statement bridges" with essentially no novelty.

**Recommendation:** stop spending agent time on Track A as defined. Points to note:
- If we want the Lean-certified scoreboard effect, the **Erdős 92 assembly is the only quick win** (rank 1).
- Otherwise put effort into Track B (open problems) or less-swept sources.
- The FC "research solved" variant pool (about 1,160 statements without `formal_proof`) has also been swept. lefttosolve2/open-math-agents has proof files for all but about 120 of them, and the remainder are mostly deep analytic results or heavy computations.

## Sources checked (2026-11-30)

1. **teorth/erdosproblems `data/problems.yaml`** (raw, current).
   - 119 of the 186 now read "(Lean)".
   - 67 remain "unformalized".
2. **google-deepmind/formal-conjectures main** at `77fb06a` (2026-11-30).
   - The 67 FC files are unchanged from our pinned copy.
   - Some have `formal_proof` links (304, 494, 504, 882, 1005, 1079 variants).
   - Searched issues and PRs per number (GitHub search API).
3. **plby/lean-proofs** at `8822f7d` (2026-09-15). Checked `src/latest/ErdosProblems/*`, `ComparatorChallenges/*.json` and `ErdosProblems/PROGRESS.md` (snapshot 2026-08-27).
   - 57 of the 67 are "Formalized … with a Comparator setup".
   - Caveat: plby proves *its own* challenge statements, which sometimes differ from FC's (see below).
   - Caveat: the repo has **no licence file**.
4. **lefttosolve2/open-math-agents** (pushed 2026-11-30). This is a CI-checked registry of proofs against pinned FC declarations, with about 17k top-level proof files plus reduction trees.
   - It covers most FC statements, including several the other sources miss (108, 143.i, 1079, 1070.ii, 436.two_two, 387 via R1, 186 via R1, 210 parts, …).
5. **erdosproblems.com pages** for 81, 96, 97, 108, 131, 143, 216, 293, 348, 436, 504, 575, 599, 857 and 1079. Several link external Lean proofs.
6. **GitHub code search** for `Erdos<n>` and `erdos_<n>`. Hits include:
   - rjwalters/lean-genius;
   - daedalus/alphaproof-nexus;
   - IamMikeHelsel;
   - star7js/erdos-lean;
   - mbucic4/erdos-szemeredi-sunflowers;
   - xccElephant/justin-sun-prize-lean;
   - DanDaDaDanDan/lean;
   - mavis-codee/erdos-504-lean;
   - plby/Erdos90.
7. **openai/math tree:** Erdős 304 `upper_bound` is there (ShortEgyptian) and FC already links it.
8. **arXiv** API and abstracts for Bucić–He–Lee (2610.26686), Geneson (2609.25107) and KLL (2502.09539).

Not done: Zenodo, OEIS and MathOverflow. Every candidate was already settled by the sources above.

## Where each of the 67 "unformalized" problems actually stands

| Problem(s) | Status found |
|---|---|
| 4, 67, 69, 79, 92 (strong form only), 118, 186, 207, 210, 245, 294, 297, 321, 346, 360, 372, 494 (2k variant), 549, 570, 578, 587, 591, 603, 633, 652, 656, 697, 721, 722, 732, 771, 800, 822, 832, 833, 834, 882, 903, 910, 980, 999, 1005, 1024, 1042, 1064, 1069, 1079 (strict/Bondy form), 1081, 1115, 1130, 1140, 1164, 1165, 1166, 1198 | plby Comparator-formalised (own statements) |
| 387 | plby HEAD `not_erdos_387` is **conditional** (sieve-error hypothesis). lefttosolve2 has reduction R1 with both H1 and H2 proved, so it is done there. |
| 402 | plby proves `|A| ≤ 7000` and `|A| ≥ N₀` (non-explicit). The FC statement for **all** A is not closed anywhere; lefttosolve2 trees are in progress. (Rank 2) |
| 81 | N0zoM1z0/erdos-81, linked from erdosproblems.com. The FC main is still tagged open, and FC PRs exist. |
| 96, 97 | lkruer/erdos-96-97-proof, linked from erdosproblems.com. |
| 108 | lefttosolve2 `proofs/Erdos108.erdos_108.lean`. FC restated it as a negation in PR #8227, merged 2026-11-23. |
| 131 | theofilxeff/erdos_131, linked from erdosproblems.com. |
| 143 | parts.i: lefttosolve2 `proofs/Erdos143.erdos_143.parts.i.lean` and DanDaDaDanDan/lean `Erdos143.lean` (2,020 lines, no sorry). parts.ii disproved: mapice/erdos-143-candidate-disproof. |
| 304 | openai/math ShortEgyptian (FC `formal_proof` link). |
| 504 | Main and endpoint: mavis-codee/erdos-504-lean (FC PR #8189, open). Szekeres bounds: ToshiDad. `variants.sendov` is a disputed tag (#8742). |
| 599 | **Not complete anywhere.** plby says "Solved; no complete Comparator setup" and has a partial `Erdos599/` development. lefttosolve2 has fragments. Aharoni–Berger is about 60 pages: very hard. |
| 857 | Bucić–He–Lee (arXiv 2610.26686, Oct 2026) ships its own Lean proof (mbucic4/erdos-szemeredi-sunflowers). FC PR #8493 restates the problem. |

Also checked outside the pool: 216 (Horton) is done by star7js and IamMikeHelsel; 348 (Geneson 2026) has about 6 Lean repos; 575 has FC PR #7024 linking a proof. 293 is not settled: only partial predicates (PR #6842) exist, and the growth question is still "estimate".

## Ranked residual list

Columns:
- **Nov.** = novelty for us (first full Lean proof of the FC statement?).
- **Diff.** = estimated difficulty in agent-days.

| # | Problem / FC decl | What is missing | Informal solution and reference | Plan | Diff. | Nov. | Already-formalised check |
|---|---|---|---|---|---|---|---|
| 1 | **92**, `erdos_92.variants.weak`. This is the *main* question "is f(n) ≤ n^{o(1)}?"; FC has no `erdos_92`. | The glue. Nobody has closed the FC decl. | Disproved via the unit-distance disproof (Erdős 90; ABGLSSTW 2026, Sawin arXiv 2605.20579): n^{1+c} unit distances infinitely often. Peeling a point of minimum unit-degree gives f ≥ n^c. | Combine two pieces: **(a)** lefttosolve2 `reductions/Erdos92.erdos_92.variants.weak.R1.lean`, with H2 already proved in `proofs/…weak.R1.H2.lean`, Apache-2.0; **(b)** H1 from plby/Erdos90 `erdos_unit_distance_conjecture_false`, which is exactly H1 up to `unitDist` vs FC `unitDistNum`, sorry-free, and FC-linked. Write the `unitDist ↔ unitDistNum` bridge and build on a v4.33 toolchain (plby's pin). | 0.5–1 | Low–med. It would be the first complete closure of 92's main question, but it is pure assembly. | Not in FC. Not in plby (plby proves only `.strong`). lefttosolve2 has R1 open with an H1 sub-reduction in progress, so **race risk is high**. plby/Erdos90 has **no licence**: depend on it, don't vendor it. |
| 2 | **402**, FC `erdos_402` (Graham's gcd conjecture for **all** finite A) | The middle range 7000 < \|A\| < N₀. plby's N₀ is non-explicit. | Balasubramanian–Soundararajan 1996 (full proof). | Either make plby's large-n argument explicit enough to get N₀ ≤ 7001, or formalise B–S directly. plby has 8k lines of infrastructure but no licence. | 3+ | Med | plby partial. lefttosolve2 trees in progress (`erdos_402.R2.*`). |
| 3 | **599** Erdős–Menger, `erdos_599` | Everything | Aharoni–Berger, Invent. Math. 2009 (about 60 pages, infinite combinatorics). | Not feasible in a day. | 10+ | High | plby partial (not Comparator-complete). lefttosolve2 fragment `aharoni_berger.R1.H1`. |
| 4 | **186**, FC `erdos_186` (log F / log N → 1/4) | An FC-exact bridge | Pham–Zakharov + Bosznay | Take logs of plby's two big-O bounds. | 0.25 | ≈0 | Done in lefttosolve2 (R1 H1+H2). |
| 5 | **67** (EDP), FC `erdos_67` (f valued in `({-1,1} : Finset ℝ)`) | A coercion bridge | Tao 2016 | Coerce plby `erdos_67` (f : ℕ → ℤ). | 0.25* | ≈0 | Not in lefttosolve2 under this name. *Needs the plby 437-file development on its v4.33 toolchain. |
| 6 | **697**, parts.i and parts.ii | Bridge | — | plby `erdos_697` is literally the conjunction of both parts. | 0.1 | ≈0 | Not in lefttosolve2 under these names. |
| 7 | **822**, `erdos_822` | Bridge | — | plby states `True ↔ …`. | 0.1 | ≈0 | Not in lefttosolve2 under this name. |
| 8 | **980**, `erdos_980` | Bridge | — | Match plby `leastKthPowerNonresidue` with FC `residueSum`. | 0.25 | ≈0 | Not in lefttosolve2. |
| 9 | **210**, parts.i and parts.ii | Bridge | Green–Tao; Csima–Sawyer | — | 0.25 | ≈0 | Done in lefttosolve2. |
| 10 | **360**, `erdos_360` (Θ with `answer(sorry)`) | Supply the answer and bridge | Alon–Erdős, Vu, … | Use plby's `resolutionScale`. | 0.5 | ≈0 | lefttosolve2 R1 tree mostly done. |
| 11 | **722, 207**: Steiner systems and Keevash-type results | Definition-equivalence bridge | Keevash; Kwan–Sah–Sawhney–Simkin | Bridge plby `TripleSystem`/`IsSteinerSystem` to FC `IsBlockDesign`. | 0.5–1 each | ≈0 | lefttosolve2 partial (207 R1.H1). |
| 12 | **1165** (`answer(sorry)`, probability) | Answer and bridge | Hao–Li–Okada–Zheng | plby gives `if r = 3 then 1 else 0`. | 0.5 | ≈0 | lefttosolve2 partial. |
| 13 | **1079** FC main (≥ ex(n;K_r), non-strict) | Equality case beyond Bondy | Bollobás–Thomason 1981 | Turán uniqueness in Mathlib plus Bondy. | 1 | Low | **Done** in lefttosolve2 (`proofs/Erdos1079.erdos_1079.lean`). Listed only for completeness. |
| 14 | **504** `variants.sendov` | — | Sendov 1993/95 | **Do not attempt.** FC issue #8742 says the general lower bound is unproved in the source, so the "research solved" tag is wrong. | — | — | — |
| 15 | **293** (not in the pool; no FC theorem yet) | Statement and proof of log log v(k) ≫ k, v(k) ≤ k·c₀^{2^k} | van Doorn–Tang; Bloom–van Doorn expository note | We would have to write the statement. The upper bound is elementary; the lower bound follows the note. | 2–3 | Med | DanDaDaDanDan/lean has an `Erdos293/` development (unchecked, looks substantial). FC PRs #6842 and #476 cover predicates only. Check DanDaDaDanDan first. |

## FC fidelity notes found along the way (cheap and useful; not Lean solutions)

- **`erdos_150.variants.erdos_nesetril`** (`¬ ∀ m, c(3m+2) = 3^m`) is refuted at m = 1 by C₅, which has 5 > 3 minimal cuts. The FC statement does not capture the substantive question, which is the asymptotic one refuted by Gaspers–Mackenzie. lefttosolve2 already has a proof file.
- **`erdos_494.variants.product`** is trivial: B = ωA with ω³ = 1 keeps all 3-products. The intended counterexample is surely "up to the obvious symmetry". lefttosolve2 already has a proof file.
- FC status mismatches already have open PRs or issues: 81, 96, 143 (#8183), 348 (#7540), 857 (#8185/#8493) and 504 (#7504/#7541).
- teorth `formal_status` lags far behind plby and lefttosolve2. It apparently tracks only FC `formal_proof` links, so "unformalized" in the yaml is not evidence that no proof exists.

## Lesson for the pipeline

For Track A, the mandatory pre-check must include **plby/lean-proofs (PROGRESS.md and Comparator JSONs)** and **lefttosolve2/open-math-agents (`proofs/` and `reductions/` trees)** as well as FC and teorth. Between them they cover over 95% of FC "research solved" declarations as of 2026-11-30.
