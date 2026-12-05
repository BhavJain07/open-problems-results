# V3_CLAIMS: numbered statements and numerical claims in paper/main.tex (version 3)

All paths are relative to `open-problems/tamura-shafer/`. Numbering follows the compiled `paper/main.pdf` (17 pages, after the AUDIT_V3 fixes; see the last section). The journal copy (`publish/journals/tamura-shafer/main.tex`) has the same numbering, except for the extra subsection 3.4 (Use of AI tools). "v2" means the claim is unchanged from version 2 (`paper/main_v2.tex`), which was audited in `audit/AUDIT.md` (orders ≤ 7) and `audit/AUDIT2.md` (order 8 non-3-nil, §5). "AUDIT_R3" refers to `round3/AUDIT_R3.md`.

Conventions: "iso" = up to isomorphism; "iso+anti" = up to isomorphism and anti-isomorphism. Counts of 3-nilpotent semigroups in the paper include the null semigroup. OEIS A383885/A383886 exclude it.

## Numbered statements

| # | Statement | Proof / support |
|---|---|---|
| Thm 1.1 | Every S with \|S\| ≤ 8 is globally determined | §8.6 (proof assembling Thms 1.2, 1.3, 5.6, 6.5, 6.8, 6.10, Lemmas 2.1(4), 6.11, 8.1 and the computation of §8) |
| Thm 1.2 | \|S\| ≤ 7 | v2; §§2–4; `results/summary_n7.txt`, `logs/`, `audit/AUDIT.md` |
| Thm 1.3 | order 8, non-3-nilpotent | v2; §7; `ord8/logs/`, `audit/AUDIT2.md` |
| Thm 1.4 | row/column-monochromatic 3-nil S | v2; proved as Thm 5.6 |
| Thm 1.5 | support-twin theorem (intro form) | proved as Thm 6.5. Source: `round3/NOTES.md` Cor 5; AUDIT_R3 "CONFIRMED" |
| Lemma 2.1(1)–(3) | basic facts on P(S), P(S^op) = P(S)^op | v2, proof in text |
| Lemma 2.1(4) | S globally determined ⇒ S^op globally determined | new, proof in text. Also `round3/gen8/README.md` §1 |
| Lemma 3.1 | twin transposition is an automorphism | v2, proof in text |
| Rem 4.1 | order-7 shares (73.7 %, 97.1 %), 670/770 at order 6 | v2; `results/stats_n7.txt`, `WRITEUP.md` |
| Rem 4.2 | order-8 totals reconciliation | see "Counts" below |
| Lemma 5.1 | detection | v2, proof in text |
| Lemma 5.2 | structure | v2, proof in text |
| Lemma 5.3 | functional elements | v2, proof in text |
| Thm 5.4 | one-sided reduction | v2, proof in text |
| Lemma 5.5 | parity | v2, proof in text |
| Thm 5.6 | monochromatic theorem | v2, proof in text |
| Ex 5.7 | exotic automorphisms (order 5: 961 products; order 6 commutative example) | v2; `nil3/` (`nil3/THEORY.md`, `nil3/logs/autorb_n*.log`) |
| Thm 5.8 | frame certificate | v2, proof in text |
| Lemma 6.1 | even and odd fibres | proof in text. Source: NOTES Lemma 1; AUDIT_R3 §1 (CONFIRMED; machine check for n ≤ 6 in `round3/audit_r3/logs/`) |
| Prop 6.2 | z-free colours are intrinsic | proof in text. NOTES Prop 2; AUDIT_R3 CONFIRMED; nauty automorphism tests in `round3/audit_r3/logs/aut_n6.txt`, `aut_n7_notC.txt`, `aut_n7_splitsample.txt` |
| Thm 6.3 | support shadow (incl. ψ̄(At) = At by construction) | proof in text. NOTES Thm 3, with AUDIT_R3 fix 1 (no appeal to Thm 5.6) |
| Thm 6.4(1)–(3) | localisation | proof in text. NOTES Thm 4; AUDIT_R3 CONFIRMED WITH FIXES (fix 1 applied) |
| Thm 6.4(4) | split ↔ split | proof in text. Stated by AUDIT_R3 §1 ("not written, but true") |
| Thm 6.5 | support-twin theorem | proof in text. NOTES Cor 5; AUDIT_R3 CONFIRMED |
| Rem 6.6 | Thm 6.5 ⊇ Thm 5.6 (proof in text); coverage table | counts below |
| Lemma 6.7 | ψ({t}) satisfies (S1)–(S3) | proof in text. NOTES §3; AUDIT_R3 §1 |
| Thm 6.8 | Criterion C | proof in text. NOTES Cor 6; AUDIT_R3 CONFIRMED |
| Def 6.9 | candidate system, F_Σ, S_Σ; S_Σ is a 3-nil semigroup of order n | in text |
| Thm 6.10 | localised frame certificate (conditions (a)–(d), (A1)–(A3)) | proof in text. NOTES Thm 7 with AUDIT_R3 fix 2 (detection lemma cited; full twin classes; split ↔ split). (A1)–(A3) as in `round3/lfc_indep/README.md` step 6(c) |
| Lemma 6.11(1) | P(S) commutative ⇔ S commutative | proof in text; `round3/open8/check_comm.c` |
| Lemma 6.11(2) | I_0 is an isomorphism invariant | proof in text; definition = tscert "Pinv level 0" (`round3/lfc_indep/README.md` step 7) |
| Rem 6.12 | soundness of over-enumeration | `round3/lfc_indep/README.md` Caveats; AUDIT_R3 §2 code review |
| Lemma 8.1 | core tables: structure, completeness, iso/anti-iso criterion | proof in text; `round3/gen8/README.md` §2 (machine check `bad-table=0` on all records) |
| Table 1 | order-8 strata and certification counts | see "Order 8" below |

