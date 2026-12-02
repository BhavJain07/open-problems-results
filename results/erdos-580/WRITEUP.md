# Erdős #580 (Erdős–Füredi–Loebl–Sós, vertex form): certified for all n ≤ 23, and n ≤ 25 with one cited theorem

Date: 2026-11-29, m = 12 extension 2026-11-30. AI-generated (Claude). No human review yet. Nothing has been posted.

## 1. Statement

The problem as worded on erdosproblems.com/580 (checked 2026-11-29): *let G be a graph on n
vertices such that at least n/2 vertices have degree at least n/2. Must G contain every tree on at
most n/2 vertices?*

There is no formal-conjectures file for #580, so we fixed the precise statement ourselves.

> **Statement(n).** Let G be a simple graph on n vertices with at least n/2 vertices of degree at
> least n/2, i.e. 2·#{v : 2·deg v ≥ n} ≥ n. Then every tree T with 2|V(T)| ≤ n is a
> (not necessarily induced) subgraph of G.

The Lean version is `Erdos580.Statement` in `formal/Formal/Erdos/E580.lean`. For n = 2m this
means: at least m vertices of degree ≥ m, and trees on ≤ m vertices. For n = 2m+1 it means: at
least m+1 vertices of degree ≥ m+1, and trees on ≤ m vertices.

This is the "vertex form". The classical Loebl–Komlós–Sós edge form (trees with k edges, degree ≥ k)
is stronger and is **not** what we verify.

**Result.**

- **SAT-only (no cited theorems):** Statement(n) holds for every n ≤ 23. The new cases are n = 22
  and 23, i.e. m = 11 (235 trees). We also re-verified n ≤ 21 by the same method.
- **m = 12 (n = 24, 25):** 550 of the 551 trees on 12 vertices are certified by the same
  SAT pipeline. The one remaining tree is the path P12. It is covered by a published theorem
  (Bazgan–Li–Woźniak 2000, Theorem 4; see §4.1), not by our certificates.
- **Together:** Statement(n) holds for every n ≤ 25, with the single cited ingredient being the
  path theorem for P12 at n = 24.

## 2. Prior work (status check, 2026-11-29)

- erdosproblems.com/580: status "decidable", last edited Oct 2025. The forum thread has 2 comments
  (Tang: Zhao 2011 settles all large n with an ineffective n0; Rafik, 16 Jul 2026: n ≤ 19). Posting
  is suspended site-wide.
- Proof-claims page: Rafik's claim covers n ≤ 19 (CaDiCaL + DRUP, Zenodo 10.5281/zenodo.21348157).
  In a comment of 23 Jul 2026, Johan Land says he extended this to n ≤ 21. He gives no artefacts.
- L. Marshall, `github.com/LeeMarshall1113/ai-math-results`, `results/erdos-580` (Zenodo 23842047,
  Oct 2026), proves n ≤ 21. Of the 106 trees at m = 10, 75 come from cited theorems (Piguet–Stein,
  Bazgan–Li–Woźniak) and 31 from SAT, with LRAT checked by cake_lpr. The hardest tree, S(2,3,4),
  needed 13+ CPU-h and 10 GB for cake_lpr. Nothing there goes beyond m = 10. Their last commit is
  2026-10-29, and the repo was pushed 2026-11-24.
- arXiv (LKS / EFLS searches), GitHub repo and code search, and Zenodo turned up nothing beyond
  n = 21.

So n = 22 to 25 were open as far as we can tell. Our method is much cheaper: m = 10 takes about
3 CPU-min in total, and m = 11 takes about 1 CPU-h of CEGAR plus 25 CPU-min of proof generation.

## 3. Mathematics: the reduction (pen-and-paper; trusted)

**Lemma 0 (odd from even).** Statement(2m) ⇒ Statement(2m+1). Delete one vertex. At least m of
the ≥ m+1 vertices of degree ≥ m+1 remain, each with degree ≥ m. Trees have ≤ m vertices.
*Formalised:* `Erdos580.statement_odd_of_even`. Statement(n) for n ≤ 3 is trivial and also
formalised (`statement_le_three`). For n = 4, 5 (m = 2) the trees are an edge or a point, and a
vertex of degree ≥ 2 exists. The pipeline also covers m = 3 to 11, and m = 12 for every tree except P12.

