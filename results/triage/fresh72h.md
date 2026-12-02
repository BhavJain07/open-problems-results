# Triage: questions posed on arXiv 2026-11-27 to 2026-12-01 (72-hour fresh sweep)

**Date:** 2026-12-01 (sweep about 18:30–19:15 local).

**Scratch location:** /tmp/f72 (deleted at the end).

## Method

- **Listings.** arXiv `/list/<cat>/pastweek` for math.CO, math.NT, math.GR, math.PR and cs.DM. The arXiv export API returned 403, so the listing pages were used instead.
  - In-window announcement days: Mon 30 Nov (256 papers) and Tue 1 Dec (361 papers). Thu 26 Nov (133 papers) was also scanned as a margin.
  - Total: 750 papers.
- **Full-text pass.** All 750 LaTeX sources were downloaded.
  - Extracted every `conjecture`, `question` and `problem` environment (165 papers had one).
  - Extracted the sentences around "remains open", "we do not know", "open question", "it would be interesting" and similar.
  - I read these by hand, keeping existence, small-exact-value and refutation-type questions that could be checked in Lean.
- **Competitor sweeps.** Checked for every candidate:
  - AFTD `kb.json.gz` (pulled 18:32; last commit 2026-12-01T18:24Z). It covers papers up to 2611.40762 and already includes 31 of the 361 Tue-1-Dec papers.
  - lefttosolve2 tree (pulled 18:32; last commit 23:30Z). Its newest arXiv statement is 2611.34528, so it is not yet on this window.
  - `gh search code` / `gh search repos` for each arXiv ID.
  - Zenodo API.

**New racers seen in this sweep.** They extend the list in PIPELINE.md item 9.

- `incrediblecrab/armchair-mathematics`: `results/arxiv-sweeps/{extract,kill}`, an automated "kill" sweep of fresh arXiv conjectures.
- `WSGMReallyAi/lean-small-problems`: `notes/arxiv-candidates.md`.
- `tomato414941/circulant-even-cycle-decompositions`: a Lean resolution of the r = 1 case of the Diko–Mazák circulant conjecture (2611.41240), posted the same day as the paper.
- `anaxia-research/anaxia-radar`: a radar listing.
- Many papers in this window are themselves AI-assisted solutions of earlier conjectures.

## Top 5

### 1. Does a PC cycle factor in an edge-coloured K_{n,n} force a PC Hamiltonian path?

- **Source:** arXiv 2611.38955, Büyükçolak–Yetgin, Question 2 (`ques:cycle-factor`); announced Tue 1 Dec.
- **Statement.** Does every edge-coloured complete balanced bipartite graph with a properly coloured cycle factor contain a properly coloured Hamiltonian path?
  - For K_n this is Bang-Jensen–Gutin–Yeo.
  - The paper refutes the stronger 1-path-cycle-factor version for n ≥ 7, and says its counterexamples do not settle this question.
- **Attack:**
  - CEGAR SAT search over colourings with a fixed cycle-factor shape, looking for a NO answer that can be checked in Lean with `decide`.
  - Otherwise, look for an elementary proof of YES.
- **Novelty:**
  - AFTD: the item is listed as `open` with `links: []`.
  - GitHub code search: only RSS/radar hits.
  - lefttosolve2, Zenodo: nothing.
- **Pick: attacked first.**

### 2. Even cycle decompositions: small-graph existence questions

- **Source:** arXiv 2611.41240, Diko–Mazák, Questions 1–4; announced Tue 1 Dec.
- **Questions:**
  - Q1: Is there a 2-connected 6- or 8-regular simple graph with an even number of edges and no ecd?
  - Q2: Is there a 4-regular (resp. 6-regular) simple graph with an ecd but ecd index ≥ 4 (resp. ≥ 5)?
  - Q3: Is there a 3-connected 4-regular graph without an ecd whose order is not ≡ 1 (mod 4)?
  - Q4: Is there a 3-connected 4-regular graph of girth ≥ 4 without an ecd?