## Counts and other numerical claims

### Orders ≤ 7 (v2, unchanged)
- \|L_n\|, self-dual, \|R_n\| for n = 2..7 (4/18/126/1,160/15,973/836,021; 3/12/64/405/3,312/44,370; 5/24/188/1,915/28,634/1,627,672): v2; `results/`, `audit/AUDIT.md`. \|L_n\| matches A001423 and the Smallsemi `numbers` list (`tools/dl/smallsemi-0.7.4/gap/small.gi:275`). \|R_n\| matches A027851 (checked on oeis.org, 5 Dec 2026).
- Results table (groups after f1: 5/321/54,718; objects after f2: 0/206/43,727; nauty 0; B pairs 0/0/12), 34,792 pairs in 19,658 groups, ≤ 11 nodes; controls 12 and 22 (15 3-nil): v2; `results/summary_n7.txt`, `logs/B_on_Apairs_*.log`, `logs/exact_n7_*.log`.
- 1,199,990 3-nil at order 7 (iso, incl. null) = A383885(7) + 1 = 1,199,989 + 1: `round3/gen8/logs/formula.txt`; OEIS A383885.
- Exotic counts 0,0,2,11,66 out of 2,10,119,4,672,1,199,990 (iso, incl. null): v2; `nil3/logs/autorb_n*.log`. Reproduced in AUDIT_R3 §2 (n ≤ 7).
- 155 non-atomic-frame S, 286 frames, 8 fake, 1,199,835 without: v2; `nil3/logs/frames_n7_*.log`, `nil3/logs/nonatomic_n7.txt`.
- Thm 5.6 class: 106 / 3,068 / 292,523 at orders 5/6/7: `round3/lfc_indep/logs/lib_n{5,6,7}.sum` ("Thm6(mono)"); AUDIT_R3 §2.