**Lemma 1 (trees of exactly m vertices suffice).** Every tree on fewer than m vertices is a subtree
of some tree on m vertices (attach a path).

**Lemma 2 (edge-minimal reduced host).** Suppose Statement(2m) fails, with G avoiding a tree T,
|T| = m. Then there is a "reduced host": a graph on L ⊔ S with |L| = |S| = m, in which every vertex
of L has degree exactly m, S is independent, and T is still avoided.

*Proof.* Take an edge-minimal spanning subgraph G' of G that still has ≥ m vertices of degree ≥ m.
G' still avoids T. Let H = {v : deg_{G'} v ≥ m}.

- Suppose |H| ≥ m+1. Deleting an edge uv removes from H only those of u, v that lie in H with
  degree exactly m. By minimality, every edge therefore has both ends in H with degree exactly m.
  So G' is m-regular on H, and every other vertex is isolated.
- If |H| ≥ m+2, deleting any edge keeps |H| ≥ m, which is a contradiction.
- If |H| = m+1, then G'[H] = K_{m+1}, which contains T. Again a contradiction.

So |H| = m. Put L = H and S = V \ H.

- An edge inside S could be deleted, so S is independent.
- Suppose u ∈ L has degree > m. If u had a neighbour in S, that edge could be deleted. So all of
  u's neighbours lie in L, giving degree ≤ m−1, a contradiction.

So every vertex of L has degree exactly m. ∎

(Lemma 2 also gives deg(s) ≤ m−1 for s ∈ S. This is not used in the final encoding.)

**Lemma 3 (leaf re-attachment).** Let T have m vertices. Let T' be obtained from T by deleting a
set D of leaves. Suppose φ embeds T' into a graph in which every parent of a deleted leaf is mapped
to a vertex of degree ≥ m−1 (for instance any L-vertex of a reduced host). Then φ extends to an
embedding of T.

*Proof.* Attach the leaves one parent p at a time. Suppose p has r deleted leaves. At that moment
at most m−1−r vertices other than p are used. So p has at least (m−1) − (m−1−r) = r free
neighbours. ∎

Consequently, a reduced host avoiding T falsifies no **avoidance clause** of the following kind:
"not all of the edges φ(T') are present", where φ embeds T minus some leaves, and every parent of
a deleted leaf is mapped into L.

**Symmetry breaking (Lemma 4).** The group Sym(L) × Sym(S) acts on reduced hosts. Write the
adjacency matrix row-major on the upper triangle, with vertex order L then S. Let P(A) be the
condition A ≤_lex A^τ for every adjacent transposition τ = (i, i+1) inside L or inside S.

Every host has an isomorphic copy satisfying P. Start from the host and, while some τ has
A^τ <_lex A, replace A by A^τ. This strictly decreases a finite order, so it terminates, and it
terminates at a matrix satisfying P.

The degree constraints and the set of all avoidance clauses are invariant under the group. So:
if base ∧ P ∧ (any subset of avoidance clauses) is UNSAT, then no reduced host avoids T.

P is encoded as Codish et al.'s row comparison, "row i ≤_lex row i+1, ignoring columns i and i+1".
Our tests compare this CNF directly with the definition A ≤ A^τ:

- exhaustively for m = 3, 4;
- on samples for m = 5 to 12;
- with descent-reaches-P checked exhaustively for m = 3, 4.

## 4. Computation

All sources are in `src/`. Each of the 434 tree instances for m = 3 to 11, and the 550 non-path trees
for m = 12, runs this pipeline:

1. **`gen.py`** writes `base<m>.cnf`. It has 176 edge variables at m = 11: x(u,v) for L–L pairs and
   y(u,s) for L–S pairs. It encodes "deg(u) = m for every u ∈ L" with a full totalizer, and adds the
   lex constraints P. At m = 11 the base has 1401 variables and 6511 clauses. At m = 12 it has
   210 edge variables, 1714 variables and 8278 clauses.
