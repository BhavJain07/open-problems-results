# Status check — Erdős #734, 2026-12-03 (UTC-5 night of Dec 2–3)

| Source | What was checked | Finding |
|---|---|---|
| erdosproblems.com/734 (page, LaTeX, history, forum thread) | curl 2026-12-03 | Listed OPEN. Statement last edited 2025-10-20. 3 comments: DesmondWeisenberg (Aug 2025, on triviality), williamwkcook (Sep 2025, OEIS A031436), MalekZ (30 Apr 2026, conditional reduction with 13 failure modes). Still 3 comments at 00:25 EST Dec 3. |
| formal-conjectures | `ErdosProblems/734.lean`; PR and issue search for "734", "erdos_734", "pairwise balanced" | Statement only (`research open`). Issue #921 "Erdős Problem 734" is closed (statement issue). No solved variant. Related PRs are for #903, #664 and #665. |
| lefttosolve2/open-math-agents (OMA, pushed 2026-12-03 05:20Z) | Tree grep; 4 files downloaded | `proofs/Erdos734…R1.H1.lean` proves only the ℕ→ℝ bridge. `reductions/…R1`, `…R2` are integer-core bridges. `reductions/…R1.H2.R1` (411 lines) is a conditional reduction to a windowed-histogram design (H1) plus a random-sampling moment estimate (H2). **No construction.** |
| AFTD (`rainwangphy/aftd-platform` `web/data/kb.json.gz`, repo pushed 2026-12-03 05:20Z, about 186 MB uncompressed) | grep for erdos 734, EP-734, "pairwise balanced", erdosproblems.com/734 | 0 hits. |
| TRBF/kogaion (pushed 2026-12-02 17:51Z) | Recursive tree grep for erdos-734, pairwise-balanced, pbd, block-size; code search "734" | No relevant files. |
| GitHub code search "Erdos734" | gh search code | Only statement, stub or review files: FC; rjwalters/lean-genius (status "axiomatized"); daedalus/alphaproof-nexus (stub population); ryantuck/erdos-ai (reviews); Aperturesurvivor/SolveEveryProblem; conjectures-io/conjectures-validator; 0thernes/unsolved-mathematics. |
| **Cinna Davis, itsdavis.com/solved-conjectures, entry "Erdős–Purdy conjecture"** (GitHub 1337isnot1337/solved-conjectures, issue 780 OPEN, issue updated 2026-11-26; research ongoing) | Pages index, proof, regularity, profiles (fetched 2026-12-03) | **Main racer. Explicitly a partial result; the general problem is stated open.** Proves: liminf F/√v ≥ 3 with a uniform limiting profile; M ≥ c v^{1/4}√(g/d(g)) under orbit divisibility (point-transitive designs give v^{3/4−o(1)}); plane restrictions give Ω(v^{3/4}); field-representable designs give v^{1/2+ε}; window criterion; restriction to bounded-ratio orders. Cites Erdős–Purdy 1978 (O(n^{3/4}) upper bound, conjecture c√n), Gyárfás 2002 (Conj. 1; Blokhuis–Szőnyi–Wilbrink concentration), Erdős–Duke–Fowler–Phelps 1985, Colbourn–Phelps–Rödl 1984, and Bado (Sep 2026; fractional solution only). |
| arXiv API | "pairwise balanced" AND Erdos; "Erdos problem 734"; "pairwise balanced design" AND "block sizes"; "linear space" AND "line sizes"; "Erdos-Purdy"; "pairwise balanced" AND sqrt; abs:"pairwise balanced designs" (recent 15) | Nothing relevant. 2608.16035 (linear-hypergraph crowns) is unrelated. |

**Verdict.** The problem is open. No full solution is posted anywhere. It is **actively raced**
(Davis's GPT-assisted programme since 26 Nov, OMA, Bado, Zribi), not "lightly raced" as the scout
said. The scout's own "deleting points from planes fails" observation is classical
(Blokhuis–Szőnyi–Wilbrink, via Gyárfás).

**Process notes.**
- The first race-check sub-agent died on a usage-limit error at 23:17. Its partial downloads
  (OMA files, Davis pages, arXiv XML) were reused, and the check was redone in the main thread.
- GitHub returned some 429s; affected fetches were retried or replaced by raw/API alternatives.
- Nothing was posted and nothing was committed.