### Order-7 (and 5, 6) certificate table in §6 (iso, incl. null)
- n = 5: 119 / 114 / 2 / 3 / 0; n = 6: 4,672 / 4,422 / 184 / 66 / 0; n = 7: 1,199,990 / 1,108,392 / 87,852 / 3,744 / 2: `round3/lfc_indep/logs/lib_n{5,6,7}.sum` (tscert); NOTES §4 (lfc3); AUDIT_R3 §2 (the review's own Criterion C: 1,196,244 = 1,108,392 + 87,852).
- 92.4 % = 1,108,392 / 1,199,990: arithmetic.
- The two order-7 residuals are {S, S^op}, library k = 203398, each with one residual candidate separated by I_0: `round3/lfc_indep/README.md` "Cross-checks"; same as the v2 fake frames (NOTES §4).
- 3,746 non-CritC order-7 S form the same set in tscert and in the AUDIT_R3 review's list: `round3/lfc_indep/README.md`; `round3/audit_r3/logs/notC_n7.txt`.
- S vs S^op same verdict (590,192 pairs), relabelling (113,773 tables), sanity mode 0 failures: `round3/lfc_indep/README.md`, `round3/lfc_indep/logs/relabel_n7.sum`, `lib_n*.sum` ("SANITY failures=0").
- lfc3 instrumented copy: true classes never rejected, identity candidate always found (n = 5..7): `round3/audit_r3/logs/lfc3_harness.txt`.

### Order 8 totals (Remark 4.2, §7, abstract, intro)
- 1,843,120,128 semigroups of order 8 (iso+anti): A001423(8) (checked on oeis.org); Smallsemi `numbers` (`tools/dl/smallsemi-0.7.4/gap/small.gi:275`, `gap/enums.gi:228`); original enumeration Satoh–Yama–Tokizawa, Semigroup Forum 49 (1994) 7–29 (bibliographic data from the OEIS A001423 reference list).
- 11,433,106 stored entries = non-3-nil + null: Smallsemi offset (`gap/small.gi:321`, `gap/properties.gd:913`); v2 §6 decoding (`ord8/logs/`).
- 1,831,687,022 non-null 3-nil (iso+anti) = A383886(8) (checked on oeis.org) = 1,843,120,128 − 11,433,106; reproduced by the D–M formula and by the generator (`round3/gen8/logs/formula.txt`, `ord8_*.txt`).
- 3,684,030,417 = A027851(8) (iso; checked on oeis.org, credited there to Distler).
- 3,661,522,792 = A383885(8) (iso, null excluded; checked on oeis.org), reproduced in `round3/gen8/logs/formula.txt`.
- 22,507,624 non-3-nil (iso) = 3,684,030,417 − 3,661,522,792 − 1; also = 2·11,433,105 − 358,586. Found directly by A8/B8 (v2): `ord8/logs/a8_exact.log`, `audit/AUDIT2.md`.
- Sum check (iso): 22,507,624 + 1 + 3,661,522,792 = 3,684,030,417. Sum check (iso+anti): 11,433,105 + 1 + 1,831,687,022 = 1,843,120,128. Both are arithmetic.
- 99.4 % = 3,661,522,793 / 3,684,030,417 = 0.99389: arithmetic.
- §7 order-8 non-3-nil figures (319 files, 858,977 monoids = A058133(8), 22,866,210 objects, 358,586 self-dual, 359,645 groups, 1,063 pairs, 99 B8 pairs, ≤ 21 nodes, 300 controls / 214 pairs, run history, 7 CPU-h): v2; `ord8/logs/`, `ord8/ctl`, `audit/AUDIT2.md`.

### Order 8, 3-nilpotent (§8, Table 1, intro, abstract)
- Per-stratum iso / iso+anti counts (Table 1, columns 2–3): `round3/gen8/logs/formula.txt` (formula) = generator counts in `round3/gen8/logs/ord8_a*s*.txt` and `ord8_a5s3_summary.txt`. The s = 2 row sums the six strata: 1+8+94+2,940+288,924+96,637,024 = 96,928,991 iso and 1+7+65+1,666+147,832+48,426,108 = 48,575,679 iso+anti.
- Split column: `round3/run8/logs/lfc3_*.txt` ("classes=") = `round3/run8/logs/conv_*.txt` ("records=") = tscert "records=" (`tscert_sum_*.txt`, and SUMMARY lines in `tscert_a2s*.txt` / `tscert_a3s3.txt`) = generator (`round3/run8/logs/run_all8.log`, `round3/gen8/README.md` §7).
- Criterion C / LFC / residual columns: `round3/run8/logs/lfc3_*.txt` (criterionC=, LFC-enum=, residual=). The (5,3,3) row sums the 8 parts p0–p7. tscert gives identical numbers per stratum and part: `tscert_sum_*.txt` (CritC=, LFC=, RESIDUAL=) or the COUNT lines in `tscert_*.txt`. Totals 98,851,011 + 359,615 + 19 = 99,210,645 (arithmetic, re-summed for v3).
- 198,173,022 split classes (iso) = 2·99,210,645 − 248,268 split self-dual: per-stratum "iso-split" in `round3/gen8/README.md` §7 and `run_all8.log`.
- 94.59 % = (3,661,522,793 − 198,173,022) / 3,661,522,793; 3,463,349,771 non-split (iso, incl. null): arithmetic. gen8 README gives 94.588 % with null excluded, which is the same to 4 digits.
- 5.4 % (§5 end) = 198,173,022 / 3,661,522,792: arithmetic.
- Generator validation items (1)–(5): `round3/gen8/logs/formula.txt` (formulas = Burnside for every order n ≤ 10; totals for n = 3..10 MATCH); `lib_check.txt` (n = 3..7 SAME SET; 609,797 at n = 7); `iso_mode.txt`; `verify_le7.txt`; `dfstest.txt` (0 mismatches, 15 strata); `ord8_a*s*.txt` and `ord8_a5s3_full_p*_8.txt` / `ord8_a5s3_summary.txt` (all 1,831,687,022 records brute-verified, failing parts = 0). No sorted duplicate check in (5,3,3): `round3/gen8/README.md` §6.
- 512 triples, Sym(a)×Sym(s−1)×C_2: `round3/gen8/README.md` §§2, 6; `round3/gen8/src/brute.c`.
- Same 19 residual classes in both certifiers: lfc3 lists the codes (`round3/run8/logs/lfc3_*.txt`, "RESIDUAL code="). tscert lists record numbers (`tscert_*.txt`). The mapping record → code was obtained by regenerating the streams for v3: `paper/v3_support/residual_map.txt`, `paper/v3_support/pick.py`. All 19 match.
- 33 residual candidates in total, 1–6 per class; 32 for the 18 Pinv-settled classes: count of `cand[` entries in the tscert RESIDUAL lines; `paper/v3_support/cases.txt`.
- 18 classes settled by I_0 (level 0): tscert `[SETTLED ...] ... Pinv=differ@0` lines in `round3/run8/logs/tscert_a2s4.txt`, `tscert_a3s4.txt`, `tscert_a3s5.txt`, `tscert_a4s4.txt`, `tscert_a5s3_p3.txt`. Independent recheck: `paper/v3_support/pinv0.py` → `pinv0_out.txt` (32 "differ", 1 "AGREE" for code 767590464).
- F1x passes for all residual candidates (diagnostic only): `F1x=pass` in the same lines.
- Commutative residual (4,4,4), gen8 code 767590464 = tscert record 27; the products listed in §8.4: `round3/RESULT8.md`; `round3/open8/tables.bin` (table 0); decoded independently in v3 (code in base 4). S_Σ structure: tscert line `S_Sigma=...00000123.00001000.00002000.00003000` (table 4 in `open8/tables.bin`). Commutativity: `round3/open8/check_comm` output ("table 0: NOT commutative (x=1 y=3: xy=6 yx=7)", "table 4: commutative"); also `pinv0_out.txt`.
- nauty corroboration (P(S) ≇ P(S_Σ), P(S_Σ) ≇ P(S^op); only coincidences P(S) ≅ P(S^op), P(S_Σ) ≅ P(S_Σ^op)): `round3/RESULT8.md`; `round3/open8/coll.txt` (terse: "0 4 0:0 0:1 4:0 4:1"), computed with `tools/bin/ts_exact`. **Weakest-documented claim**: only the one-line `coll.txt` survives; there is no full log. It is corroboration only, and the proof uses Lemma 6.11(1).
- tscert-reference agreement record by record for n ≤ 7: `round3/lfc_indep/logs/run_all.txt`.

### Run times (§8.5)
- Generation ≈ 30 CPU-min and brute verification ≈ 1 CPU-h: `round3/gen8/README.md` §8 table; `ord8_a5s3_full_times.txt` (≈ 570 s user per part, generator + verifier).
- Certification run 02:06–08:11, 5 Dec 2026, 4 jobs: `round3/run8/logs/run_all8.log`, `round3/run8/run_all8.sh` (`xargs -P 4`, `nice -n 15`). Small strata ran just before: file mtimes 02:05 in `round3/run8/logs/`.
- ≈ 155 CPU-s per (5,3,3) part generation: "cpu=" lines in `run_all8.log` (150.8–158.9 s).
- tscert 4,344 CPU-s total: sum of TIME "total=" in `tscert_sum_*.txt` (4,113.07 s for the (5,3,3) parts + 228.88 s for (4,4,4)) and the small strata (< 3 s). 41 µs and 73 µs per class: the same lines.
- lfc3 ≈ 2 h 40 min wall per (5,3,3) part and 48 min for (4,4,4): "done" timestamps in `run_all8.log`, matched against job start times (start 02:06 for the first four jobs, later jobs start when an earlier one finishes). The CPU time of lfc3 was not logged. "≈ 17 CPU-hours" is the sample-based estimate in `round3/gen8/README.md` §7–8 (0.62–0.68 ms/class).

### Trust base (§9)
- The AI-assisted review's checks of §6 proofs (AUDIT_R3; the paper no longer calls it an independent referee) and the automorphism tests (all 3-nil S of order ≤ 6; all 3,746 order-7 S not covered by Criterion C): AUDIT_R3 §§1–2; `round3/audit_r3/logs/aut_n6.txt`, `aut_n7_notC.txt`.
- tscert "shares no logic with lfc3 except ts3_expand": `round3/lfc_indep/README.md` (first paragraph) and code inspection in AUDIT_V3 Part D / m7. The paper no longer claims "clean-room" or "without access".

## Changes and additions after AUDIT_V3 (`paper/AUDIT_V3.md`)

- **M1 (independence wording).** §1 now defines "separately written" / "independent" as separate code from separate AI-assisted sessions, not different people. §8.3, §9 and the Acknowledgements say this explicitly. "Clean-room" and "independent referee" are removed. Support: `round3/AUDIT_R3.md`, `round3/lfc_indep/README.md`, `paper/AUDIT_V3.md` (all AI-assisted sessions of the same project).
- **m7 (shared decoder).** The only shared code between lfc3, tscert and the brute verifier is `ts3_expand` (`round3/gen8/src/gen8fmt.h`); the stream pipelines are in `round3/run8/check_stratum.sh` and `round3/gen8/src/lfc3_stream.c`. The second review's own decoder (`round3/audit_v3_scripts/mycert.py`) reproduced the same tables and verdicts (AUDIT_V3, "Independent reproduction").
- **m1 (who tests (d)).** lfc3 never tests (d): `round3/src/lfc3.c` reports residuals only (AUDIT_V3 Part D). (d) for the 18 I_0 classes rests on tscert + `paper/v3_support/pinv0.py` + `round3/audit_v3_scripts/mycert.py` (all 33 verdicts reproduced; AUDIT_V3); the 19th class rests on Lemma 6.11(1).
- **m2.** 198,173,022 split classes (iso) = 2·99,210,645 − 248,268 (now stated in §8.4). The per-stratum split self-dual counts 3+45+2,285+223,278+2+120+22,364+1+170 = 248,268 are in `round3/run8/logs/run_all8.log` / `round3/gen8/logs/ord8_*.txt` (AUDIT_V3 Part C).
- **m3.** 609,797 non-null classes = A383886(7) (`round3/gen8/logs/lib_check.txt`; OEIS).
- **m4 (duplicates).** The full (5,3,3) stream was not sorted. The split codes of all 8 parts (96,102,560) were sorted together: `round3/dupcheck/dup_a5s3.txt` (script `round3/dupcheck/run.sh`, `dupcheck.c`). Result: per-part counts 11,955,285 / 12,135,562 / 12,109,779 / 11,994,568 / 12,068,846 / 12,069,451 / 11,881,108 / 11,887,961, giving total=96102560 distinct=96102560 duplicates=0 and exit=0. Stated in §8.2 item 4.
- **m5 (guards against wrong rejection).**
  - Aggregate: in every `round3/run8/logs/lfc3_*.txt`, candidates − invalid − axiom-fail − residual-candidates (= candidates with S_Σ ≅ S) ≥ LFC-enum + residual. E.g. (4,4,4) 125,295 ≥ 115,731 and (5,3,3) p0 31,905 ≥ 30,389. Rechecked for v3 on all 16 logs.
  - tscert sanity mode at order 8 (stated in §8.4), with 0 failures and categories identical to the run:
    - `round3/dupcheck/sanity_a4s4.txt`: records=3059636, CritC=2943905, LFC=115727, RESIDUAL=4, SANITY failures=0;
    - `round3/dupcheck/sanity_a5s3_p0.txt`: records=11955285, CritC=11924896, LFC=30389, RESIDUAL=0, SANITY failures=0.
  - At order ≤ 7: `round3/lfc_indep/logs/lib_n*.sum` (SANITY failures=0).
  - Second review: per-record agreement on every split class of (2,6,·) and (3,5,·) (2,380 classes), plus samples of (4,4,3) (9,214), (4,4,4) (10,199) and (5,3,3) (4,084), about 26,000 in all, with no vacuous certificate: AUDIT_V3 "Independent reproduction"; `round3/audit_v3_scripts/` (`out_a3*.txt`, `out_a4s3.txt`, `tscert_sub_a4s4.*`, `tscert_samp_a5s3.*`, `cmp*.py`).
- **m6.** dfstest: 200,000 tables per stratum, 5,000 for (6,2) and (7,2), in 15 strata; every order-8 stratum except (2,6,4), plus (7,2): `round3/gen8/logs/dfstest.txt`.
- **m8.** A383885(2) = 0 (oeis.org).
- **m9.** Completeness of Smallsemi input relative to the published totals A001423 and A027851: irredundancy (v2 runs) plus count agreement.
- **m10, m11, T1–T3.** Wording only. (c) now reads "(F_Σ, Σ) violates"; "singletons cannot serve as an intrinsic anchor"; Thm 1.4 says "value"; "a non-trivial 3-nilpotent semigroup"; I_0 is written with ν(X), ν'(X).
- **m12.** KRS76 is now cited for labelled semigroups only.
- **m13.** "Round 3" is removed from the text; folder names remain in Data availability.
- **m14.** On 2026-12-05 (curl):
  - https://github.com/BhavJain07/open-problems-results returns 200, and the subfolders `results/tamura-shafer/round3/{gen8,lfc_indep,src,run8,open8}` and `results/tamura-shafer/paper/v3_support` return 200;
  - `round3/audit_v3_scripts`, `round3/dupcheck` and `paper/AUDIT_V3.md` returned 404 (not yet pushed);
  - doi:10.5281/zenodo.24787883 resolves to record 24801639 (paper, v2), and doi:10.5281/zenodo.24763264 resolves to record 24801640 (repository snapshot v1.4, dated 2026-12-03, which predates round 3; the paper now calls it an "earlier snapshot").
- Abstract shortened to 228 words (journal limit 150–250).
