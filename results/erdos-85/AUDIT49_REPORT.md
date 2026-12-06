# Audit report: f(49) = 7, i.e. R(C4, K_{1,42}) = 49

Audited commit: `ec344d3115b8bb1733340dd2942d8795866b5b85` (results/audit49/commit.txt). Date: 2026-12-05/06.
Plan followed: `AUDIT49_PLAN.md`, steps 0–12. All logs are in `results/audit49/`. Nothing was committed.
`PY=tools/venv/bin/python`; every command is run from `open-problems/erdos-85/`.

## Verdict

**No error was found. The claim chain holds, with the residual trust listed at the end.**

- **Hand proofs.** All six hand arguments are correct as written: Lemmas 49count, 49cons, 49A, 49B and 49inv, and Prop. 49sound.
- **Generators.**
  - `gen49.py` agrees with the paper's definitions, checked against an independently written encoder (`scripts/indep49.py`).
  - The adjacency-only clauses are equal as sets.
  - The cardinality and lex parts agree semantically.
  - The lists L_m are identical in all 126 cases.
  - The independent formulas are UNSAT. This was checked for all 95 directly refuted cases and for 50 sub-problem records of the hard cases, with proofs checked by `cake_lpr`.
- **Re-solving from scratch.** Records were re-solved from scratch with CaDiCaL, and every proof was checked by the formally verified checker `cake_lpr`:
  - 1642 / 1642 records from a seeded sample spanning all 126 cases. These are 476 leaves (including the full root formula of all 95 direct cases) and **every** coverage statement (1162 LRAT splits and 4 CNC coverages).
  - 27 / 27 for the complete s ≥ 3 case.
  - 2961 / 2961 of the remaining DRAT leaves of the four CNC cases. With the 17 already in the sample, this re-solves all 2978 such leaves.
  - Not a single failure.
- **Positive controls.** These pass, including a new control for the `--s3` normalisation (G4). Mutation tests show that this control detects omitted normalisation steps.

What is still taken on trust is listed below under "What remains open". The main item is that about 71,800 of the 72,235 used LRAT leaf records of the adaptive trees are attested only by their original streamed `lrat-check` verdicts.

## Issues found (new)

No **critical** or **major** issues.

**Minor**
1. **Plan is stale on G6.** `audit49.py` was already fixed in commit 9710bcf5. It uses `re.search(r'exit=20 \S+ VERIFIED\s*$', …)` and also requires that `'NOTVERIFIED' not in comp`. Tested on the five relevant strings in `step6_G6_regex_test.txt`.
2. **`audit49.py` still accepts 11111110 through the weak legacy rule** ("DONE with no FAILED, and root.txt exists"). This rule would accept a legacy run without checking its tree.
   - The tree is in fact resolved: one SPLIT of the root into 125 children, with coverage verified and all 125 children VERIFIED. `stats49.py` and the new resolver (below) confirm this.
   - My step-7 re-check includes its coverage record and 3 of its leaves.
   - Recommendation: drop the rule, or replace it with nid-based tree resolution as in `stats49.py`.
3. **`audit49.py` docstring and the paper's wording "Direct" do not match the records.**
   - `summary.txt` contains only `ALLDONE`, so the `DIRECT` branch of `audit49.py` is dead code.
   - The 95 "direct" cases are root `VERIFIED` records in `adapt/nodes.txt`. `audit49.py` reports them as "CERTIFIED adapt"; `stats49.py` reports them as `direct-lrat`.
   - Paper item (i) "Direct: one LRAT record for F_m" is correct in substance.
4. **Numbers in `f49_draft.tex` are stale.** Final values:
   - 95 direct / 27 adaptive / 4 CNC;
   - 72,235 used LRAT leaves (of 72,241 VERIFIED records in all) and 1,162 used LRAT coverage records;
   - 2,978 DRAT CNC leaves; 4 + 1 DRAT coverage statements;
   - max depth 7;
   - logged time: 289.2 h for used adapt records + 8.0 h for CNC + 1.6 h for s ≥ 3 = 298.9 h;
   - unlogged time-outs ≥ 99 h (1188 × 300 s);
   - |L_m| from 69 to 471;
   - F_m has 56,328–217,128 variables and 774,807–1,256,805 clauses.

   E2's "about 41,000 sub-problems" should become about 76,400.