- **Why it is hard:**
  - The authors' census already covers order ≤ 20, so any example is larger.
  - Proving "no ecd" in Lean for a graph with 21 or more vertices needs a gadget argument rather than brute force.
- **Racing:** the paper's own circulant conjecture (r = 1) was resolved in Lean by tomato414941 within hours of posting, so the paper is being raced. AFTD has not yet ingested it.

### 3. Vertex-criticality of triangle-free cubic graphs with ι₁ = n/4

- **Source:** arXiv 2611.39474, Problem 2: is every connected triangle-free cubic graph with ι₁(G) = n/4 vertex-critical?
- **A counterexample would be Lean-friendly**, since `decide` can handle subsets of a graph on 20–24 vertices.
- **Our quick census** (geng plus a C checker, `fresh72h-iso/code`):
  - Equality graphs: n = 8: 2 (one non-bipartite); n = 12: 2; n = 16: 3; n = 20: 1.
  - All of them are vertex-critical. No counterexample for n ≤ 20.
  - n = 24 is a large geng run, about 10⁷ graphs.
- **Racing:** AFTD lists it as `open` with no links.
- **Verdict:** the answer is probably YES, which would need a structural proof.

### 4. Hilton-type conjecture: pairwise incomparable, uncomplemented families (k ≥ 3)

- **Source:** arXiv 2611.37859, Böttcher–Noohi–Skokan–Talbot: Σ|A_i| ≤ 2^{n−1}.
- **Attack:** SAT for small n.
- **Racing (already swept):**
  - `incrediblecrab/armchair-mathematics` `arxiv-sweeps/kill/18` has an analysis.
  - It is listed in `WSGMReallyAi/lean-small-problems`.
- **Skip.**

### 5. Wheel/whirl basis-exchange counts and whirl uniqueness

- **Source:** arXiv 2611.39094: Δ^{W_r}_{B1,B2} formulas, and the conjecture that the whirl is the unique matroid with Δ = 2^r − 1.
- **Attack:** small matroids, r = 3–5, could refute a formula by computation.
- **Caveats:**
  - Likely already checked by the authors for small r.
  - Matroid enumeration in Lean is heavy.
- **Racing:** AFTD has no entry.

### Also noted (lower priority)

- **2611.36043** (groups where no two normal subgroups have the same order): whether the existence of a non-nilpotent group of order n is sufficient. This needs a SmallGroups sweep, and a NO answer is hard to verify in Lean.
- **2611.37757:** is F(n) = f(K_{⌈n/2⌉,⌊n/2⌋})?
- **2611.41596:** universal draft words of length 2n.
- **2611.41715:** SR(8), SR(9). The UNSAT side is not feasible in Lean.
- **2611.41770:** divisible additive codes of lengths 1297 and 1299.
- **2611.35422:** a finite rack with acyclic Δ_R.
- **2611.36316:** the smallest λ for a digraph with no stable set meeting every longest path.
- **2611.38026:** gi(H_q) for PG(2,3). The game-tree size is prohibitive.

## Outcome log

See `fresh72h-pchp/STATUS.md` for the attempt on #1.

- **#1 PCHP (2611.38955): PARTIAL.**
  - No counterexample: all shapes n ≤ 8 with ≤ 4 colours, n = 9 with 3 colours, plus structured families up to n = 24.
  - Lean has the statement and the n = 3 case.
  - The answer is probably YES, but a proof is out of reach here.
  - Still unclaimed as of 2026-12-02 07:56.
- **Side check, 2611.37848 (additive-triple endpoint formula):** confirmed exhaustively for n = 3 and by local search for n = 4. No counterexample. See `fresh72h-triples/STATUS.md`.
- **#3 ι₁ criticality:** all equality graphs with n ≤ 20 are vertex-critical. See `fresh72h-iso/code`.
