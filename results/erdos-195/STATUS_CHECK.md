# Erdős #195: status check (2026-12-03)

**Verdict: OPEN.** We found no solution or claim in either direction for the ℤ 4-AP case. All checks were read-only (curl and gh).

## Statement
- **erdosproblems.com/195** (curl, 2026-12-03): "largest k such that in any permutation of ℤ there must exist a monotone k-term AP".
  - Geneson [Ge19]: k ≤ 5. Adenwalla [Ad22]: k ≤ 4.
  - Comments (0), proof claims (0) ("No proof claims have been submitted yet").
  - Posting is suspended site-wide.
  - Reactions: "currently working on": Terrez1000, VPendyala; "open to collaboration": Adenwalla, VPendyala.
- **Order type:** one-sided listings, i.e. bijections ℕ → ℤ.
  - Adenwalla §1 defines them this way and treats doubly infinite permutations as a separate open question.
  - FC `ErdosProblems/195.lean` uses `f : ℕ ≃ ℤ`. PR #5808 (merged 2026-09-12) fixed the quantifier. The file is still `research open`; last change 2026-10-14.
- **#196 (ℕ)** is answered negatively: Ho, arXiv:2609.12780 (11 Sep 2026, v1); Kohlmeyer–Kruer Lean proof (proof claim of 2026-09-14). teorth/erdosproblems lists 196 as "disproved (Lean)" and 195 as "open" (data of 2026-12-01).

## Race sources checked
- **lefttosolve2/open-math-agents** (pushed 2026-12-03). It only formalizes the known bounds (`variants.leq_5_bound`, `leq_4_bound`; PRs of 11-26 to 11-30, #147898 open). No PR targets `erdos_195`.
- **formal-conjectures PRs:** #1699 (adds the problem), #2530 and #3055 (variants only, closed), #5808 (quantifier fix). None claims the main problem.
- **AFTD** (rainwangphy/aftd-platform): nothing on 195 or 196.
- **TRBF/kogaion:** `problems/monotone-ap-permutations-of-z/` is STALLED (2026-11-27), with the comment "nothing bears on whether k = 3 or 4". SAT/DRUP: bounded lag λ ≤ 4 is impossible.
- **GitHub code search:**
  - Roma-Shem/erdos-195-partial-results (2026-11-26): Lean Theorems A, A′, A″, C. Only the shape (−(2s+t), −s, t, 2t+s) is left. Explicitly open.
  - Alex-lop: three Lean repos plus an overview paper (11-12/11-16): "Both problems are open".
  - Other hits are stubs or statement-only: rjwalters/lean-genius, ryantuck/erdos-ai, vibemathing, TheJustinSunPrize/awards#424, userfypp/loose-ends ("descartado", i.e. discarded).
- **arXiv:**
  - Ho 2609.12780: v1 only, ℕ only.
  - Thompson 2609.13350: v1. "These results do not determine whether every enumeration of the integers contains an ordered four-term AP."
  - Geneson 2608.12604: v1.
  - Date-sorted searches find nothing newer that touches ℤ.
  - The Semantic Scholar citation query for 2609.12780 was rate-limited. Citations of Adenwalla list only Ho, Thompson, Kasel, Geneson, 2605.29011 and Adenwalla 2023.
- **erdosproblems forum:** the 195 thread has 0 comments. The 196 thread has 4 (latest 18 Aug 2026). The forum front page has no 195 thread.

## Not checked
Zulip and other non-GitHub forums.

## Novelty of our result
- None of the sources above contains the symmetric-centre reformulation of Ho's proof or the impossibility of SC on ℤ.
- Roma-Shem's obstructions are about sign-split merges and lag. Alex-lop's are about block layouts and lag.
- Unrefereed AI-assisted repos may contain related unpublished observations; we have not audited them line by line.