2. **`cegar.cpp`** (CaDiCaL library, incremental) runs a CEGAR loop:
   1. solve, and read the host off the model;
   2. search the host for copies of T, preferring embeddings of the core (T minus all leaves) with
      every leaf-parent in L;
   3. add up to K = 1000 distinct avoidance clauses per round, each with its witnessing map
      (`t<i>.avoid`);
   4. repeat until UNSAT.

   Every one of the 434 runs (and the 550 at m = 12, §4.1) ended UNSAT. At m = 11, all 235 trees took about 3040 CPU-s in total.
   The hardest was the path P11: 311 rounds, 311k clauses, 528 s.
3. **`certify.sh`** builds `full = base + avoidance clauses` and then:
   - **`check_avoid.py`** (independent checker): regenerates the base and compares it clause by
     clause. For each avoidance clause it re-verifies the recorded map: deleted vertices are leaves
     whose parent lies in L; the map is injective on kept vertices; no S–S edges are used; and the
     clause is exactly the negation of the kept edges.
   - **CaDiCaL 3.x, fresh run, binary LRAT → `cake_lpr`** (CakeML-verified checker, arm8 build,
     sha256 of the shipped sources checked): `s VERIFIED UNSAT`.
   - **kissat, DRAT → drat-trim**: an independent second solver and checker (`dratpath.sh`).
   - Proof files are deleted after checking, and hashes are kept.

Results: `runs/cert_m<m>.jsonl` (checker, CaDiCaL, cake_lpr; one row per tree) and
`runs/drat_m<m>.jsonl` (kissat/drat-trim). CNF sha256 values agree between the two files.

| m (n) | trees | check_avoid OK | cake_lpr VERIFIED | drat-trim VERIFIED | CaDiCaL proof time | LRAT total |
|---|---|---|---|---|---|---|
| 3–10 (6–21) | 199 | 199 | 199 | 199 | 15 s | small |
| 11 (22, 23) | 235 | 235 | 235 | 235 | 1390 s (max 813 s, P11) | 1.57 GB (max 588 MB) |
| 12 (24, 25) | 551 | 550 | 550 | 550 | 10996 s (max 2276 s, tree 21) | 12.4 GB (max 1.25 GB, tree 28) |

At m = 12 the one tree without a certificate is P12 (tree 0). It is handled in §4.1.

### 4.1 m = 12 (n = 24, 25)

- **Trees:** 551 trees on 12 vertices (`runs/trees12.txt`), in bijection with networkx.
- **CEGAR:** K = 1000 to 5000 clauses per round. Every one of the 550 non-path runs ended UNSAT,
  using about 11,500 CPU-s in total. The hard cases are max-degree-3 spiders and caterpillars with
  long legs. The longest CEGAR runs were tree 28 (1453 s, 1.28M clauses), tree 5 (1206 s, the
  largest at 1.46M clauses) and tree 21 (1198 s).
- **Certification:** each run went through `certify.sh`: check_avoid, CaDiCaL LRAT checked by
  cake_lpr, and kissat DRAT checked by drat-trim. At m = 12 the kissat/drat-trim results are in
  the same row of `runs/cert_m12.jsonl`, not in a separate `drat_m12.jsonl`. The file has 556 rows:
  6 trees were certified twice because of a restart, and every row is OK. All 550 distinct trees
  pass all three checks.
  - Proof generation took 11.0k s with CaDiCaL and 10.8k s with kissat.
  - Checking took 1.3k s with cake_lpr and 9.3k s with drat-trim.
  - The proofs totalled 12.4 GB of LRAT and 5.8 GB of DRAT. All were deleted after checking, with
    hashes kept.
  - The clause files are kept in `runs/m12/t<i>.avoid.gz`.
- **P12 (tree 0) is not SAT-certified.** CEGAR for the path was tried with K = 20000. After
  4 h 07 min it had 5.72M avoidance clauses, each SAT call took more than 10 min, and it had not
  converged. For comparison, P11 needed 311k clauses and gave a 588 MB LRAT proof. Even if this run
  had ended UNSAT, a proof for a 420 MB CNF would not fit on this machine (about 6 to 11 GB of free
  disk). We therefore stopped it.
