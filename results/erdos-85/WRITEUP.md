# Erdős #85: exact values of f(n) near n = 49 (C4-free graphs with minimum degree 7)

f(n) is the least k such that every n-vertex graph with minimum degree ≥ k contains a C4. Erdős asked whether f is (eventually) monotone.
f(m) = min{k : m ≥ R(C4,K_{1,m−k})}, so the question "is there a C4-free graph on m vertices with δ ≥ k?" is equivalent to "is R(C4,K_{1,m−k}) > m?".

## 0. Summary of round 2 (2026-12-02)
- **NEW: f(46) = 7.** There is no C4-free graph on 46 vertices with minimum degree ≥ 7. Equivalently **R(C4, K_{1,39}) = 46**. This was listed as 46–47 in Radziszowski's survey DS1.18 (2026) and as "/46" in Boza 2409.12770 v2.
  - The proof combines a short hand argument (LEMMA.md, "Round 2: n = 46") with two DRAT certificates, both checked by drat-trim (§2).
  - Together with the known values f(45) = f(47) = 7, f is constant on 45..47. So this case does **not** break monotonicity.
- **n = 49: still open, with a sharper reduction.**
  - Two or more degree-8 vertices: refuted (round 1).
  - Exactly one degree-8 vertex: 126 cases by block matching sizes ("m-vector"). Every case uses lex-leader symmetry breaking and is certified by DRAT or streamed-LRAT proofs. **52 of 126 cases are certified.**
  - The remaining cases are those with many blocks spanning 2 edges, including the "core" m = 22222222. They are far from finished: hundreds of cube-and-conquer leaves at 1–15 min each, on a heavily loaded machine.
- Status check, 2026-12-02 (STATUS_CHECK.md): all four cases f(46), f(49), f(51), f(53) were still open before this work.

## 1. Context: which small values are open (from Boza 2409.12770 v2 and DS1.18)
| n | 40–45 | 46 | 47 | 48 | 49 | 50 | 51 | 52 | 53 | 54–58 | 59–62 | 63 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f(n) before | 7 | 7/8 | 7 | 8 | 7/8 | 8 | 7/8 | 8 | 7/8 | 8 | 8/9 | 9 |
| f(n) now | 7 | **7** | 7 | 8 | 7/8 | 8 | 7/8 | 8 | 7/8 | 8 | 8/9 | 9 |

f(49) = 7, f(51) = 7 or f(53) = 7 would each be a small non-monotonicity, because f(48) = f(50) = f(52) = 8.
Witnesses re-derived here: a 7-regular C4-free graph on 48 vertices (found by SAT with an imposed order-3 automorphism, `results/aut/G_48_3-0.txt`); the Hoffman–Singleton graph on 50 vertices; and a 52-vertex graph obtained by deleting 5 vertices of the polarity graph ER_7 (`results/er7_52.txt`). All are checked by `scripts/verify.py`.

## 2. f(46) = 7: the proof
Full hand argument: LEMMA.md, section "Round 2: complete hand argument for n = 46". In outline:
1. G is 7-regular, and every vertex v lies in t_v ∈ {2,3} triangles. The proof is an edge count from N(v) to the outside, using the fact that in a C4-free graph N(v) induces a matching and an outside vertex has at most one neighbour in N(v).
2. **Case t_v = 2 for some v.** The count is tight, so the neighbourhood structure of v is forced. That is the fixed part of `results/n46_t2.cnf` (all C4 clauses + degrees). **UNSAT**: DRAT proof 4.1 MB, drat-trim `s VERIFIED`. This case also has a short hand proof (odd block A_1 of size 5 would have to be perfectly matched; LEMMA.md, "Hand proof of Lemma 2c"), so it does not depend on SAT.
3. **Otherwise t_v = 3 for all v.** Then:
   - every vertex has exactly one edge in no triangle, and these edges form a perfect matching M;
   - G is the edge-disjoint union of 46 triangles (a (46_3) configuration whose Levi graph has girth ≥ 10) and M;
   - the structure around vertex 0, and the internal edges of all seven blocks, are forced up to relabelling.

   This is `results/n46v2s.cnf` (`scripts/gen46.py --sym`). It contains:
   - all C4 clauses;
   - degree exactly 7;
   - the matching M, with: every non-M edge in a triangle, and no common neighbour across an M edge;
   - 110 lex-leader symmetry-breaking constraints for the group permuting the block pairs, swapping the two distance-3 vertices, and permuting inside blocks.

   **UNSAT** in 216 s. The DRAT proof (279,552 KB, sha256 d3458ebb…d861) was checked by drat-trim in 369 s: `s VERIFIED`.

Certificates and hashes are in `results/cert46/`:
- `results.txt`, `results_t2.txt`: proof sizes, proof sha256, verdicts;
- `hashes.txt`: CNF and generator sha256. Re-generating `gen46.py --sym` reproduces CNF sha256 9931f1ed…67ba.

Proofs were deleted after checking (disk cap). They regenerate deterministically: `tools/kissat/build/kissat results/n46v2s.cnf p.drat`, then `tools/drat-trim/drat-trim results/n46v2s.cnf p.drat`.

