# V2 claims ledger: paper/main.tex (version 2, 5 Dec 2026)

One line per numbered statement or number, with where it is supported. Paths are relative to `open-problems/erdos-85/`.
"stats49" means `tools/venv/bin/python scripts/stats49.py --per-case`, run read-only on 2026-12-05 after `ec344d31` (output: certified 126/126, integrity problems 0).
"Boza" means arXiv:2409.12770v2, whose text was re-read on 2026-12-05.

## Numbered statements
- Thm 1.1 (no C4-free G on 46 vertices with δ≥7; R(C4,K_{1,39})=46; f(46)=7): §§2–5 (Lemmas 2.1–2.5, Prop 4.2) + `results/cert46/results.txt` (drat-trim) + `results/cert46/cake_lpr.txt` (cake_lpr); lower bound R≥46 from Boza Remark 12 / DS1.18.
- Thm 1.2 (no C4-free G on 49 vertices with δ≥7; R(C4,K_{1,42})=49; f(49)=7): §7 proof after Table 2; records in `results/cert49/`, `results/cert/s3/results.txt`, `results/cert/complement.txt`; `scripts/audit49.py` → `results/cert49/AUDIT.txt` "certified 126 / 126". The lower bound uses R(C4,K_{1,41})=49 (Boza table) and witness `results/aut/G_48_3-0.txt`. Audit: §7.4, `AUDIT49_REPORT.md` (no error found).
- Lemma 1.3 (f(n+1)<f(n) iff r(m)=r(m+1)=n+1): proof in §1, new in v2, pen and paper.
- Cor 1.4 (f(49)<f(48); f non-decreasing for 4≤n≤47): proof in §1 from Lemma 1.3, Boza table + Remark 12 (r strictly increasing for 2..39, r(40)=47, r(41)=49, r(1)=r(2)=4), Thm 1.1, Thm 1.2. Cross-checked with a /tmp copy of `scripts/f_from_R.py` with R[39]=46 and R[42]=49 set: f(n) for 5≤n≤48 is non-decreasing, f(48)=8, f(49)=7.
- "First known decrease of f" (abstract and §1, hedged "to our knowledge"): Boza Remark 12 says r(m)≥r(m−1)+1 for 3≤m≤39 and "No counterexamples to these inequalities are known for larger values of n". By Lemma 1.3, any decrease at n≥4 would be such a counterexample. No later source was found (STATUS_CHECK.md, re-check 2026-12-02). erdosproblems.com/85 returned 403 on 2026-12-05 and was not re-read.
- "Does not settle #85": the problem is eventual (STATUS_CHECK.md: formal-conjectures `erdos_85 : ∀ᶠ n in atTop, f n ≤ f (n+1)`).
- Lemma 2.1, Lemma 2.2, Lemma 2.3, Def 2.4, Lemma 2.5: proofs in §2 (unchanged from v1; v1 audit in `audit2/AUDIT.md`).
- Lemma 4.1: proof in §4; mechanical check `audit2/check_group.py` (v1).
- Prop 4.2: proof in §4 (v1).
- Remark 5.1: t2 certificate `results/cert46/results_t2.txt`. The cake_lpr check of the t2 formula (LRAT 2,900 KiB) is in `results/cert46/cake_lpr.txt`.
- Lemma 7.1 (Δ=8, rigid neighbourhood, s odd): proof in §7.1 (hand proof; re-read in the audit, AUDIT49_REPORT §3).
- Lemma 7.2 (block facts a–d, slots): proof in §7.1 (AUDIT49_PLAN chain #2).
- Lemma 7.3 (s≥3 ⇒ relabelling satisfies F_A): proof in §7.2. Re-read in the audit. Positive control: `results/audit49/step9c_canon_s3.txt` (33/33) and `step9c_canon_s3_mutations.txt`.
- Lemma 7.4 (s=1 ⇒ some S_m): proof in §7.2. Orbit count 126 = C(9,4) = number of lines in `results/mvec_reps.txt` (AUDIT49_PLAN step 2 script).
- Lemma 7.5 (L_m preserves S_m): proof in §7.2. Mechanical check: `results/audit49/step3_check_group49.txt` (ALL OK, 126 cases, violations=0). Independent L_m equality: `results/audit49/step3_Lm_equality.txt`.
- Prop 7.6 (soundness): proof in §7.2.
- Proof of Thm 1.2 (end of §7.3): Lemmas 7.1, 7.3, 7.4 and Prop 7.6 + certificates.

## Numbers (§1 / abstract)
- r(39)=46, r(40)=47, r(41)=49, r(42)∈{49,50} before, r(43)=51, r(1)=r(2)=4, values for m≤82: Boza v2 table (pdftotext of the arXiv PDF, 2026-12-05).
- Footnote: Boza's cell for m=39 reads "/46". Boza abstract: "eight previously unknown values … for n ≤ 38". Lower bound 46 = 39+⌈√39⌉ (Remark 12); upper bound 47 = Parsons/Corollary 3; DS1.18 46–47 per STATUS_CHECK.md.
- Table 1 values (34–45 → 7, 46 → 7, 47 → 7, 48 → 8, 49 → 7, 50 → 8, 51/53 open, 52 → 8): f_from_R.py logic with updated R (see Cor 1.4).
- 73,397 LRAT and 3,009 DRAT (abstract): sums of Table 2 rows (72,235+1,162; 2,978+4+26+1).
- 279 MB DRAT, 110 permutations: `results/cert46/results.txt` (279552KB), §4.

## Numbers (§§3–5, n=46)
- 1035 variables, 407 fixed pairs, 118,106 variables / 815,586 clauses: v1 and `results/cert46/hashes.txt` (p cnf 118106 815586).
- Kissat 216 s, DRAT 279,552 KiB, drat-trim 369 s, core 71,803 / 1,690,279 / 3,104,637, hashes 9931f1ed…, d3458ebb…, c600bb87…: `results/cert46/results.txt`, `results/cert46/hashes.txt`.
- CaDiCaL 3.1.0 LRAT: solve 339 s, 1,392,960 KiB, sha256 f428e98f…c21a9, cake_lpr "s VERIFIED UNSAT", 69 s: `results/cert46/cake_lpr.txt` (line n46v2s). Run by `scripts/cake46.sh` with flags `--lrat=true --binary=false`. The v1 sentence "CaDiCaL … 309 s; its proof was not checked" is replaced by this run.
- t2 LRAT 2,900 KiB, cake_lpr verified: `results/cert46/cake_lpr.txt` (line n46_t2).
- gen46.py is 136 lines: `wc -l scripts/gen46.py` (and publish/CORRECTIONS.md).
- §6 numbers (1, 2, 6 classes; 90 relabellings; 2867 steps; 17 solutions; 54 min): unchanged from v1 (`audit2/`, WRITEUP.md).

## Numbers (§7, n=49)
- F_A 15,274 variables / 663,608 clauses: header of `results/r49_s3.cnf`. F_A sha 6323c9d2…f51e, gen.py 40bcc041…: AUDIT49_PLAN.md G3; gen.py hash also in `results/cert46/hashes.txt`.
- |P| = 384, 126 orbits: §7.1; AUDIT49_PLAN step 2.
- In-block counts 10 / 11 / 7: `scripts/gen49.py` (transpositions; stabiliser of the matching in S5 minus the identity).
- |L_m| ranges from 69 (22212020) to 471 (11111111); 463 (00000000); 439 (22222222): /tmp recomputation of the gen49.py group logic over `results/mvec_reps.txt`. gen49.py stderr confirms 69, 471, 463 and 439 for these four cases.
- Common part 28,728 variables / 692,076 clauses; +400 variables and +1,199 clauses per constraint; extremes 56,328/774,807 and 217,128/1,256,805: `gen49.py` headers (00000000 without --sym; 00000000, 22222222, 22212020, 11111111 with --sym), each with sha256 equal to `results/cert49/<m>/cnf_sha256.txt`. These were run in /tmp on 2026-12-05 and the files deleted.
- 26 cubes, coverage DRAT, 26/26 DRAT, 5,916 s: stats49 ("s>=3 case: 26/26 … solve+check 5916 s"), `results/cert/complement.txt`.
- 95 direct / 27 adaptive / 4 CNC: stats49 "by type".
- 72,235 LRAT refuted nodes used (incl. 95 direct), 1,162 LRAT coverage used, max depth 7: stats49 "records USED".
- 4,707 CNC leaves, 2,978 DRAT leaves: stats49 CNC line. 1,729 = 4,707 − 2,978 (all have left=0 per case, so they are resolved in adaptive trees).
- 4 DRAT CNC coverage + 1 (s≥3): `results/cert49/{22222222,22222221,22222211,22222121}/complement.txt` and `results/cert/complement.txt`.
- 289.2 h (used adapt records), 8.0 h (CNC DRAT leaves), 1.6 h (= 5,916 s, s≥3), 298.9 h over all records, about 299 h for the used records (289.2+8.0+1.6 = 298.8): stats49.
- 99.0 h unlogged time-outs (1,188 × 300 s): stats49 "NOT logged" line.
- 72,241 node records, 6 DRAT from the aborted run, 1,188 split records: stats49 "all records" line.
- "300 s in most runs": `scripts/sched49.sh` and `scripts/sched49p.sh` (`--tl 300`); the legacy adapt.py used tl=900 (case 11111110, gap G9).
- 19 aborted-run records: `results/cert49/22222222/adapt/README.txt`; unused per stats49 (no integrity problem).
- gen49.py is 142 lines: `wc -l scripts/gen49.py`.
- Hash provenance (the G2 gap): CNC runs 2026-12-02 09:09–11:45 (file mtimes; AUDIT49_PLAN G2). gen49.py first committed in df3bf9b5 at 2026-12-02 17:29 (`git log -- scripts/gen49.py`). Closed by the audit: `results/audit49/step4_rehash.txt` (126/126), `step5_cover_recheck.txt`, `step7b_cncleaves_recheck.tsv`.
- Development-time controls (9/9, 13/13, 36/36, 10/10): LEMMA.md. The paper now mentions them only as "earlier development runs … logs not kept", replaced by the archived runs below.

## Numbers (§7.4 audit, §7.5 trust, §7.6 validation; from AUDIT49_REPORT.md and results/audit49/, 2026-12-05/06)
- Audited commit ec344d31: `results/audit49/commit.txt`. "Separate AI-assisted session, not an outside party": as instructed by the coordinator.
- check_group49 ALL OK on 126 cases: `step3_check_group49.txt`. Orbit re-derivation (126 = mvec_reps.txt): `step2_orbits.txt`.
- 126/126 hashes reproduce; F_A and the cubes byte-identical: `step4_rehash.txt`.
- 4 CNC coverages + s≥3 coverage re-checked (kissat + drat-trim) against fresh formulas: `step5_cover_recheck.txt` (5 × exit=20 VERIFIED).
- 76,379 required records (72,235 VERIFIED + 1,162 SPLIT + 2,978 CNCLEAF + 4 CNCCOVER), identical to stats49 --list-used: `step6_resolver3.txt`. 76,406 = 76,379 + 27 (s≥3: 26 cubes + 1 coverage).
- Sample of 1,642/1,642 cake_lpr-verified (0 failures): `step7_recheck.tsv`. By tally: 95 direct-root, 1,162 SPLIT + 4 CNCCOVER = 1,166 coverage, 288 uniform + 60 stratified + 16 slowest LRAT leaves = 364, and 17 CNC leaves (12 uniform, 2 stratified, 3 slowest). So 381 = 364 + 17 further leaves, and 459 = 95 + 364 LRAT leaves re-solved. Covers 126 cases.
- Seed 3032150907 and its derivation: AUDIT49_REPORT §7.
- 2,961/2,961 remaining CNC DRAT leaves cake_lpr-verified: `step7b_cncleaves_recheck.tsv`. 2,961 + 17 = 2,978.
- s≥3: 27/27 cake_lpr-verified: `step8_s3_cake.tsv`.
- 4,630 records re-solved with cake_lpr = 1,642 + 2,961 + 27 (§7.3 sentence and Changes list). This excludes the 144 independent-encoder runs.
- ≈71,800 un-rechecked adaptive LRAT leaves: 72,235 − 459 = 71,776. About 290 CPU-h for a full re-run: AUDIT49_REPORT "What remains open" 1.
- Negative controls of the pipeline (one negated child removed; truncated proof): AUDIT49_REPORT §7.
- Independent encoder indep49.py: equal adjacency-only clause sets, 636,944 each, for 6 m-vectors: `step10_adjclauses.txt`. 0 disagreements in seeded semantic trials: `step10_semantic.txt`. 144/144 UNSAT with cake_lpr: `step10_indep_recheck.tsv` (95 direct-root + 29 VERIFIED/CNCLEAF leaves = 30 leaves, 15 SPLIT, 4 CNCCOVER). The report's verdict section says "50 sub-problem records"; the TSV has 49 = 30 + 15 + 4, and the paper uses the TSV figures.
- Descent control 95/95 over 6 m-vectors (16+15+15+19+15+15): `step9a_test46_sym_n49.txt`. Relaxation UNSAT for 22111000: AUDIT49_REPORT minor issue 5.
- canon_test 17/20 (k=5) and 9/10 (k=7); the rest were skipped, with no FAIL: `step9b_canon_test.txt`.
- canon_s3_test 33/33, 0/33 before, mutations FAIL: `step9c_canon_s3.txt`, `step9c_canon_s3_mutations.txt`.
- G48 satisfies gen.py 48 7: `step9e_G48_realgraph.txt`.
- No-sym F_22222222 not solved by kissat in 3600 s: `step9d_nosym.txt`.
- cake_lpr built locally from checksummed release sources, and tools were not rebuilt from upstream: `step11_tools.txt`, AUDIT49_REPORT "What remains open" 4.
- audit49.py's weaker legacy rule for 11111110: AUDIT49_REPORT minor issue 2.
- "Direct" = root VERIFIED record of an adaptive tree: AUDIT49_REPORT minor issue 3.
- Abstract "about 71,800 leaves rest on lrat-check alone": as above.

## Placeholders
- None. The \AUDITRESULT box and its macro were replaced by §7.4 "The audit". No \TODO remains.

## Changes after REVIEW_V2.md (2026-12-06), with sources
- R(C4,K_{1,39}) ∈ {46,47} and the lower bound 46: [WuSR, Table 2] (stated for W_40, lower bound from their construction on 45 vertices), as verified by the reviewer (REVIEW_V2.md §3). DS1.18 Table IVa: "39 | 46-47 | WuSR/DyDz2" (DS1 PDF downloaded 2026-12-06, revision #18, April 24, 2026).
- Star/wheel equivalence R(C4,K_{1,n}) = R(C4,W_{n+1}) for n ≥ 6 [ZhaBC1]: DS1.18 item 3.3.x(c).
- Footnote, Boza cell for m=39: v1 reads "≤ 46" (arXiv 2409.12770v1 PDF, re-read 2026-12-06); v2 reads "/46". The other cells "/50" (42), "/52" (44), "/54" (46), "/65" (56) each equal m+⌈√m⌉+1 (Boza v2 table). WuSR is the cited source: reviewer, from Boza TeX source.
- r(40)=47 needed for f(46)=7, cited to [ZhaCC2]: DS1.18 Table IVa "40 | 47 | ZhaCC2".
- r(41)=49 cited to [Boza24, Radz]: DS1.18 Table IVa "41 | 49 | Boza8".
- R(C4,K_{1,43})=51 = [WuSR, Theorem 3] (R(C4,W_44)=51): reviewer (REVIEW_V2.md §3, finding 5). I did not re-read WuSR myself.
- Cor 1.4 proof: now uses r(41)=49 to force m+1 ≤ 40 (reviewer item 13).
- New bib entries WuSR, ZhaCC2, DyDz2, ZhaBC1, ChenZZ7: details copied from the DS1.18 bibliography (and Boza v2 refs [14], [16], [18], which agree).
- Units: 279,552 KiB = 273 MiB (abstract); t2 DRAT 4,096 KiB (`results/cert46/results_t2.txt`: proof=4096KB).
- Lex encoding indices (ε_0..ε_399; clauses for k=1..400 and k=1..399): matches `lex_le` in gen49.py (1 + 400 + 2·399 = 1199 clauses).
- cake_lpr trust base includes basis_ffi.c and the local assembler and linker: AUDIT49_REPORT "What remains open" 4, REVIEW_V2 finding 7. The sources are in `../erdos-580/tools/cake_lpr/` (cake_lpr_arm8.S, basis_ffi.c).
- Seed: "first eight hex digits of SHA-256 of a fixed string followed by the git commit hash of the final records" (AUDIT49_REPORT §7: sha256("AUDIT49-step7|" + HEAD)[:8]; reproduced by the reviewer).
- Sample breakdown: 300 uniform (288 LRAT + 12 CNC), 62 stratified (60 + 2), 19 slowest (16 + 3), total 381. Adaptive-tree LRAT leaves: 348 random + 16 slowest = 364 (step7_recheck.tsv tally).
- Table 2 caption: nodes.txt has 72,241 refutation records = 72,235 LRAT (all used) + 6 aborted-run DRAT (unused), and 1,188 splits of which 1,162 are used (stats49).
- "A cake_lpr re-check of all remaining leaves is under way and will be reported in a subsequent version": inserted at the coordinator's request, who will remove it if the run does not happen. NOT yet supported by any result file.
- Acknowledgements now say only that key computational claims were re-checked (§§5–6, §7.4), with the remaining trust in §5 (Trust base) and §7.5.
- Audit qualifiers: abstract, §1 outline, §5 Trust base, §7 intro, §7.4, Changes and Data availability all say "separate AI-assisted audit session" or "internal (AI-assisted) audit". "Independent encoder" is now "separately written encoder".
- Zenodo: concept DOI 10.5281/zenodo.24763264, which resolves to the latest version (REVIEW_V2 finding 11; the coordinator will push the repository).
- Not done from finding 14: primary sources for f(n)=(1+o(1))√n, Erdős's original papers, and SAT symmetry-breaking related work. No bibliographic details are available in the repo or the sources I read, and I did not cite them from memory. ChenZZ7 was added.