5. **The weakened positive control is unavailable for some m.** For example, `gen49.py --mvec 22111000 --weaken` is UNSAT, and so is `indep49.py 22111000 --weaken --nosym` (both kissat exit 20). It is not a defect: the two encoders agree. But it means that the `--weaken` descent test cannot be run for every m.
6. **`test46_sym.py` and `canon_test.py` use unseeded `random`.** Their runs are not reproducible bit for bit. The new `canon_s3_test.py` and `indep49_compare.py` are seeded.
7. **Leftover temporary directories.** Three `/tmp/e85ad.*` directories (16 MB each, with a FIFO) are left from an adapt2 run killed at 11:06 on 2026-12-05. They are harmless, but were not removed because they are not mine.
8. **Disk and swap.** Disk was 8.4 GB free at the start, not 13 GB. Swap grew to about 6.7 GB during the parallel cake_lpr runs; at its lowest, 5.1 GB was free. The proofs were streamed and never written to disk (see step 7).

## Gaps G1–G10

| Gap | Status | Basis |
|---|---|---|
| G1 proofs not archived | **mitigated** (still open in principle) | Re-solved from scratch and checked by cake_lpr: all 95 direct roots, all 1166 coverage records, 381 further LRAT/DRAT leaves, all 2978 CNC DRAT leaves, and all 27 s ≥ 3 statements. Not re-solved: about 71,800 adapt LRAT leaves. Audit proofs were also streamed, so none were archived. |
| G2 hash provenance of the CNC cases | **closed** | (a) Step 4: all 126 hashes reproduce. (b) Step 5: the 4 CNC coverages re-verified against freshly generated F_m. (c) Step 7: the 4 CNC coverages re-solved and cake_lpr-checked. (d) Step 7b: all 2978 CNC DRAT leaves re-solved against fresh F_m and cake_lpr-checked. The CNC adapt sub-trees ran after `cnf_sha256.txt` was written (Dec 3–4) and are sampled in step 7. |
| G3 s ≥ 3 provenance | **closed** | `r49_s3.cnf` and `cubes49_s3.txt` reproduce byte for byte (step 4). Step 8 regenerates F_A in-process and re-solves all 26 cubes and the coverage. |
| G4 no s ≥ 3 positive control | **closed** | New `scripts/canon_s3_test.py`: 33/33 pass; mutation tests omitting step 4 or step 5 of Lemma 49A FAIL as expected. |
| G5 n = 49 controls unarchived | **closed** | `step9a_test46_sym_n49.txt`: 95/95 descents pass for 6 m-vectors (no FAIL); `step9b_canon_test.txt`. |
| G6 substring bug | **closed** (already fixed in 9710bcf5) | regex test |
| G7 aborted-run records | **closed** | The first 19 lines of 22222222 are identical to `nodes_aborted_run1.txt`. `stats49.py` reports 0 uses. The independent resolver, which skips them, rebuilds exactly the same certificate. |
| G8 time-outs not logged | **open** (documentation only, no soundness impact) | estimate ≥ 99 h |
| G9 legacy format (11111110) | **closed** | Tree resolved by `stats49.py` and by the independent resolver. Its coverage (125 children) was re-solved with cake_lpr. |
| G10 no formal verification | **mitigated** | Every audit re-check in steps 7, 7b, 8 and 10 used cake_lpr (CakeML-verified). Its sources match the release checksums. |

## Step-by-step

### 0. Preconditions
- No solver or scheduler processes were running, and there were no `.lock` or `SAT_FOUND` files.
- `audit49.py` printed `certified 126 / 126`.
- The git tree was clean at HEAD ec344d31.

### 1. Manifest
`results/audit49/manifest.txt` has 455 lines. All the reference hashes match:
- gen.py 40bcc041…
- gen49.py dc462eff…
- cubes.py a4257144…
- adapt2.py a9af355d…
- lacube.py 2aad2acb…
- mvec_reps.txt 83af98f5…