**Trust base:**
- the hand argument in LEMMA.md;
- the symmetry-breaking argument (lex-leader for any set of group elements is sound);
- `gen46.py` (about 150 lines; it encodes exactly the listed facts);
- drat-trim.

The symmetry-breaking code was tested on a satisfiable group-invariant relaxation (`scripts/test46_sym.py`: 17/17 random solutions descend to solutions of the symmetry-broken CNF).
Independent corroboration: the same instance **without** symmetry breaking (`gen46.py`, no `--sym`) was not solved in 54 min; a plain encoding without the M constraints was not solved in 90 min. So the certificate relies on the symmetry-breaking argument.

## 3. n = 49
Full argument: LEMMA.md, "Round 2: complete argument for n = 49".

**Case split.**
- s ≥ 3, i.e. at least two degree-8 vertices (round 1): 26/26 cubes UNSAT, DRAT-verified, cube coverage verified (`results/cert/s3`).
- s = 1: every vertex other than v has degree 7. Split by m = (m_0..m_7), where block A_b spans m_b ∈ {0,1,2} internal edges, up to the order-384 block-pair group. That gives 126 representatives (`results/mvec_reps.txt`).

**Encoding of each case** (`scripts/gen49.py --mvec m --sym`):
- all C4 clauses;
- degrees;
- the forced structure of v and its neighbours;
- canonical block internals;
- "at most one empty slot" clauses;
- lex-leader constraints for the stabiliser of m in the block-pair group, plus matching-preserving permutations inside blocks.

Symmetry breaking was tested on satisfiable relaxations (`scripts/test46_sym.py`, n=49 mode): 22/22 passed.

**Certification of each case.**
- `scripts/case49_lrat.sh` → `scripts/adapt.py`: CaDiCaL with an LRAT proof streamed through a FIFO into `lrat-check` (no proof on disk). If a case times out, it is split by the lookahead cuber `scripts/lacube.py`, and the split's coverage is certified the same way.
- The four hardest cases first went through a kissat + drat-trim cube-and-conquer: depth-12 trees, with coverage verified by drat-trim.

`scripts/audit49.py` summarises the state.

**Final state (results/cert49/AUDIT.txt):** 52 of 126 s=1 cases certified, all the low-m cases. The four hardest (22222222, 22222221, 22222211, 22222121) are partly done: in each, the cube coverage is verified and several hundred leaves are verified. 70 high-m cases were not started. Runs were stopped at 14:35 on 2026-12-02 because the machine load average was about 99 from other jobs.

**What would finish it:** roughly 50–100 more CPU-hours for the high-m cases at the observed rate. A better cuber, such as march_cu (building it was not permitted in this session), or an extra structural lemma for the core would cut this down.

**Other things tried on the core, without a decisive speed-up:**
- extra lex constraints from 3000 random group elements (slower: 550 s vs about 300 s on a benchmark leaf);
- a global "every non-partner block pair spans ≥ 4 edges" sub-case (not solved in 1 h);
- deeper adaptive splitting;
- implied triangle clauses and common-neighbour counting (round 1).


## 4. n = 51, 53 and symmetric-witness searches
No witness was found for n = 51 or 53.
- Pure vertex deletion from the polarity graph ER_7 is UNSAT for n = 53, 51, 49. It succeeds for n = 52 (`results/er7_52.txt`).
- Deletion plus adding new edges (CEGAR) is UNSAT for n = 53 (`results/er7/add_53.log`).
- SAT with an imposed automorphism σ:
  - n = 51: σ of type 17:0 and 5:1 is UNSAT; types 3:0 and 7:2 time out (900 s).
  - Sanity checks: the same search finds 7-regular graphs on 48 vertices (order 3 and 2) and on 50 vertices (order 5) within seconds to minutes.
- n = 46 circulants and Z_23-bicirculants: none, which is consistent with f(46) = 7.

(UNSAT results for symmetric searches only exclude graphs with that symmetry; they are not proofs about f.)


## 5. Earlier work (round 1), still valid
- Lemma 1 (forced degree-8 vertex for n = k², k odd).
- The s ≥ 3 case for n = 49: 26/26 cubes UNSAT, DRAT-verified, coverage verified (`results/cert/s3`).
- Validation runs and the f(n) table derivation (`scripts/f_from_R.py`).

## 6. How to re-check
- `tools/venv/bin/python scripts/gen46.py --sym -o x.cnf`; `shasum -a 256 x.cnf` should give 9931f1ed…
- `kissat x.cnf p.drat && drat-trim x.cnf p.drat`.
- `tools/venv/bin/python scripts/gen.py 46 7 --s1 --extra results/extra46_t2.txt -o t2.cnf`, then the same.
- n = 49: see §3.

## 7. Caveats
- The UNSAT certificates certify the CNFs. Their meaning rests on the hand lemmas and on the symmetry-breaking arguments in LEMMA.md. These are not formalised in Lean: a Lean proof of UNSAT would need native_decide or a verified checker, which is not standard-axioms.
- f(46) = 7 does not bear on the formal (eventual) statement `erdos_85`.