- **P12 by a published theorem.** Bazgan, Li and Woźniak, "On the Loebl–Komlós–Sós conjecture",
  J. Graph Theory 34 (2000) 269–276, prove the following.

  > **Theorem 4.** If G is a graph on n vertices with at least n/2 vertices of degree at least k,
  > then G contains a path of length at least k.

  Here "length" counts edges, so a path of length r−1 is P_r. For Statement(24): G has n = 24
  vertices, and at least 12 of them have degree ≥ 12. Taking k = 12 gives a path with ≥ 12 edges,
  hence a copy of P12.
- **Assembling Statement(24).**
  - Every tree on 12 vertices is either P12, covered by Theorem 4, or one of the 550 certified
    trees.
  - Trees on fewer vertices are handled by Lemma 1.
  - Lemma 2 applies tree by tree, so mixing a cited argument for one tree with SAT for the rest is
    sound.
  - Statement(25) follows by Lemma 0.

### 4.2 m = 13 (n = 26, 27): attempted, stopped, partial (2026-12-01)

**Status:** 71 of the 1301 trees are fully certified: trees 1227–1290, 1292–1294 and 1297–1300 in
`runs/trees13.txt`. Each has check_avoid OK, cake_lpr VERIFIED UNSAT and drat-trim VERIFIED. The
other 1229 non-path trees are not certified. **This does not extend the claim:** n ≤ 25 stands.

**P13 by the cited theorem.** P13 is tree 5 at m = 13; the generator's ordering differs for odd m.
Bazgan–Li–Woźniak Thm 4 applies with n = 26 and k = 13. At least 13 vertices of degree ≥ 13 give a
path with ≥ 13 edges, i.e. ≥ 14 vertices, and that contains P13, which has 12 edges.

**Pipeline changes for m = 13.** The checks are the same; only the plumbing changed.
- `src/pipeline_s.sh` has CEGAR write its clauses straight into `runs/m13/t<i>.avoid.gz`, the kept
  reference copy.
- `src/certify_s.sh` regenerates the CNF on the fly for each consumer. CaDiCaL's binary LRAT goes
  through a FIFO into cake_lpr, and kissat's binary DRAT goes through a FIFO into drat-trim's stdin
  (`-i`).
- Sizes and sha256 of both proof streams are recorded, so no proof or CNF touches the disk.
- On m = 12 tree 300 this reproduces the stored CNF, avoid, LRAT and DRAT hashes and sizes exactly.
  A truncated clause file is correctly reported as SAT and NOT VERIFIED.
- Every row records K, which was 5000 throughout, and the sha256 of the cegar binary.
- `src/diskwatch.sh` pauses our own workers below 4.3 GB free.
- `src/todo.sh` detects the path automatically rather than assuming it is tree 0.

**Why stopped.** The run was not feasible within about 12 h on this shared machine.
- Even the most star-like trees reached 479k avoidance clauses (tree 1227), about 5× comparable
  m = 12 trees. The hard m = 12 trees already needed 1.3–1.5M clauses, so the long-legged m = 13
  trees would plausibly need several million. That is the range where P12's CEGAR stopped
  converging.
- Load from other workloads reached 136 on 11 cores. The machine also rebooted once mid-run.
- Swap growth from other workloads pushed free disk to 1.9 GB. While that lasted, the watchdog kept
  our workers paused.

**Provenance (fixing an earlier documentation gap).** `runs/m13_build.txt` records the sha256 values
used for the m = 12 and m = 13 runs:
- src/cegar `85e4b833e2cb3978…` and cegar.cpp `74354f72e4773f2f…`;
- gen.py, check_avoid.py, the pipeline scripts, the CaDiCaL 3.1.0, kissat 4.0.4, drat-trim and
  cake_lpr binaries, and the base and tree files.