### 2. Case list
`step2_orbits.txt` uses my own code:
- The orbit invariant is the multiset of the 4 unordered pairs {m_{2r}, m_{2r+1}}. It gives 126 = C(9,4) classes.
- A brute-force group closure from 3 generators gives order 384, and its orbits have sizes summing to 6561.
- The set of lex-max representatives equals `mvec_reps.txt`: 126 lines, all distinct, each with its own directory.

The bijection holds by hand. Elements of P permute the pairs and flip inside them, so they preserve the multiset of unordered pairs. Conversely, two vectors with the same multiset are related by a pair permutation followed by flips.

### 3. Hand proofs and the code
- **Lemma 49count.**
  - The A_u are disjoint by fact0(ii), and |A_u| = deg u − 1 − [u matched] by fact0(i).
  - Summing gives 6d − 2t ≤ 48 − d, and with 2t ≤ d this gives d ≤ 8.
  - Since 49·7 is odd, Δ = 8.
  - For d = 8 we get t = 4 and every inequality is tight, so deg u = 7, |A_u| = 5, and the A_u partition V ∖ N[v].
  - The degree sum is 343 + s, so s is odd. Correct.
- **Lemma 49cons.** (a)–(d) and the slot condition: 7 ≤ deg w ≤ 1 + 7, with at most one neighbour per slot. Correct.
- **Lemma 49A.**
  - w ∈ H, because neighbours of a degree-8 vertex have degree 7.
  - Step 2 is sound: w's own block is a slot, so its mate exists, and the second matching edge goes to [2][3].
  - Step 3 is sound: the edges between B_0 and B_j form a partial matching by (b) in both directions.
  - Step 4 is sound: the moves are elements of P that fix pair 0 pointwise and map B_j[t] to B_j'[t]. So S1, S3 and W are kept, and the d-vectors are only permuted. Swapping inside pairs and then sorting the pairs gives S4.
  - Step 5 is sound: no earlier condition involves the internal order of B_1.

  All five steps were also mechanised and tested (step 9c).
- **Lemma 49B.** Correct. The constraint deg = 7 on vertices 1..48 is used only here, and it holds because s = 1.
- **Lemma 49inv and Prop. 49sound.**
  - H^g is the pullback: ij ∈ E(H^g) iff g(i)g(j) ∈ E(H). `gen49.py` uses Y_k = x(g(p), g(q)), which is this definition.
  - The descent from main.tex Prop. sound carries over unchanged.
  - For m_b = 1, the in-block permutations are exactly the 11 non-identity permutations that preserve {0,1}. For m_b = 2 there are 7.
- **Code review.**
  - `gen49.py` `lex_le` encodes X ≤lex Y. Its auxiliary keys are unique: `('lx', L)` and `('lx', L, i)` with L = len(cl), which strictly increases.
  - `gen.py` `lex_geq` encodes X ≥lex Y, with keys `('lexaux', L, i)`.
  - S1, S3, S4, W and S5 in `gen.py` match the paper. S2 is skipped under `--s3`.
  - The C4 clauses use the 3 Hamiltonian cycles of each 4-set.
  - Under `--s3` the degree constraint is `atleast` only (no upper bound). This is a sound weakening (step 3c).
  - `adapt2.py`, `case49.sh`, `run_cube.sh` and `complement_check.sh` record VERIFIED only on solver exit 20 and the checker's verdict line. The leaf files contain no comment or blank lines, so the `sed -n "$((I+1))p"` indexing and the empty-cube-to-empty-clause pitfall do not apply.
- **3b.** `check_group49.py` on all 126 cases prints `ALL OK`, with violations = 0 in every case (`step3_check_group49.txt`).
- **3b, additionally.** I computed L_m independently from the paper text. It equals `gen49.py`'s dumped list *as a set*, with no duplicates, and the 400-pair order is identical, in all 126 cases. |L_m| ranges from 69 to 471 (`step3_Lm_equality.txt`).

