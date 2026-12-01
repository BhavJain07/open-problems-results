# Adversarial audit: Erdős #580 (vertex form) for n ≤ 25

Auditor: fresh agent (Claude), 2026-11-30. Scope: `WRITEUP.md`, `STATUS.md`,
`formal/Formal/Erdos/E580.lean`, `src/`, `runs/`. All audit code is in this directory. Where
possible it was written before the corresponding `src/` file was read. No git writes were made.
All proof files were deleted after checking.

## Overall verdict

**CONFIRMED, with caveats.**

- **Statement(n) holds for all n ≤ 23 using SAT only.**
- **Statement(n) holds for n = 24, 25 using SAT for 550/551 trees plus Bazgan–Li–Woźniak (BLW)
  Theorem 4 for the path P12.**

I found no soundness problem. The caveats concern presentation, reproducibility and scope, not
correctness. See the issues list below.

| # | Claim | Verdict |
|---|---|---|
| 1 | The statement is the erdosproblems.com #580 form, with correct parity and rounding | CONFIRMED (CAVEAT: scope of the vertex form) |
| 2 | Reduction lemmas 0–4 | CONFIRMED |
| 3 | Base encoding and avoidance-clause semantics | CONFIRMED |
| 4 | Certificates for m = 3–12 (P12 absent at m = 12) | CONFIRMED (CAVEAT: reproducibility claim is false) |
| 5 | BLW Thm 4 covers P12 at n = 24 (and 25) | CONFIRMED (CAVEAT: theorem numbering checked on the authors' PDF only) |
| 6 | Novelty: nothing beyond n = 21 was previously known | CONFIRMED as of 2026-11-30 (CAVEAT: `STATUS_CHECK.md` missing) |

---

## 1. Statement

- **Source wording.** erdosproblems.com/580 was fetched 2026-11-30 (`web/page580.html`, `web/latex.html`,
  `web/history.html`). It reads: *"Let G be a graph on n vertices such that at least n/2 vertices
  have degree at least n/2. Must G contain every tree on at most n/2 vertices?"* The page was last
  edited 24 Oct 2025, and the wording is unchanged in its history.
- **Chung–Graham collection.** The UCSD Erdős graph-problem page (`web/nover2.html`), which the site
  links to, uses the same wording: "any tree on at most n/2 vertices".
- **The claim uses this vertex form.** In `E580.lean`, `Statement n` is:
  - `n ≤ 2·#{v : n ≤ 2·deg v}`;
  - every `T : SimpleGraph (Fin k)` with `T.IsTree` and `2k ≤ n` is contained in G;
  - "contained" means an injective, adjacency-preserving map, i.e. a not-necessarily-induced
    subgraph.
- **Parity.** For odd n this gives ≥ ⌈n/2⌉ vertices of degree ≥ ⌈n/2⌉ and trees on ≤ ⌊n/2⌋
  vertices. That is the literal reading.
- **formal-conjectures.** The statement is identical to the one in the *open*
  google-deepmind/formal-conjectures **PR #7133** (2026-10-11), which uses doubled integer
  comparisons. It also matches the closed PR #8360 (timlantin, 2026-11-27), which reads the halves
  in ℚ.
  - WRITEUP §1 says "there is no formal-conjectures file for #580". That is literally true, but it
    should mention PR #7133. That PR is also the natural target for outreach.
- **Lean checks.** `E580.lean` compiles: `lake env lean`, with no errors or warnings.
  `#print axioms` gives `[propext, Classical.choice, Quot.sound]` for `statement_odd_of_even` and
  `statement_le_three`. The checking file is `tmp/E580_axioms.lean`.
- **CAVEAT (scope).**
  - The literature form of the EFLS / Loebl (n/2–n/2–n/2) conjecture bounds the tree by **edges**:
    trees with ≤ n/2 edges. This is the form in Zhao 2011. BLW's Conjecture 1 also says "trees of
    size at most k", where size = number of edges.
  - The edge form is strictly stronger. For n = 2m it includes trees on m+1 vertices.
  - The claim proves only the site's vertex form. WRITEUP §1 and §7 say so explicitly, and the
    prior n ≤ 19 (Zeraoulia) and n ≤ 21 (Marshall) results are also vertex form, so the comparison
    is like-for-like.
  - Any outward text must keep saying "vertex form".
- **Minor.** The Lean module docstring still says "all n ≤ 23" and "m ≤ 11". It is stale relative
  to the n ≤ 25 claim, but harmless.

## 2. Reduction lemmas (hand-checked + brute force; `lemmas.py`, `indep.py`)

- **Lemma 0 (odd from even).** Correct, and formalised.
- **Lemma 1 (subtree).** Correct. Attach a path to reach m vertices.
- **Lemma 2 (edge-minimal reduced host).** I re-derived the proof line by line.
  - |H| ≥ m+2 contradicts minimality: deleting an edge drops at most 2 vertices from H, and G' has
    an edge.
  - If |H| = m+1, every edge must have both ends in H with degree exactly m, so G'[H] = K_{m+1} ⊇ T.
  - If |H| = m:
    - an S–S edge is deletable;
    - an L-vertex of degree > m would have all its neighbours in L, which gives degree ≤ m−1.
  - Not encoding deg(s) ≤ m−1 is a sound relaxation.
  - **Brute force.** Every edge-minimal graph on n = 4 and n = 6 was enumerated exhaustively: 16
    and 1395 minimal graphs, 0 structural violations. Random greedy-minimal graphs: 168 at n = 8 and
    146 at n = 10, 0 violations.
- **Lemma 3 (leaf re-attachment).** Correct, and it only needs parent degree ≥ m−1. When p's r
  leaves are attached, at most m−r−1 vertices other than p are used, so p has ≥ r+1 free
  neighbours.
  - The avoidance-clause format additionally treats any leaf whose parent is mapped into L as
    deleted. Both checkers handle this correctly.
  - The degenerate case where a parent is itself a deleted leaf would need T = K2. It is excluded
    for m ≥ 3, and both checkers reject it.
  - **Brute force.** Hosts with L-degree exactly m−1 (the weakest case), at m = 4 and 5, all trees,
    all leaf subsets: 150 + 375 core embeddings with parents in L, 0 extension failures.
- **Lemma 4 (symmetry breaking).**
  - Soundness only needs every Sym(L)×Sym(S) orbit to contain an element satisfying P. The
    lex-minimal element of the orbit does: it is ≤ every image, in particular every A^τ. The descent
    argument is also fine.
  - The base constraints are invariant under the group, and every valid avoidance clause is
    satisfied by *every* T-free reduced host. So invariance of the recorded clause subset is not
    even needed.
  - I proved by hand that, for upper-triangle row-major order and τ = (i, i+1):
    A ≤_lex A^τ ⇔ row_i ≤_lex row_{i+1} with columns i and i+1 removed. The changed positions are
    (r,i)/(r,i+1) for r < i, then (i,c)/(i+1,c) for c > i+1, in that order.
  - This identity holds for any symmetric 0/1 matrix, including when S–S entries are fixed to 0.
- **Independent end-to-end checks with no lemmas** (`indep.py`, own trees, pysat cardinality,
  full-tree embeddings, no symmetry breaking):
  - The **original statement** (no Lemma 2; G arbitrary on n vertices) is UNSAT for every tree on
    ≤ ⌊n/2⌋ vertices, for every n ≤ 11.
  - The **reduced-host** form, without symmetry breaking or Lemma 3, is UNSAT for all trees at
    m = 3–7, i.e. n ≤ 15.
  - **Discrimination** (`discrim.py`): with lowered thresholds the same code finds T-free hosts,
    and each was confirmed by brute force. So the encodings are not vacuous.
  - The n = 12 run of the original form was stopped because it was too slow in Python.

## 3. Encoding (`gen.py` read after my own encodings; `basecheck.py`)

- **Totalizer.** `gen.totalizer` is a standard full totalizer, truncated at cap m+1, with o[m] and
  ¬o[m+1].
  - I checked by hand that truncation never emits a wrong downward clause. When a child is
    truncated (p = cap), i + j + 1 > cap.
- **`lex_leq` gadget.** It is a standard "prefix-equal" chain. Given A ≤_lex B, setting e_j = [prefix
  equal up to j] satisfies every clause, so the gadget never over-constrains. The handling of
  constant-false columns is correct.
- **Variable numbering and S–S edges.** Numbering is x(u<v<m), then y(u, s). S–S pairs have no
  variable, so S is independent.
- **Base files.** `runs/base<m>.cnf` equals `gen.py`'s output for m = 3–12. For m = 5–11 the files
  differ only in the comment line, and comments are stripped before hashing.
- **Semantic test against my own definition of P** (`basecheck.py`):
  - m = 3, 4 exhaustive: the edge assignments that extend to a base model are exactly the hosts
    with exact L-degrees that satisfy P (12 and 158). The projected model count is equal.
  - m = 5–12 sampled:
    - 400/400 random hosts (m ≤ 10) and 200/200 (m = 11, 12), each descended to P by my own code,
      satisfy the base;
    - 200/200 and 100/100 random-phase base models have exact degrees and satisfy P.
  - The base is SAT for every m, so it is not trivially UNSAT.
- **Avoidance clauses: independent checker `mycheck.py` / `mycheck2.py`.** It does not import
  `src/`. For every recorded clause it re-checks the map:
  - deleted vertices are leaves whose kept parent maps into L;
  - kept vertices map injectively into 0..2m−1;
  - no kept edge lands in S×S;
  - the clause is *exactly* the set of negated kept-edge variables.
  - It then rebuilds the full CNF byte-for-byte as `certify.sh` does and compares sha256 with
    `cert_m*.jsonl`.

  Results:

  | m | trees | clauses checked | bad | CNF sha256 = record | record says CaDiCaL UNSAT and cake_lpr VERIFIED |
  |---|---|---|---|---|---|
  | 3–10 | 199 | 1,254,993 | 0 | 199/199 | 199/199 |
  | 11 | 235 | 5,827,884 | 0 | 235/235 | 235/235 |
  | 12 | 550 (tree 0 = P12 absent) | 77,664,676 | 0 | 550/550 | 550/550 |

- **Tree lists.** My own enumeration (`trees_mine.py`, leaf growth + centre-AHU) matches
  `runs/trees<k>.txt` bijectively for k = 3–12: 1, 2, 3, 6, 11, 23, 47, 106, 235, 551 (OEIS
  A000055). There are no duplicates, and every entry is a tree. The path is tree 0 at k = 12.
  - The `edges` field of every certificate row equals the tree-list entry (`rows.py`).

## 4. Certificates

- **Record structure (`rows.py`).**
  - m = 3–11: every tree has one row with check_avoid OK, `s UNSATISFIABLE` and
    `s VERIFIED UNSAT` (cake_lpr). Every tree also has a matching-hash kissat + drat-trim
    `s VERIFIED` row in `drat_m*.jsonl`.
  - Note that in `cert_m4..11` the in-row `drat_trim` field lacks "s VERIFIED" for all but one
    row. That is an older script; the separate `drat_m*.jsonl` files are the DRAT evidence.
  - m = 12: 556 rows covering 550 distinct trees (1–550), all fully OK, both proof paths in the
    row. Tree 0 (P12) is absent, as claimed.
    - 5 of the 6 duplicated trees have two different CNF hashes. They were re-run with a different
      K after a restart.
    - The kept `t<i>.avoid.gz` matches one of the OK rows in each case; this is covered by the
      mycheck results.
  - The totals in WRITEUP/STATUS match the records: m = 12 LRAT 12.39 GB, max 1.25 GB (tree 28);
    CaDiCaL 10,996 s, max 2276 s (tree 21); kissat 10,766 s; DRAT 5.82 GB; drat-trim 9312 s.
    m = 11 LRAT 1.57 GB, max 588 MB (P11).
- **Independent re-solve (`rerun.sh`).** I rebuilt each CNF from the kept clause file and checked
  that its hash equals the record. Then I ran a fresh CaDiCaL 3.1.0 with a binary DRAT proof, a
  solver/format pairing not used in the pipeline, and checked it with drat-trim.
  - m = 10: **all 106 trees**: hash match 106/106, `s VERIFIED` 106/106.
  - m = 11: trees 82, 101, 38, 173, 120, 200, 2 and 4 (P11, the hardest): **8/8 hash match, 8/8 `s VERIFIED`**. P11 took 462 s of CaDiCaL, gave a 198 MB DRAT proof and took 262 s of drat-trim.
  - m = 12: trees 122, 328, 515, 525, 106, 229 and 451 (a mid-size tree, 179 s): **7/7 hash match, 7/7 `s VERIFIED`**.
- **CAVEAT: reproducibility claim is false.** WRITEUP §5 and §7 say avoidance files "can be
  regenerated deterministically ... regeneration is byte-identical, fixed seed".
  - With the current `src/cegar` binary, the output is deterministic run-to-run. However, it
    differs from the recorded files for m = 10 trees 0, 1, 2, 3, 41 and m = 11 trees 82 and 38.
    For example, m = 11 tree 82 gives sha e63ae1d9… versus 7d602148… in the record, and m = 10
    tree 1 needs 18 rounds now versus 16 recorded. Only m = 11 tree 101 reproduced.
  - The working-tree `src/cegar.cpp` differs from the committed one by about 40 lines. Besides the
    documented NOLEAF guard, the diff adds an S-vertex "big" (deg ≥ m−1) leaf-parent mode, a "v2"
    leaf-skip in the DFS, and tree-validity checks.
  - This does **not** affect soundness. CEGAR is untrusted, and the kept `runs/m*/t<i>.avoid.gz`
    files are the reference. Their content is fully re-checked and matches the certified CNF
    hashes.
  - The sentence should still be corrected to: "the kept clause files are the reference; a
    re-run of CEGAR may produce different clause sets".
  - The `--sdeg` path in `check_avoid.py` and `gen.py` is not used by any certified row: every base
    header has sdeg=0, and `certify.sh` does not pass `--sdeg`. If that path is later used, it
    needs its own audit. Its "big" equivalence is claimed to be validated by `validate.py` T6.

## 5. BLW Theorem 4 for P12

- **The paper.** The PDF was fetched from lamsade.dauphine.fr/~bazgan/Papers/JGT00.pdf. It is the
  authors' version; its LaTeX date says February 25, 2003.
  - **Theorem 4**, verbatim: *"If G is a graph on n vertices and it has at least n/2 vertices with
    the degrees at least k, then G contains a path of length at least k."*
  - There are no further hypotheses: no connectivity and no bound on k. The proof's reductions to
    connected, S-independent graphs are internal to the minimal-counterexample argument.
  - The paper's conventions: "P_r = the path on r vertices (length r−1)", and length means edges.
- **Application.**
  - For Statement(24): G has n = 24 vertices with ≥ 12 of degree ≥ 12. With k = 12, G has a path
    with ≥ 12 edges, i.e. ≥ 13 vertices. That contains P12, the 12-vertex, 11-edge path, which is
    tree 0 of `trees12.txt` (degrees 2…2,1,1).
  - The application even has one edge of slack: k = 11 would suffice.
  - The WRITEUP's convention, m = n/2 **vertices**, is used consistently: `trees12.txt` trees have
    12 vertices and 11 edges, and the base has |L| = |S| = 12 with L-degree 12.
- **Statement(25).** It follows from Statement(24) by Lemma 0. BLW also applies directly with
  n = 25 and k = 13.
- **Mixing arguments.** Mixing per-tree arguments is valid. Statement(24) is a conjunction over
  trees, and BLW is applied to the original G, so it needs neither Lemma 2 nor the SAT encoding.
- **CAVEAT.**
  - I could not access the Wiley version (JGT 34 (2000) 269–276). The theorem *number* is
    verified only in the authors' PDF.
  - The result itself, "LKS holds for paths", is the standard citation for this paper. Piguet–Stein
    and Marshall's repo, among others, cite it for exactly this.
  - I did not re-verify the five-page proof. It is a peer-reviewed theorem and correctly cited.

## 6. Novelty (checklist in `PIPELINE.md`; searched 2026-11-30)

| # | Source | Finding |
|---|---|---|
| 1 | erdosproblems.com/580 page, forum thread, proof-claims page and the claim's comments (`/forum/proof-claims/6/comments`), page history | Only Zeraoulia's n ≤ 19 claim, and J. Land's comment (23 Jul 2026) claiming n ≤ 21 with no artefacts. Commenting is suspended. |
| 2 | arXiv API (Loebl; "Komlos-Sos"; "Erdos problem 580"; "n/2-n/2-n/2") | Nothing after the 2016 approximate-LKS series relevant to small n. |
| 3 | GitHub repo and code search (erdos 580, Erdos580, erdos_580, Loebl…) | See below. |
| 4 | Zenodo API | Only 21348157 (Zeraoulia, n ≤ 19, single version) and 23842047 (Marshall bundle). |
| 5 | MathOverflow (SE API) | Nothing relevant. |

GitHub details (row 3):

- **LeeMarshall1113/ai-math-results**: the last commit touching `results/erdos-580` is 2026-10-29
  (n ≤ 21). The repo was last pushed 2026-11-24 with unrelated changes.
- **lefttosolve2/open-math-agents**: has only `statements/erdos-580.lean` (statement, 2026-11-27),
  with no proof.
- **rjwalters/lean-genius**: Zhao axiomatised, no finite range.
- **przchojecki/agentic-erdos** and **techno-optimist/erdos-frontier-atlas**: notes only, no
  range beyond the known one.
- **openai/math** and **google-deepmind/alphaproof-nexus-results**: nothing on #580.
- **google-deepmind/formal-conjectures**: PR #7133 (open, statement only) and PR #8360 (closed),
  plus issue #807 (open).

Nothing establishing n ≥ 22 was found. As of today the new range n = 22–25 appears to be new. For
n = 22, 23 the method is also cheaper than prior work and uses no cited theorems.

- **Process gap:** `erdos-580/STATUS_CHECK.md` does not exist, although PIPELINE.md requires it.
  The task brief also referred to it. The sources and dates above should be copied there.
- **Privacy note:** GitHub code search (authenticated) returns hits in `BhavJain07/sci-fi`. That
  repo is **private**, as confirmed via the API, so nothing is public.

## Issues list (none affects soundness)

1. **Stale reproducibility claim.** The "byte-identical regeneration" claim in WRITEUP §5 and §7 is
   false for the current `src/cegar`. The working-tree `cegar.cpp` contains undocumented changes
   beyond the NOLEAF guard. Fix the text, or commit or tag the binary used for certification.
2. **Missing `STATUS_CHECK.md`.** It should be created with the sources listed in §6.
3. **formal-conjectures PR #7133.** WRITEUP §1 should mention it. Its statement is identical to
   `Erdos580.Statement`.
4. **Stale Lean docstring.** `E580.lean` says n ≤ 23 / m ≤ 11.
5. **Theorem numbering.** BLW Theorem 4's number is verified only in the authors' preprint.
6. **Scope.** Always say "vertex form". The literature (Zhao, BLW Conj. 1) states the conjecture for
   trees with ≤ n/2 **edges**, and this result does not cover that.
7. **Old DRAT fields.** The in-row `drat_trim` fields in `cert_m4..11.jsonl` lack the verdict
   string. The authoritative DRAT evidence is in `drat_m*.jsonl`; the WRITEUP could say so.

## Files

- `trees_mine.py`: own tree enumerator and bijection check.
- `indep.py` (with `indep_orig.log` and `indep_red.log`) and `discrim.py`: independent encodings.
- `lemmas.py`: Lemma 2 and 3 brute force.
- `basecheck.py` (with `basecheck.log`): semantic test of the base CNF.
- `mycheck.py` and `mycheck2.py` (single-pass version), with `mycheck_m*.jsonl`: independent
  avoidance checker plus CNF hash reconstruction.
- `rows.py`: record-structure check.
- `buildcnf.py`, `rerun.sh` and `rerun_m1{0,1,2}.jsonl`: re-solve plus drat-trim.
- `web/`: fetched pages.
