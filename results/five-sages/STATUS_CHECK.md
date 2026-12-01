# Status check: 5R3E (arXiv 2610.33032, Khovanova–Knop, Question 12)

Checked on 2026-11-30 (US Eastern). Verdict: **still open**. No solution, claimed solution or Lean proof found anywhere.

## The problem as stated in the source

Source: the arXiv e-print of "Sages and Their Anonymous Slips". It was downloaded to `dl/paper/` (sha256 1ccf549e…), and the supplement's README and search code were read.

- **Rules** (Section 2). The sages see their neighbours, and an end sage knows which end it is at.
- **Local view.** A local view is (own name, left neighbour or none, right neighbour or none).
- **Protocol.** The protocol is a deterministic function of the local view. It gets no seat label in the E version.
- **Announcement.** Only the multiset of symbols is announced.
- **Success.** The protocol succeeds if every sage can recover the whole seating. Equivalently, two seatings that give some sage the same view must give different multisets.
- **What the paper claims.** Table 2 and Section 9: 3 ≤ r_E(5) ≤ 4. Question 12 asks "is 5R3E solvable?" The abstract says "whether three symbols suffice remains open".
- **Authors' search.** The supplement's `search/` folder contains only randomised local search for 5R4E and 5R3L. There is no 5R3E log.

## Sources checked

| Source | Result |
|---|---|
| AFTD `web/data/kb.json.gz`, re-pulled 2026-11-30 18:21 UTC (generated 16:13 UTC; repo head 8b33ddf, 16:23 UTC; sha256 cad57786…) | `OP-582` has status `formalized`. The Lean node `row_sages_5R3E_solvable` has status `stated` and 1 attempt; it is the **statement only**. Linked "partial" results: `row_solvable_mono` and `row_sages_5R3E_implies_5R4E` (both trivial). Nothing is settled. |
| lefttosolve2/open-math-agents (head 3b5916b, 18:20 UTC) | `proofs/arxiv-2610.33032.lean` (2,439 lines, sha256 b7170a19…; commit 2026-11-29) proves the paper's main theorem. That covers counting bounds, the general construction, 6C2L/6C3E, ¬5R2L, 5R3L and 5R4E. **It does not cover 5R3E.** The statements file came back HTTP 429 when I tried to re-fetch it. The GitHub code-search snippet shows it is the "Main results" bundle, which matches the proof file. |
| GitHub code search: "5R3E", "2610.33032"; repo search: "anonymous slips", "sages anonymous" | Only AFTD statement files, lefttosolve2, and RSS dumps. "5R3E" hits are unrelated (a lattice database, hashes). |
| Zenodo API: "anonymous slips"; "sages Khovanova" | No relevant records. |
| arXiv API: all:"anonymous slips"; author Khovanova, newest first | Only 2610.33032v1 (2026-10-13). No v2 and no follow-up. The latest Khovanova paper (2026-11-18) is unrelated. |
| Khovanova's blog post "Five Sages" (2026-06-16, cited by the paper) | This is the non-anonymous (Chernyatiev) version. It says nothing about 5R3E. |
| erdosproblems / formal-conjectures / plby / First Proof / Epoch | Not applicable (not an Erdős problem). No hits. |
| Google Scholar citations | Not checked. The paper is six weeks old, and the arXiv full-text and GitHub searches above cover the plausible venues. |

## Earlier probe reused

The triage run `/tmp/fresh_probe/s53_long.out` (kissat, 3600 s, on the probe CNF) finished with **empty output**, meaning it timed out with no answer.
