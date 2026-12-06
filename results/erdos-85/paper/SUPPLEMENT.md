# Supplement to "The Ramsey numbers R(C4,K_{1,39})=46 and R(C4,K_{1,42})=49"

This file holds the file names, hashes, run logs and timings behind Sections 5–7 of the paper. They were moved out of the paper so that it reads as mathematics; nothing here is needed to follow the proofs. All paths are relative to this folder's parent (`results/erdos-85/` in the public repository).

Tools: CaDiCaL 3.1.0 is built in `tools/cadical`, and `cake_lpr` is built from its release sources in `../erdos-580/tools/cake_lpr` (the generated assembly plus `basis_ffi.c`). Kissat 4.0.4, `drat-trim` and `lrat-check` come from the `drat-trim` repository. The `tools/` folder is not in the public repository; build these tools yourself. The scripts call `tools/venv/bin/python`; any Python 3 with `pysat` and `networkx` works.

## Section 5: the n = 46 certificate

| Item | Value |
|---|---|
| Formula | `python scripts/gen46.py --sym -o n46v2s.cnf`: 118,106 variables, 815,586 clauses |
| CNF SHA-256 | `9931f1edf5ac6385579fe305d4a19e8f6d9d3f0e115187430699991c4b8a67ba` |
| Generator `gen46.py` SHA-256 | `c600bb87a5e956ac8b5d067ae1645000dc8ee39298bdccd47c834c188cbba281` (136 lines) |
| Kissat 4.0.4 | UNSAT in 216 s; DRAT proof 279,552 KiB |
| DRAT proof SHA-256 | `d3458ebb1e6844985a6b19d7d5a5703fa9531bef19dd16dba2cd840edb44d861` |
| `drat-trim` | `s VERIFIED` in 369 s; core 71,803 / 815,586 clauses and 1,690,279 / 3,104,637 lemmas |
| CaDiCaL 3.1.0 (`--lrat=true --binary=false`) | UNSAT in 339 s; textual LRAT 1,392,960 KiB |
| LRAT proof SHA-256 | `f428e98f8ff6a9001b9fda16779c85b8cc3f5f43692dcb9b364d44dfb20c21a9` |
| `cake_lpr` | `s VERIFIED UNSAT` in 69 s |

Records: `results/cert46/hashes.txt` (formula and generator hashes), `results/cert46/results.txt` (Kissat and `drat-trim` output), `results/cert46/cake_lpr.txt` (CaDiCaL and `cake_lpr` output, written by `scripts/cake46.sh`), `results/cert46/results_t2.txt` (the t_v = 2 formula of the Remark). The symmetry-group check is `audit2/check_group.py`. The positive controls and the internal audit scripts for n = 46 are in `audit2/`.

## Section 7: the n = 49 certificate

### Files

- Witness for R(C4,K_{1,41}) >= 49, a 7-regular C4-free graph on 48 vertices: `results/aut/G_48_3-0.txt`.
- The 126 orbit representatives m: `results/mvec_reps.txt`.
- Case A (s >= 3): formula `results/r49_s3.cnf` (not in the public repository, since `*.cnf` files are excluded; regenerate it) from `gen.py 49 7 --mode rigid --symbreak --s3 --slots` (15,274 variables, 663,608 clauses), SHA-256 `6323c9d2e36b926e8512465b8894521a149186980ac61640a305da9819b7f51e`; generator `scripts/gen.py`, SHA-256 `40bcc041c8fb2d20a7fff5f0f47533b4599cae9d711433103e390faf5b8c9484`. The 26 cubes are in `results/cubes49_s3.txt` (from `cubes.py 7 --s3`). Leaf results are in `results/cert/s3/results.txt` (total solve and check time 5,916 s), and the coverage result is in `results/cert/complement.txt`.
- Case B (s = 1): one folder per case, `results/cert49/<m>/`. Each holds `cnf_sha256.txt` (the hash of F_m), `adapt/nodes.txt` (one line per record: cube, verdict, time) and `adapt/children.txt` (the children of each split). The four cube-and-conquer cases (22222222, 22222221, 22222211, 22222121) also hold the lookahead leaves and the DRAT leaf results.
- Status and statistics: `scripts/audit49.py [--case m]`, `scripts/stats49.py` (`--list-used` writes the 76,379 used Case B records as JSON lines; SHA-256 of that output begins `f1feecc2`).

### Times omitted from Table 2

| Records | Logged solve+check time |
|---|---|
| LRAT nodes used | 289.2 h |
| DRAT cube-and-conquer leaves | 8.0 h |
| Case s >= 3 | 1.6 h |
| Unlogged time-outs before splits (estimate, 300 s per split record) | 99.0 h |
| All records, used or not | 298.9 h |

