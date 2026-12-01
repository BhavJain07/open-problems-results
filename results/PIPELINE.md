# Open problems track: well-known, second-tier unsolved problems

**Goal:** make real, checkable progress on recognised open problems, starting with the Erdős problems (data from teorth/erdosproblems; Lean statements from google-deepmind/formal-conjectures; commits are pinned in `sources/*_COMMIT`). We avoid the famous first-tier problems. Targets are problems practitioners know and have struggled with.

## The rule we learned the hard way
**Check that a problem is open before trying to solve it.** In round 3, prior work turned up in almost every project. The Erdős problems are now actively worked on by AI labs too: 323 have Lean solutions. So every attempt starts with a status check, and any result gets an adversarial audit before we call it new.

## Stages
1. **Intake** (done): `candidates_raw.json` lists the 609 problems that are open, decidable, falsifiable or verifiable, and not yet solved in Lean.
2. **Triage:** score each candidate for *attackability* (can computation, certificates or elementary arguments plausibly settle it or give a real partial result?) and *interest*. Output: `triage/<batch>.md`, a ranked shortlist with reasons.
3. **Attempt** (one agent per problem, folder `erdos-<n>/`):
   1. Status check: read the erdosproblems.com page and forum, recent arXiv, and the formal-conjectures file. Abort if the problem is already solved or being actively finished elsewhere.
   2. Explore computationally.
   3. Look for a proof or disproof. Failing that, a real partial result: new cases verified, an improved bound, a counterexample to a strengthening, or a reduction to finite computation.
   4. Write a certificate and an independent checker.
   5. Prove it in Lean against the formal-conjectures statement, copied into `formal/Formal/Erdos/` with the upstream commit noted.
   6. Write up in `erdos-<n>/WRITEUP.md`.
4. **Adversarial audit:** a fresh agent re-checks the status, the maths, the Lean statement's fidelity to the problem, and novelty.
5. **Outward-facing** (needs the user's OK each time): forum post on erdosproblems.com, PR to formal-conjectures, arXiv note.

## Honesty
Most attempts will fail; record those failures too (`erdos-<n>/STATUS.md`: SOLVED / PARTIAL / NO PROGRESS / ALREADY SOLVED ELSEWHERE). Never post claims anywhere public without an audit and the user's OK.

## Novelty checklist (mandatory before any attempt and before calling anything new; added 2026-11-30)
Prior work kept turning up in places a quick arXiv search misses. Check ALL of these:
1. The erdosproblems.com page AND its forum thread (curl). Note: forum posting is suspended, so results may live elsewhere.
2. arXiv full-text search for the last 6 months, plus Google Scholar citations of the source paper.
3. GitHub code search for the problem number/name, plus known AI-maths repos: openai/math, google-deepmind/alphaproof-nexus-results, google-deepmind/formal-conjectures (PRs and issues, not just files), lefttosolve2/open-math-agents, 1stproof/batch-*, and individual repos (Wilder, Marshall, Barritz, Fraser, Levit, ...). ALSO plby/lean-proofs (PROGRESS.md + Comparator JSONs) and lefttosolve2/open-math-agents (proofs/, reductions/): together they cover >95% of solved formal-conjectures declarations.
4. Zenodo search, since many 2026 AI-assisted preprints are only there.
5. MathWorld / OEIS / Kourovka WordPress / MathOverflow comments.
6. Challenge benchmarks: First Proof, FrontierMath open problems, Epoch.
7. For "classical" ingredients: the original posers' own papers (e.g. Buckley–MacHale 2013 was missed once).
8. Automated sweeps of NEW arXiv open problems: AFTD (github rainwangphy/aftd-platform, web/data/kb.json.gz, updated daily) and lefttosolve2/open-math-agents (statement and proof files). Re-pull BOTH immediately before launching an attempt.
9. GitHub CODE search for the arXiv ID and the conjecture's name (e.g. lavidal/SolvedConjectures disproved 2611.15599 within days; AFTD and lefttosolve2 missed it).
Record every source checked, with dates, in STATUS_CHECK.md.

## Goal update (user, 2026-11-30)
Aim for FULL, compilable Lean solutions: (A) Lean proofs of Erdős problems solved informally but not yet in Lean, and (B) full solutions of open problems wherever the formal statement can be settled outright.