The binary's mtime is 2026-11-29 19:15. It predates the m = 12 relaunch (about 19:48) and all of
m = 13. A few m = 12 rows from the first launch, at about 19:00, may predate it and are tied to
their CNFs only by hashes. macOS builds are not bit-reproducible. We therefore tied the binary to the
source behaviourally: rebuilding cegar.cpp gives byte-identical clause files on m = 13 trees 1200,
900 and 600. The m ≤ 11 runs predate this record. Their outputs are tied to the checked CNFs only by
the hashes in `cert_m*.jsonl`, which is all soundness needs, since CEGAR output is fully re-checked.

## 5. Validation of the encoding (`src/validate.py`, `src/independent.py`, `src/check_trees.py`)

- **Trees:** our AHU-based lists for k = 3 to 12 are in bijection with
  `networkx.nonisomorphic_trees` (WROM algorithm): 235 trees at k = 11, 551 at k = 12.
- **T1 (totalizer):** projected models are exactly the m-subsets of the 2m−1 incident edges, for
  m = 3 to 12 (C(21,11) = 352,716 models at m = 11; C(23,12) = 1,352,078 at m = 12).
- **T2 (base without symmetry breaking):** the model set equals the brute-force set of hosts with
  all L-degrees exactly m: 136 at m = 3, 25,329 at m = 4.
- **T3 (symmetry breaking):** the CNF equals the predicate P, exhaustively for m = 3, 4 and on 300
  samples for each m = 5 to 12. Descent reaches P from every host for m = 3, 4.
- **T4 (discriminating end-to-end):** at m = 3, 4 with L-degree d < m, T-free hosts exist. For each
  (m, d, k, tree):
  - the brute-force count of T-free P-hosts equals the model count of an independent eager
    encoding;
  - CEGAR (with leaf deletion off, since Lemma 3 does not apply here) answers SAT exactly when
    brute force finds a host.
- **T5 (Lemma 3 sanity check):** on sampled reduced hosts at m = 4, 5, 6, a core embedding with
  leaf-parents in L always extends to T.
- **Independent second encoding (`independent.py`):** this does not import `gen.py` and uses no
  symmetry breaking and no Lemma 3. It uses a naive binomial cardinality encoding, all full-tree
  embeddings, networkx trees, and pysat. All trees are UNSAT for m = 3 to 6 (n ≤ 13), agreeing with
  the main pipeline.

Logs: `runs/validate.log` (57 PASS, ALL PASS), `runs/validate_m12.log` (T1 and T3 at m = 12, ALL
PASS), `runs/independent.log`. (After the certification
run, `cegar.cpp` was rebuilt with one change: the k ≤ m guard is relaxed in NOLEAF validation mode,
so that T4 can test k > m. Production behaviour is unchanged, and regenerated clause files are
deterministic (but NOT byte-identical to the recorded files with the current cegar.cpp, which has later untracked changes; the kept .avoid.gz files are the reference and are fully re-checked).)

## 6. Trust base (honest)

The result rests on:

- **Lemmas 1–3 and the descent argument (Lemma 4).** Short, pen-and-paper, written above. Only
  Lemma 0 is in Lean.
- **The correctness of the base encoding** (`gen.py`: totalizer and lex constraints). This is the
  weak point. It is supported by tests T1–T3, exhaustive for m ≤ 4 and sampled for m ≤ 12. The
  degree part is checked exhaustively at the real sizes m = 11 and 12.
- **`check_avoid.py`**, which is ~100 lines and independent of the CEGAR code, and is what ties each
  clause to an actual copy of T.
- **`cake_lpr`** (formally verified LRAT checker). drat-trim is a second, unverified path with a
  different solver.
- **Completeness of the tree list**, cross-checked against networkx (k ≤ 12).
- **For n = 24, 25 only:** Bazgan–Li–Woźniak (2000), Theorem 4, used for the single tree P12. This
  is a peer-reviewed, 8-page argument that we cite but have not re-checked. Nothing at n ≤ 23 uses
  it.

The CEGAR program is **not** trusted: its output is fully re-checked. For n ≤ 23 there is no
dependence on published embedding theorems (Piguet–Stein, Bazgan–Li–Woźniak, etc.), unlike earlier
work. For n = 24, 25 the dependence is exactly one theorem, applied to one tree, P12.

## 7. Caveats

