# Erdős #85 — status check (2026-11-29)

**Verdict: OPEN.** Both the asymptotic question and the specific small case f(49) are open as far as we can find.

## Sources checked
- **erdosproblems.com/85** (fetched by curl): status open. Last edited 06 Dec 2025. Notes f(n) = (1+o(1))√n and gives the link to R(C4,K_{1,n}). Two comments:
  - Woett (Oct 2025): proof of f(n) < √n + 1, and the polarity-graph lower bound.
  - StijnC (17 Sep 2026): "f(48)=8, f(50)=8 (Hoffman–Singleton), δ≥8 needs n≥57; the determination of f(49) is tough (Tibo Van den Eede tried to verify, but it takes too long)". Also: a 49-vertex graph with δ=7 must have a vertex of degree 8, and the local structure around it is forced except for G[N2(v)].
  - Posting on the forum is suspended site-wide.
- **formal-conjectures** `ErdosProblems/85.lean` (FC commit 7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc): `erdos_85 : ∀ᶠ n in atTop, f n ≤ f (n + 1)`, marked `research open`. This is an *eventual* statement, so a single small counterexample (e.g. f(49) < f(48)) does **not** disprove it.
- **Boza, arXiv:2409.12770 (v2, June 2026)**, "Exact values and bounds for Ramsey numbers of C4 versus a star graph". Its table gives R(C4,K_{1,n}) for n ≤ 63. Relevant entries: R(41)=49 (Boza; this is the source of f(48)=8), **R(42) ∈ {49,50} (open)**, R(39) ∈ {46,47}, R(44) ∈ {51,52}, R(46) ∈ {53,54}, and R(51..54), R(56) also open.
- **Radziszowski DS1.18 (rev. 24 Apr 2026)**, Table IVa: R(C4,K_{1,n}) known for all n ≤ 38. It gives R(39) = 46–47 and stops at n = 41. It cites a 2025 summary [ChenZZ7]. That summary is not newer than Boza v2, which still lists R(42) as open.
- arXiv API, web searches ("C4-free minimum degree 49", "R(C4,K_{1,42})", "Van den Eede"): no result settles R(C4,K_{1,42}) or f(49). OEIS A006672 (named on the site) is a different sequence (max edges). We found no OEIS entry for f(n).

## Translation
f(m) = min{k : m ≥ R(C4,K_{1,m-k})}. "No C4-free graph on m vertices with δ ≥ k" ⇔ m ≥ R(C4,K_{1,m-k}).
So **f(49)=7 ⇔ R(C4,K_{1,42}) = 49**, and f(49)=8 ⇔ R(C4,K_{1,42}) = 50.

## Values derived from the literature (scripts/f_from_R.py)
f(n) is determined for all n ≤ 63 except these cases:

| n | f(n) | depends on | meaning |
|---|---|---|---|
| 46 | 7 or 8 | R(39) ∈ {46,47} | is there a C4-free 46-vertex graph with δ ≥ 7? |
| 49 | 7 or 8 | R(42) ∈ {49,50} | is there one on 49 vertices? |
| 51 | 7 or 8 | R(44) ∈ {51,52} | is there one on 51 vertices? |
| 53 | 7 or 8 | R(46) ∈ {53,54} | is there one on 53 vertices? |
| 59–62 | 8 or 9 | R(51..54) | is there a C4-free graph with δ ≥ 8? |

Known neighbours: f(45)=7, **f(47)=7**, f(48)=8, f(50)=8, f(52)=8, f(54..58)=8.
So each open case is a potential small non-monotonicity:
- f(46)=8 would give f(46)=8 > f(47)=7.
- f(49)=7 would give f(48) > f(49).
- f(51)=7 would give f(50) > f(51).
- f(53)=7 would give f(52) > f(53).

All values known so far are monotone.

## Re-check, 2026-12-02 (round 2)
- erdosproblems.com/85 and its forum thread are unchanged. The page was last edited 06 Dec 2025, there are still 2 comments (Woett, StijnC), and posting is suspended.
- arXiv 2409.12770 (Boza) is still at v2. An arXiv API search (C4, star, Ramsey; newest first) shows no new paper on R(C4,K_{1,n}).
- GitHub code search for "erdos 85" turned up `rjwalters/lean-genius`, whose `erdos-85-wip-01` only formalises small rungs f(14)…f(16). Searches for "C4-free minimum degree", "R(C4,K_{1,42})" and "f(49)" find nothing relevant beyond this repo.
- The lefttosolve repos (`phildroid27/lefttosolve-runs`, `queelius/lefttosolve-ledger`, `sergus2008/lts-snapshot`) have no files mentioning #85 or C4.
- erdos-tasks.vercel.app lists #85 as open, with one "under review" claim of greedy checks for n ≤ 25.
- Web search found no 2026 result on f(46), f(49), f(51), f(53) or R(C4,K_{1,39/42/44/46}).
- **Verdict: all four cases are still open.**