Times are wall-clock seconds per job (one solver and one checker running at the same time), summed over jobs, on a shared machine.

### Records not used by any certificate

The `adapt/nodes.txt` files hold 72,241 refutation records. These are the 72,235 LRAT records, all of them used, plus 6 DRAT records from an aborted run, which are not used. The files also hold 1,188 split records, of which 1,162 are used.

`results/cert49/22222222/adapt/nodes.txt` begins with 19 records from an aborted earlier run. `stats49.py` and the audit's resolver both confirm that no certificate uses them.

### Formula hashes of the four cube-and-conquer cases (detail)

`cnf_sha256.txt` is written when a scheduler (re)starts a case, not with each record. The four cube-and-conquer cases ran their lookahead, coverage check and Kissat leaves on 2 December 2026, before `gen49.py` was first committed later that day. The hash lines that `case49.sh` would have written were never recorded. So at first these runs were tied to the current F_m only by history: the recorded hashes are identical at two later commits, and `gen49.py` has not changed since it was committed. The audit closed the gap. It reproduced all 126 hashes, re-checked the four coverage statements against freshly generated formulas, and re-solved all 2,978 cube-and-conquer leaves against freshly generated, hash-checked formulas, checking each proof with `cake_lpr`.

### The audit

- **Plan:** `AUDIT49_PLAN.md`, followed at the commit with the final records, `ec344d3115b8bb1733340dd2942d8795866b5b85` (`results/audit49/commit.txt`).
- **Report:** `AUDIT49_REPORT.md`.
- **Logs and outputs:** `results/audit49/`. The manifest is `manifest.txt`, and the file names follow the steps of the plan:
  - `step3_check_group49.txt`: the L_m checks.
  - `step4_rehash.txt`: the formula hashes.
  - `step6_resolver3.txt`: the third resolver.
  - `step7_*`: the sample re-check.
  - `step7b_*`: the cube-and-conquer leaves.
  - `step8_s3_*`: Case A.
  - `step10_*`: the second encoder `indep49.py` and its comparison script `indep49_compare.py`.
  - `step9*`: the positive controls.
- **Sampling seed:** 3032150907, the first 8 hex digits of `sha256("AUDIT49-step7|" + HEAD commit)`. The selection was made with:

  ```
  python scripts/stats49.py --list-used > used.jsonl
  python scripts/recheck49_cake.py select used.jsonl sel.jsonl --seed 3032150907
  python scripts/recheck49_cake.py run sel.jsonl results/audit49/step7_recheck.tsv --workers 6
  ```

### Re-checking every record (not yet done)

The paper (Section 7.5) gives the commands. `--sample 75118` selects every leaf that is not a direct root: 72,235 + 2,978 − 95. The selection also adds every coverage record and the 95 direct roots. Expect roughly 290 CPU-hours.

### Positive controls (development history)

- **Earlier normalisation for Case A.** `canon_test.py` checks an earlier normalisation for Case A, used in a first round of computations. Instead of condition (A2) of the paper, it moved a block with the largest internal matching to `B_0`. It passed in every trial with satisfiable assumptions: 17 of 20 for k = 5, and 9 of 10 for k = 7. There were no failures. This control does not bear on the normalisation used in the paper, which is tested by `canon_s3_test.py` (seed 20261205).
- **Unseeded scripts.** `test46_sym.py` and `canon_test.py` use unseeded `random`, so their runs cannot be reproduced bit for bit.
- **Lost logs.** Earlier development runs of the first two controls gave similar results, but their logs were not kept. The archived runs in `results/audit49/step9*` replace them.

## Version history

- **v1** (2 Dec 2026), doi:10.5281/zenodo.24768980. It proved R(C4,K_{1,39}) = 46 and reported 121 of the 126 n = 49 cases as certified.
- **v2** (5 Dec 2026), doi:10.5281/zenodo.24886511. All 126 cases were certified, and Lemma 1.3 and Corollary 1.4 were added. The n = 46 formula was also certified with `cake_lpr`, and the n = 49 records were audited. Corrections:
  - `gen46.py` has 136 lines (v1 said "roughly 150").
  - Lemma 2.1 holds for every C4-free graph.
  - The bounds are now cited from their direct sources.
  - A footnote was added on Boza's m = 39 cell.
- **This version** (6 Dec 2026). The presentation was cleaned for arXiv:
  - The Case A conditions were relabelled (A1)–(A5). In v2 they were (S1), (S3), (S4), (W) and (S5).
  - File names, hashes and timings were moved into this supplement.
  - The version-history section was removed.
  - The full re-check commands were added.

  No mathematical change.