### 4. Re-hash
All 126 F_m hashes reproduce, with 0 mismatches. `s3-cnf-OK` (6323c9d2…f51e, 15,274 variables / 663,608 clauses) and `s3-cubes-OK` (ab08a091…). See `step4_rehash.txt`, which also gives the per-case variable and clause counts.

### 5. Coverage against fresh formulas
`step5_cover_recheck.txt`: the 4 CNC cases are hash OK and `exit=20 … VERIFIED`, and so is the s ≥ 3 coverage. The checks used kissat and drat-trim.

### 6. Integrity
`step6_integrity.txt`:
- `certified 126 / 126`; `integrity problems: 0`;
- no `SAT_*` files, and no `NOTVERIFIED`, `FAILED` or `SAT` records;
- 4 × `exit=20 … VERIFIED`;
- all files end with a newline;
- only 11111110 uses the legacy children format;
- the CNC `results.txt` files have dup = 0 and nonVER = 0, and their indices are contiguous from 0.

New: an independent third resolver, `scripts/resolver49_audit.py`, written from the raw records.
- It accepts a leaf only on `VERIFIED(lrat-stream)`, and a CNC leaf only on `VERIFIED(<n>KB)`.
- It attaches legacy children by nid.
- It rebuilds the set of records the certificates require: 72,235 VERIFIED, 1,162 SPLIT, 2,978 CNCLEAF and 4 CNCCOVER.
- This set is **identical** to `stats49.py --list-used` (`step6_resolver3.txt`).

Other cross-checks:
- For each of the 1,162 used SPLITs, the number of children equals the count in a verified SPLIT record. Every child extends its parent cube.
- No leaf cube contains complementary literals.
- All cube literals are edge variables (|var| ≤ 1093).

Hand check of the CNC timestamps: `leaves.txt` was written on Dec 2 between 09:09 and 09:12, and `results.txt` up to 11:45. Indices were checked to be contiguous.

### 7. Spot re-verification from scratch, with cake_lpr
- **Tool.** `scripts/recheck49_cake.py`, a new script. For each record it:
  1. regenerates F_m and requires its hash to equal `cnf_sha256.txt`;
  2. rebuilds the formula exactly: F_m + cube units, plus the negated children for coverage records;
  3. runs `cadical --lrat=true --binary=true`, writing into a FIFO read concurrently by `cake_lpr --CML_HEAP_SIZE=1200`;
  4. passes the record only if CaDiCaL exits 20 **and** cake_lpr prints `s VERIFIED UNSAT`.
- **Why a FIFO.** The proofs were streamed rather than written to disk because only about 8 GB of disk was free. This does not weaken the check: cake_lpr must derive the empty clause from the given CNF.
- **Negative controls of the pipeline.**
  - The proof checked against the CNF with one negated child removed gives `clause index unavailable`.
  - A truncated proof gives `empty clause not derived`.
  - lrat-check also rejects the modified CNF.
- **Seed.** 3032150907 = first 8 hex digits of sha256("AUDIT49-step7|" + HEAD commit). The authors did not choose it.
- **Selection.** `results/audit49/step7_selection.jsonl.gz`, 1642 records, made from `stats49.py --list-used` (sha256 of used.jsonl f1feecc2…):
  - all 95 direct-case roots, i.e. the full root formula F_m;
  - all 1162 SPLIT coverages and all 4 CNC coverages;
  - 2 stratified random leaves for each of the 31 non-direct cases;
  - 300 uniform random leaves;
  - the 20 slowest leaves, of which 19 were distinct after removing duplicates.

  It covers all 126 cases.
- **Command.**
  ```
  $PY scripts/stats49.py --list-used > used.jsonl        # sha256 f1feecc2… (reproduced after the run)
  $PY scripts/recheck49_cake.py select used.jsonl sel.jsonl --seed 3032150907
  $PY scripts/recheck49_cake.py run sel.jsonl results/audit49/step7_recheck.tsv --workers 6
  ```