- This is the vertex form only (see §1).
- m = 13 is only partially done (71 of 1301 trees, §4.2) and is not part of the claim.
- The result is n ≤ 25 (n ≤ 23 SAT-only), nowhere near Zhao's ineffective n0. It does not prove
  the conjecture.
- At m = 12 the path P12 rests on a cited theorem, not on our certificates. A SAT certificate for
  P12 would need either a much stronger reduction for paths or far more disk than this machine has
  (§4.1).
- The Lean file covers only the statement, n ≤ 3, and the odd-from-even step. The SAT part is not
  formalised: proving the encoding faithful in Lean is the expensive part. Checking 1.6 GB of LRAT
  in the kernel is unrealistic without `native_decide`, and m = 12 adds another 12.4 GB.
- Avoidance-clause files can be regenerated deterministically (`src/runall.sh 11 1000`, fixed
  seed). They are kept gzipped in `runs/m<m>/`. CNF and proof files were deleted after checking.
  At m = 12, K was 1000 for some trees and 5000 for others, and the K used per tree was not logged.
  The kept `runs/m12/t<i>.avoid.gz` files, whose sha256 values are in `cert_m12.jsonl`, are the
  reference copies. Re-running CEGAR may give different clause sets.

## 8. Reproduce

```
cd open-problems/erdos-580
# tools: tools/cadical, tools/kissat, tools/drat-trim, tools/cake_lpr (built from source), tools/venv (python-sat, networkx)
python3 src/gen.py trees 11 > runs/trees11.txt
python3 src/gen.py base 11 runs/base11.cnf
TLIM=1800 src/runall.sh 11 1000          # CEGAR, 3 threads, ~20 min wall
# (or reuse the kept clause files: gunzip runs/m11/t*.avoid.gz — regeneration is deterministic (but NOT byte-identical to the recorded files with the current cegar.cpp, which has later untracked changes; the kept .avoid.gz files are the reference and are fully re-checked), fixed seed)
CAKE_HEAP=1000 PAR=3 src/certall.sh 11   # check_avoid + CaDiCaL LRAT + cake_lpr
src/dratpath.sh 11 <tree>                # kissat DRAT + drat-trim (second path)
tools/venv/bin/python src/validate.py; tools/venv/bin/python src/independent.py 3 4 5 6
tools/venv/bin/python src/check_trees.py runs/trees11.txt 11

# m = 12 (all trees except P12): per-tree pipeline = CEGAR + certify.sh (both proof paths in one row)
python3 src/gen.py trees 12 > runs/trees12.txt; python3 src/gen.py base 12 runs/base12.cnf
src/m12todo.sh 12 > runs/m12_todo.txt     # trees without a fully verified row (excludes tree 0 = P12)
cat runs/m12_todo.txt | K=5000 TLIM=7200 xargs -P 2 -I{} src/pipeline.sh 12 {}
# pipeline.sh takes a per-tree lock dir runs/m12/lock<i> (remove stale ones before a re-run);
# certify.sh caps proof-file size at (free disk - 2 GB)/2, and pipeline.sh waits for >= 3 GB free
VM=12 tools/venv/bin/python src/validate.py T3r T1
tools/venv/bin/python src/check_trees.py runs/trees12.txt 12
```

Next targets:

- A SAT-only certificate for P12, which would remove the citation. This needs a path-specific
  reduction, since plain CEGAR did not converge at 5.7M clauses.
- m = 13 (n = 26, 27; 1301 trees). This was attempted (§4.2) and stopped at 71 trees. It needs
  either a stronger reduction for the long-legged trees or a dedicated machine, likely days of CPU
  time. The streaming pipeline removes the disk bottleneck.

## Audit (2026-11-30): CONFIRMED for n ≤ 25 (vertex form). See audit/AUDIT.md.
Independent encodings, lemma brute force, all 84.7M avoidance clauses re-checked, sample re-solves with CaDiCaL+DRAT, and BLW Thm 4 checked in the authors' PDF. Scope: vertex form only (trees on ≤ n/2 vertices), not the edge form. DRAT verdicts for m ≤ 11 are in drat_m*.jsonl. The statement equals formal-conjectures PR #7133.
