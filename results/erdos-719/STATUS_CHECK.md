# Erdős #719 (Erdős–Sauer): status check, 2026-12-03

**Verdict: OPEN.** We found no solution, disproof or full-solution claim anywhere. The r = 3 case has been checked only for small n:
- n ≤ 9 analytically (Zeraoulia, Sep 2026, AI-assisted);
- n ≤ 7 computationally (a "working report" that Zeraoulia cites);
- n = 6 exhaustively (forum comment).

## Sources checked

- **erdosproblems.com/719, forum thread and proof-claims page** (all fetched with curl on 2026-12-03).
  - Status: open. The statement has been unchanged since 2025-10-20 (history page). Posting is suspended site-wide.
  - **1 comment** (Zeraoulia, 08 Feb 2026). For r = 3, an exhaustive check of all 2^20 3-graphs on 6 vertices gives m − 3ν ≤ 14 = ex₃(6;K₄³). It also notes the trivial case (r,n) = (7,8).
  - **1 proof claim**, submitted 2026-09-07 by Rafik Zeraoulia ("using OpenAI GPT-5.6 Thinking"). It is a Zenodo record, https://zenodo.org/records/22568303, titled "The Erdős–Sauer Clique Decomposition Problem for 3-Graphs: Verification through Nine Vertices and Local Packing Reductions".
    - It claims r = 3 for every n ≤ 9 and explicitly does *not* claim the general case.
    - Ingredients:
      - Parker's theorem (arXiv 2406.06501: the Aharoni–Zerbib bound τ ≤ 3ν holds when ν ≤ 3). This gives the conjecture whenever m ≤ ex + 12 (its Cor. 3.3).
      - An S(3,4,8) argument for n = 8.
      - An S(3,4,10)-minus-a-point averaging argument for n = 9.
    - It cites a "recent working report" that verifies n ≤ 7 computationally.
    - **We re-derived its n = 8 and n = 9 arguments line by line and found them correct**, given Parker's theorem and ex₃(n;K₄³) = 36, 54 (WRITEUP §3).
- **formal-conjectures**: `FormalConjectures/ErdosProblems/719.lean` has `erdos_719` with `sorry`, category `research open`.
  - `gh search prs/issues` finds no PR about #719. Hits for "719" are PR #719 (which is about Erdős 417) and unrelated PRs.
- **lefttosolve2/open-math-agents (OMA)**:
  - `proofs/Erdos719.erdos_719.R1.H1.lean` proves r = 2 (Erdős–Goodman–Pósa).
  - `reductions/Erdos719.erdos_719.R1.lean` splits the problem into r = 2 and r ≥ 3.
  - `reductions/Erdos719.erdos_719.R1.H2.R1.lean` reduces r ≥ 3 to two hypotheses:
    - H1: a pairwise edge-intersecting family of simplices is hit by ≤ ⌊(r+3)/2⌋ faces. This is the Aharoni–Zerbib ν = 1 case.
    - H2: "a packing pays for the surplus" above an excess of r(⌊r/2⌋+1).
  - PR #162169 (open, 2026-11-30, claude-code agent) targets R1.H2.R1.H1. PR #134535 was closed.
  - lefttosolve.com lists #719 as "Open problem: find a proof", with R1.H2 open. Nothing on finite cases or counterexamples.
- **AFTD (rainwangphy/aftd-platform kb)** and **TRBF/kogaion**: no mention of 719 or Erdős–Sauer. We checked local clones made at about 23:12 on 2026-12-02 (the kogaion HEAD commit is dated 2026-12-02 18:51 +0100). A live re-fetch failed because GitHub returned 429/503 throughout the afternoon.
- **GitHub code search** (`erdos_719`, `Erdős–Sauer`):
  - Statement mirrors: graph-theory-AI/graph-theory-rocq, conjectures-io, ryantuck/erdos-ai, Aperturesurvivor, tamnd/math2-agent, 0thernes.
  - plasma-ai/erdos wiki E0719 (status open; claims page = EGP 1966 and Zeraoulia 2026).
  - neelsomani/gpt-erdos `data/solutions/719/candidate_solution.md` says only "r = 2 yes, r ≥ 3 open".
  - The "Erdős–Sauer" hits in 1337isnot1337 and atlas-lean are about the *other* Erdős–Sauer problem (regular subgraphs), which is unrelated.
- **arXiv** (API searches: Erdős–Sauer; Goodman–Pósa + hypergraph; Aharoni–Zerbib; Tuza titles to 2026-12-02):
  - No paper on the Erdős–Sauer clique-decomposition conjecture for r ≥ 3.
  - Relevant tools:
    - Aharoni–Zerbib, 1611.07497 (generalised Tuza; ν = 1 case);
    - Parker, 2406.06501 (ν ≤ 3 case);
    - Basit–McGinnis–Simmons–Sinnwell–Zerbib, 2110.10095 (fractional bounds, h*(4,3) ≤ 8/3);
    - 2609.35836 (tight fractional AZ, τ* ≤ (r+1)/2·ν).
  - None gives integral τ ≤ 3ν for 4-uniform hypergraphs in general. That bound would imply r = 3 (WRITEUP §2).

## Frontier before this work (r = 3)
- n ≤ 6: exhaustive (forum).
- n ≤ 7: computational (cited working report; we have not seen it).
- n = 8, 9: analytic (Zeraoulia; not independently refereed; uses Parker's theorem and the Turán numbers ex(8) = 36 and ex(9) = 54).