- **Result: 1642 / 1642 pass**, with 0 hash mismatches and 0 failures, and no heap retries. The passes break down as follows:
  - 459 LRAT leaves: 95 direct roots, 288 uniform, 60 stratified and 16 slowest;
  - 17 CNC DRAT leaves;
  - 1162 SPLIT coverages and 4 CNC coverages.

  The total wall time per job was 6.2 h. The selection files were gzipped afterwards; the sha256 of each uncompressed file is in `selection_sha256.txt`. See `step7_recheck.tsv`; each row includes the sha256 of the exact formula solved.
- **Step 7b (closes G2).** The remaining 2961 CNC DRAT leaves were run the same way:
  - selection `step7b_cncleaves_selection.jsonl.gz`;
  - result `step7b_cncleaves_recheck.tsv`: **2961 / 2961 pass**: 22222222 262, 22222221 669, 22222211 662 and 22222121 1368. The total wall time per job was 4.4 h. With the 17 CNC leaves of step 7, every one of the 2978 used CNC DRAT leaves has now been re-solved against a freshly generated, hash-checked F_m and checked with cake_lpr.

### 8. Full re-run of s ≥ 3 with cake_lpr
Command: `$PY scripts/recheck49_cake.py s3 results/audit49/step8_s3_cake.tsv`.
- F_A was regenerated and is byte-identical to `results/r49_s3.cnf`.
- **27 / 27 pass**: the coverage of the 26 cubes and all 26 cubes, each by CaDiCaL LRAT checked with cake_lpr.
- The total was 5064 s; the largest cube took 899 s.

### 9. Positive controls
- **(a) Lex-leader descent at n = 49 (G5).** Script: `test46_sym.py` on `gen49.py --weaken [--sym]`, 20 trials per m.
  - Results, as trials passed out of trials run: 22222222 16, 21212121 15, 20201010 15, 00000000 19, 21102021 15, 11111110 15.
  - In each m, the remaining trials out of 20 had unsatisfiable random assumptions and were skipped. No FAIL.
  - Log: `step9a_test46_sym_n49.txt`.
- **(b) Round-1 normalisation.** Script: `canon_test.py 5 0 20 --weaken` passes 17 of 20 trials and `canon_test.py 7 0 10 --weaken` passes 9 of 10. The remaining trials were skipped because their assumptions were unsatisfiable. No FAIL.
- **(c) s ≥ 3 normalisation (G4).** New script `scripts/canon_s3_test.py`, seed 20261205.
  - It solves `gen.py 49 7 --mode rigid --slots --weaken` with a random H-vertex w forced to fill all 7 slots, so deg w = 8.
  - It scrambles the solution by a random element of P and random in-block permutations, and checks that the base formula still holds.
  - It applies steps 1–5 of Lemma 49A in Python.
  - In even trials, the other 4 vertices of w's block are capped at degree 7, so that the d-vectors carry information.

  Results:
  - **33/33** canonicalised graphs satisfy `gen.py … --symbreak --s3 --slots --weaken`;
  - 33/33 lie in one of the 26 cubes;
  - 0/33 satisfied the formula before canonicalisation, so the test is not vacuous;
  - mutation tests omitting step 4 or step 5 **FAIL** as they should.

  Logs: `step9c_canon_s3.txt`, `step9c_canon_s3_mutations.txt`.
- **(d) Without symmetry breaking.** `gen49.py --mvec 22222222` without `--sym` (28,728 variables / 692,076 clauses) under `kissat --time=3600` timed out (exit 0 after 3600 s; `step9d_nosym.txt`). This is a weak control. F_22222222 *with* `--sym` also needed cube-and-conquer: about 29 h of logged leaf time. So the time-out shows only that the formula without symmetry breaking is not easy. It does not measure how much the symmetry breaking helps.
- **(e) Real graph.** The 7-regular C4-free G48 satisfies `gen.py 48 7`, so the C4 and atleast encodings accept it. G48 plus one C4-closing edge is UNSAT in 20/20 tries. G48 minus one edge is UNSAT. Log: `step9e_G48_realgraph.txt`.
- **(f)** The semantic comparisons of step 10 are also positive controls for F_m itself.

### 10. Independent generator
`scripts/indep49.py` was written from the paper's definitions, with its own auxiliary encodings:
- a sequential counter for "exactly 7" with full equivalences;
- lex with full prefix-equality equivalences;
- a different cycle enumeration.

Edge variables are numbered 1..1176 as in the paper. (I had read `gen49.py` for step 3; nothing was copied.)

- **Clause sets.** For m ∈ {00000000, 21212121, 22222222, 11111110, 20201010, 22111000}, the adjacency-only clauses of `gen49.py` and `indep49.py` are **equal as sets**: 636,944 distinct clauses each (`step10_adjclauses.txt`).
- **Semantics.** `scripts/indep49_compare.py`, 30 trials per m, seed 2026 (`step10_semantic.txt`).
  - Random models of each encoder's weakened no-sym formula satisfy the other's, and also satisfy a direct Python predicate for S_m^weak.
  - For these graphs and their lex-descended versions, `gen49 --weaken --sym`, `indep49 --weaken` and a direct Python evaluation of v(G) ≤lex v(G^g) for all g ∈ L_m agree: 131 lex-positive and 35 lex-negative graphs.
  - Random planted partial structures got the same SAT/UNSAT verdict from both (11 SAT, 72 UNSAT).
  - **0 disagreements** in total.
  - For 22111000 the weakened formula is UNSAT in both encoders (minor issue 5).
- **Equisatisfiability.** `recheck49_cake.py run … --gen indep`. **144 / 144** UNSAT, each with its LRAT proof checked by cake_lpr (`step10_indep_recheck.tsv`). The records were:
  - the **independent** formula for all 95 direct cases, from scratch;
  - 30 random leaves and 15 SPLIT coverages from the hard cases, plus the 4 CNC coverages, all applied to the independent formula.

  So the certificate's statements also hold for an independently generated F_m.

### 11. Tools
`step11_tools.txt`:
- CaDiCaL 3.1.0, kissat 4.0.4, drat-trim 2e3b2dc (2024-11-25);
- binary hashes are recorded;
- the cake_lpr sources (`cake_lpr_arm8.S`, `basis_ffi.c`, Makefile) pass `shasum -c cake_lpr.sha256` (release of 1 Nov 2026).

Upstream rebuilds of CaDiCaL, kissat and drat-trim were not done.

### 12. Lower bound and table
- `verify.py results/aut/G_48_3-0.txt` gives OK: C4-free, n = 48, 168 edges, degree 7.
- `f_from_R.py` with R[39] = 46 and R[42] = 49 (`step12_f_from_R.txt`) gives f(48) = 8, f(49) = 7 and f(50) = 8. f is non-decreasing on 5 ≤ n ≤ 48, so the sentence in the draft is supported by the table, but only for n ≥ 5.
- The table entries themselves (R(C4,K_{1,41}) = 49, R(C4,K_{1,43}) = 51) were **not** re-checked against Boza / DS1.18, because no external access was allowed.

## What remains open
1. **G1, in part.** About 71,800 of the 72,235 used adapt LRAT leaves are attested only by the original streamed `lrat-check` verdict. A full re-run with `recheck49_cake.py` (selection `--sample` = all leaves) would take about 290 CPU-h.
2. **G8.** Unlogged time-outs; this affects documentation only.
3. **Literature values.** R(C4,K_{1,41}) = 49 and R(C4,K_{1,43}) = 51 need checking against the sources.
4. **Toolchain.** Not rebuilt from upstream. cake_lpr's binary was built locally from the checksummed sources; its correctness rests on the CakeML proofs and the local assembler and linker.
5. **Paper.** The `\TODO`s and E1–E10 in `f49_draft.tex` need the final numbers above (step 13 was not in scope).

## Files added (not committed)
- `scripts/recheck49_cake.py`: re-solve with CaDiCaL and cake_lpr; modes `select`, `run` (`--gen indep`) and `s3`.
- `scripts/canon_s3_test.py`: G4 control.
- `scripts/indep49.py`, `scripts/indep49_compare.py`: step 10.
- `scripts/resolver49_audit.py`: the independent third resolver.
- `results/audit49/*`: all logs, selections and TSVs listed above.
