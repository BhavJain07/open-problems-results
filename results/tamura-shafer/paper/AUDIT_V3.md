# AUDIT_V3: adversarial referee report on `paper/main.tex` (version 3)

Date: 5 Dec 2026. The paper was not edited.

**Scope.**
- Every proof in §§2, 5, 6 and Lemma 8.1, checked line by line.
- The assembly of Theorem 1.1.
- Every number in the paper, checked against the logs, the sources and OEIS.
- Code review of `round3/src/lfc3.c` (via `gen8/src/lfc3_stream.c`), `round3/lfc_indep/src/tscert.c`, `round3/gen8/src/{gen8.c,canon_dfs.h,brute.c}` and `run8/*.sh`.
- Citations, checked on the web where possible.

**My own independent checks.** These are scripts in `/tmp/ts_audit/`, which is temporary; copy them if you want to keep them. They were written only from the paper's statements and share no code with the project.
- `mycert.py`: a Python re-implementation of Thm 6.5, (S1)–(S3), Criterion C, the LFC (Def. 6.9 / Thm 6.10) and I_0 / commutativity (Lemma 6.11). It has its own decoder for the gen8 stream and its own P(S).
- `enum_small.py`: a brute-force enumeration of all 3-nilpotent semigroups of orders 4–6, up to isomorphism.
- `exotic.py`: checks both automorphisms in Example 5.7.

---

## Verdict

**Theorem 1.1 is established, subject to code correctness and the stated data assumptions.** Those assumptions are:
1. the computations of §§3–4, §7 and §8 are correct;
2. the Smallsemi data are complete for orders ≤ 7 and for the non-3-nilpotent semigroups of order 8 (the paper states this honestly in §9);
3. the published Distler–Mitchell formula is correct (it was re-derived by an independent Burnside count).

**The mathematics.**
- I found no mathematical error and no logical gap in any proof of §§5–6, in Lemma 2.1 or in Lemma 8.1.
- The assembly in §8.6 covers every semigroup of order ≤ 8 exactly once. It quantifies over all T, and the case "T not 3-nilpotent" is excluded by Lemma 5.1.
- "One representative per iso+anti class" is justified by Lemma 2.1(4).

**The code.**
- Both certifiers implement exactly the proved necessary conditions. Neither applies an unproved filter.
- The isomorphism tests used for alternative (b) cannot give false positives.

**The numbers.**
- Every count I checked matches the logs.
- Every table row and column sums correctly.
- The iso and iso+anti conventions are used consistently.
- I could not reproduce four items: the v2 order-≤7 pairwise runs, the 7 CPU-hour run, the nauty `coll.txt` and the Zenodo DOI.

**Independent reproduction.**
- Orders 5 and 6, full certificate table: reproduced exactly from scratch.
  - Order 5: 119 / 114 / 2 / 3 / 0, with 106 monochromatic.
  - Order 6: 4,672 / 4,422 / 184 / 66 / 0, with 3,068 monochromatic.
  - Order 4: 10 semigroups.
- Order 8, every split class of the strata (2,6,·) and (3,5,·): reproduced exactly (CritC / LFC / residual).
  - The 14 residual classes found there are the same ones, with the same record numbers and codes as in `residual_map.txt`, and the same candidate counts (1 / 6 / 16).
- All 19 order-8 residual classes: the 32 candidates are separated by I_0, and code 767590464 by commutativity only. This matches the paper exactly.
- Per-record agreement with `tscert`, 0 mismatches:
  - every 300th split class of (4,4,4) (10,199 classes);
  - a gen8 parent sample of (5,3,3): all 150 LFC classes plus every 10th class (4,084 classes);
  - every 5th class of (4,4,3) (9,214 classes): all certified, 0 residual.
- In every LFC-certified class I tested, some enumerated candidate reconstructs S, i.e. no class was certified vacuously.
- Example 5.7: both automorphisms verified (order 5, all 961 products; order 6, all 3,969 products).

**The issues.** They concern the presentation of the trust base and some wording, not correctness. There is one **major** issue (M1, honesty about who did the "independent" checking). Everything else is minor or a typo.

---

## Part A. Proofs (item 1)

| Statement | Verdict | Remarks |
|---|---|---|
| Lemma 2.1(1)–(4) | correct | (4): ψ: P(T) → P(S)^op is the same map as an isomorphism P(T)^op = P(T^op) → P(S). |
| Lemma 3.1 and the twin-pruning argument | correct | v2. |
| Lemma 5.1 (detection) | correct | |
| Lemma 5.2 | correct | |
| Lemma 5.3 | correct | (2): a twin class containing an annihilator lies in N, so X ⊄ N forces X ⊆ [a] with a ∈ A₁. |
| Thm 5.4 | correct | Step 2: ψ is injective on colours, so the image sum is a sub-sum of λ_S. Step 3: an injective, size-preserving map with equal totals n − \|N\| is a bijection. |
| Lemma 5.5 | correct | |
| Thm 5.6 | correct | See typo T1 on the wording of its hypothesis. |
| Thm 5.8 | correct | v2. |
| Lemma 6.1 (fibre parity) | correct | (1): Y ↦ Y △ {z} is a fixed-point-free involution on N_P(X) for P ≠ Z. (2): 2^{\|R(X)\|} − 1 is odd. |
| Prop 6.2 (z-free colours) | correct | The choice X = U ∪ {z_T} gives XY₀ = C in both cases. The parity transfer is valid because ψ(Z_T) = Z_S. |
| Thm 6.3 (support shadow) | correct | S̄ is a 3-nilpotent semigroup with Ann(S̄) = N. On colours ψ̄∘μ_T = μ_S∘ψ in all three cases, and the annihilator case is handled separately. |
| Thm 6.4(1)–(4) (localisation) | correct | (1) applies Steps 1–3 of Thm 5.4 to ψ̄. (3): elements of U share a zero pattern, so Uy is Z or z-free. (4): Lemma 5.3(3). |
| Thm 6.5 (support-twin) | correct | The null case is handled. |
| Remark 6.6 | correct | |
| Lemma 6.7, (S1)–(S3) | correct | (S2): m = \|V_t\| ≤ \|T²\| ≤ \|N_T\| = \|N_S\|. (S3) needs Thm 6.4(4) for ψ⁻¹, which is cited. Observation: since U lies in one support class, Uy is always Z or z-free, so (S3) never meets a colour in M_S. This is why lfc3, which tests only z-free Uy, is equivalent to tscert, which tests every Uy ≠ Z. |
| Thm 6.8 (Criterion C) | correct | |
| Def. 6.9 | correct | F_Σ does not depend on the representatives, since UV = U′V = UV′ for Q-twins. \|S_Σ\| = \|A₁\| + \|N\|. |
| Thm 6.10 (LFC) | correct | Σ := {ψ(P⁺[t])} is a candidate system. (a) and (c) fail for it. T ≅ S_Σ via the explicit bijection. Hence (d) fails, so (b) holds. |
| Lemma 6.11 | correct | |
| Lemma 8.1 (core tables) | correct | Isolated annihilators are included (the points w_i). The strata list is complete: s = 2 with a = 1..6; s = 3 with a = 2..5; s = 4 with a = 2..4; s = 5 with a = 2, 3. Stratum (2,6,6) is impossible because a² < s − 1. |
| Stratum-count formulas (gen8 README §2) | correct | surj = all(m,k) − all(m,k−1) and strat = surj(a,s) − surj(a−1,s) are valid orbit bijections. They apply equally to the anti and self-dual counts. |
| Hereditary property and orderly generation | correct | Read against `gen8.c` / `canon_dfs.h`. Each table has a unique parent. `fill` enumerates each block assignment once. `-part` partitions the parents deterministically. |

No step relies on an unstated hypothesis. Non-nullness of T, 3-nilpotency of T and |T| = |S| are always obtained from Lemma 5.1, either explicitly or through the hypotheses of Thm 6.4.

## Part B. Assembly of Theorem 1.1 (item 2)

**Coverage.** The cases are disjoint and exhaustive:
- |S| ≤ 7: Thm 1.2 (all T, by Lemma 2.1(1)). The trivial order 1 is implicit.
- |S| = 8, not 3-nilpotent: Thm 1.3. Any T is non-3-nilpotent of order 8 by Lemma 5.1.
- |S| = 8, null: Thm 5.6 (or Thm 6.5).
- |S| = 8, non-null 3-nilpotent: S or S^op is ≅ to one of the 1,831,687,022 gen8 tables. Then:
  - a non-split table is covered by Thm 6.5;
  - a split table is covered by Criterion C, or by the LFC with no residual, or by the LFC with residuals settled by Lemma 6.11;
  - Lemma 2.1(4) transfers the result to S.

**Quantifier over T.** All certificates (Thms 6.5, 6.8, 6.10) quantify over arbitrary T, so non-3-nilpotent T are covered via Lemma 5.1.

**Generator completeness.** It rests on four facts:
1. every record is canonical, which was brute-checked on all 1.83·10⁹ records;
2. the count equals the formula in every stratum, with two formula implementations;
3. there are no duplicate records (sorted check everywhere except (5,3,3); by construction in (5,3,3));
4. the split predicate is G-invariant and has two implementations, which agree.

This is sound. See minor finding m4 for (5,3,3).

**Certified streams vs verified streams.** The certified split streams were regenerated, not the brute-verified files. However, the per-part split counts agree exactly between the verification run and the certification run (e.g. p3: 11,994,568 in both), and both certifiers re-check 3-nilpotency (`3nil=` equals `records=` everywhere).

**Isolated annihilators, null semigroup, s = 2 strata.** All are covered. The s = 2 strata are covered twice: by gen8's "split = 0" result and theoretically, because |S²| = 2 implies the semigroup is monochromatic.

## Part C. Numbers (item 3)

All of the following were verified.

**Paper tables.**
- Table 1: every row satisfies CritC + LFC + residual = split.
- Column totals: 3,661,522,792; 1,831,687,022; 99,210,645; 98,851,011; 359,615; 19.
- The s = 2 row equals the sum of six strata: 96,928,991 / 48,575,679.
- Split self-dual: 3 + 45 + 2,285 + 223,278 + 2 + 120 + 22,364 + 1 + 170 = 248,268, so split iso = 2 · 99,210,645 − 248,268 = 198,173,022.
- Non-split: 3,661,522,793 − 198,173,022 = 3,463,349,771 (94.59 %).

**Log totals.**
- lfc3, summed over all `lfc3_*.txt`: classes 99,210,645; criterionC 98,851,011; LFC 359,615; residual 19; residual candidates 33.
- tscert `tscert_sum_*` and the small-strata SUMMARY lines: identical per stratum and per part.
- tscert time: 4,113.07 + 228.88 + about 2.3 = about 4,344 s. Per class: 41 µs and 73 µs.
- Run 02:06:37 → 08:11:18. (4,4,4) took 48 min. Each (5,3,3) part took about 2 h 40 min of wall time.

**Percentages and §2 table.**
- 99.4 %, 94.59 %, 5.41 %, 92.4 %, 73.7 % and 97.1 % are all correct.
- In the §2 table, 2L − sd = R for every n.

**OEIS (checked on oeis.org).**
- A383885: 0, 0, 1, 9, 118, 4671, 1199989, 3661522792, … Consistent with the paper's counts including null: 2, 10, 119, 4,672, 1,199,990.
- A383886(7) = 609,797 and A383886(8) = 1,831,687,022.
- A058133(8) = 858,977.
- A027851(8) and A001423(8) are consistent with the paper's arithmetic.

**Remark 4.2.**
- 11,433,106 + 1,831,687,022 = 1,843,120,128.
- 22,507,624 + 1 + 3,661,522,792 = 3,684,030,417.
- 2 · 11,433,105 − 358,586 = 22,507,624.

**Residual bookkeeping.**
- Residual candidates per class range from 1 to 6, 33 in total: 32 settled by I_0 and 1 by commutativity.
- The residual record-to-code map checks out (I re-derived it independently for 14 of the 19 classes).

Discrepancies are listed as m2, m3 and m6 below.

## Part D. Code (item 4)

**lfc3 (`src/lfc3.c` through `lfc3_stream.c`).** Every elimination step is justified:
- (S1) uses class size 2^k − 1. The class is computed inside P⁺(K) only, which is valid by Thm 6.4(3).
- (S2) `prodform` tries every m-subset of the fibre sizes as the single-value fibres, with m ≤ |N|. The rejection when there are more than 64 fibres is safe, since m ≤ |N| ≤ 6 gives at most 63 fibres.
- (S3) tests z-free Uy only, which is equivalent (see Part A).
- Criterion C: every passing class representative must be twin-trivial. This is valid because the Q-twin class of U ⊆ [a] is P⁺[a].
- Candidates are distinct classes with exponents summing to |K| (I checked the DFS).
- (a) is tested first, then (b), then (c). (b) uses `iso_magma`, whose leaf runs `full_check`, so it cannot give a false positive.
- `axioms` implements (A1) to (A3) exactly. Ann(Q) is tested as X ⊄ N.
- lfc3 does not test (d). Residuals are only reported.

**tscert.**
- (S1) is computed over the whole of Q. (S2) is matched against all partitions of n into m ≤ |N| parts.
- (S3) is exact. Criterion C is exact.
- `iso3` builds a consistent injective value map β on all A₁ × A₁ pairs. This is a genuine isomorphism: β is onto S² ∖ {z}, and the counts of the remaining annihilators match.
- `axioms_base` checks Σ_F ⊆ ∪C and |Σ_F| = Σ(2^{k_C} − 1), which together give equality.
- The Möbius fibre counts are correct, with a guard against overflow.
- `sig0` is exactly I_0.
- Hard limits (MAXSC, MAXCL, fibre-count overflow) abort with `exit(2)` rather than silently passing.

**Generator.** The code matches the README argument. The canonicity DFS restricts τ to first-occurrence relabelling, and `fill` restricts values to first-occurrence-valid ones. The brute verifier enumerates Sym(a) × Sym(s−1) × C₂ explicitly.

**Residual handling.** It is correct. The one class where I_0 agrees (code 767590464, (4,4,4) record 27) is settled by Lemma 6.11(1). My code confirms that S is non-commutative (1·3 = 6, 3·1 = 7) and that the unique residual S_Σ is the commutative "star".

---

## Numbered findings

### Critical
None.

### Major

**M1. "Independent referee" and "independently written" overstate who did the checking.**
- *Location:* §8.3 (the lfc3 bullet: "An independent referee reviewed it…"); §9 ("An independent referee checked every proof of Section 6 line by line"); the tscert "clean-room" claim; Acknowledgements ("All claims were re-verified by separately written code").
- *Problem:* the referee (`round3/AUDIT_R3.md`), the tscert author, the pinv0 script and lfc3 are all separate AI-agent sessions within the same project. A reader will take "independent referee" to mean an external human expert. The clean-room claim ("without access to the code") cannot be verified by the reader. "All claims were re-verified by separately written code" is false as written: the proofs, the Smallsemi completeness and the commutative residual are not "re-verified by code".
- *Fix:*
  - Say explicitly that the review and the second certifier were produced by separate AI-assisted sessions with no shared code, e.g. "an independent AI-assisted review (round3/AUDIT_R3.md)".
  - Drop or qualify "clean-room" and "without access".
  - Replace the Acknowledgements sentence with an accurate statement that points to §9.

### Minor

**m1. The trust base and the Acknowledgements disagree about I_0.**
- *Location:* §9 ("The one exception is the separation of the 18 residual classes by I_0: it was done by tscert and rechecked by a short independent script") and the Acknowledgements ("the only exception, the invariant I_0 …").
- *Problem:* if it was rechecked by a second script, it is not an exception to "two programs". The real asymmetry is that **lfc3 never tests (d)**. Alternative (d) for the residuals rests on tscert plus `pinv0.py` (a 60-line script), and, for one class, on a hand argument.
- *Fix:* state exactly that. I have also reproduced all 33 candidate verdicts independently (`mycert.py`), which may be cited as a further check.

**m2. The number 198,173,022 does not appear in §8.**
- *Location:* Remark 6.6 ("counted in Section 8").
- *Problem:* Table 1 gives only the iso+anti split count, 99,210,645.
- *Fix:* add a sentence to §8, or a "split (iso)" column: 198,173,022 = 2 · 99,210,645 − 248,268 split self-dual classes.

**m3. The order-7 count of 609,797 should say it excludes the null semigroup.**
- *Location:* §8.2 item 2 ("At n = 7 this is 609,797 classes").
- *Problem:* the library has 609,798 including null; the generator produces only non-null classes (`lib_check.txt`).
- *Fix:* write "609,797 non-null classes (A383886(7))".

**m4. The no-duplicates guarantee for stratum (5,3,3) rests on construction alone, and §9 does not say so.**
- *Location:* §8.2 item 4 and §9.
- *Problem:* completeness of (5,3,3) needs canonicity, the exact count and the absence of duplicates. The last rests only on the construction. I agree from reading `gen8.c` that duplicates are impossible, but §9 says only "checked … record by record, and against the exact counts".
- *Fix:* either mention the caveat in §9, or close it cheaply. For example, a sort or hash check on each part's 221 M codes (1.8 GB each). Alternatively, check only the 96 M split codes; split classes are the only ones whose loss would affect soundness, though completeness of the split set still needs the full-stratum argument.

**m5. Silent under-enumeration is not guarded against at order 8.**
- *Location:* Remark 6.12.
- *Problem:* the remark stresses that over-enumeration is harmless. The dangerous direction is a code bug that wrongly rejects a genuine twin class; it would silently "certify" S (including vacuously). The per-class guard, tscert `-c` (the genuine Σ passes and reconstructs S), was run only at n ≤ 7.
  - At order 8 the only evidence is aggregate: for every stratum and part, lfc3's count of candidates that reconstruct S is at least the number of LFC-plus-residual classes.
  - My per-record re-implementation on about 24,000 order-8 classes found no case with zero reconstructing candidates.
- *Fix:* say this in the remark. Ideally, also run `tscert -c` over the order-8 split streams; the cost is comparable to the 4,344 s run.

**m6. The canonicity-test description in §8.2 item 5 is inaccurate.**
- *Location:* §8.2 item 5 ("200,000 random tables per stratum … in all 15 strata tested").
- *Problem:* according to `dfstest.txt`, (6,2) and (7,2) used 5,000 tables. (7,2) is not an order-8 stratum. The order-8 stratum (2,4) was not tested.
- *Fix:* reword. This matters little, because every output record was brute-checked anyway.

**m7. The two certifiers share one input decoder.**
- *Location:* §8.3, the two certifiers.
- *Problem:* `lfc3_stream` and `gen2ts` (the input to tscert) both call `ts3_expand` from `gen8fmt.h`. Likewise `brute verify`. So "independently written" does not extend to decoding. My own decoder reproduces the same verdicts and record numbers.
- *Fix:* mention it in §9.

**m8. The OEIS null-semigroup convention needs a short justification.**
- *Location:* the counting conventions in §1 and Remark 4.2.
- *Problem:* the OEIS comment for A383885/A383886 ("an element e with xyz = e for all x, y, z") literally includes null semigroups. The terms exclude them (a(2) = 0, a(4) = 9).
- *Fix:* add "(e.g. A383885(2) = 0)", or "nilpotency degree exactly 3".

**m9. Completeness of the Smallsemi input could be stated more strongly.**
- *Location:* §9, completeness of the input.
- *Problem:* for orders ≤ 7 and the non-3-nilpotent order-8 case, irredundancy plus agreement with A027851 already implies completeness relative to the published totals.
- *Fix:* say so; it strengthens the statement at no cost.

**m10. Condition (c) of Thm 6.10 depends on Σ, not only on F_Σ.**
- *Location:* Thm 6.10(c) ("F_Σ violates one of the following conditions").
- *Problem:* (A3) involves Σ.
- *Fix:* write "(F_Σ, Σ) violates …".

**m11. A statement in §5 is vague and stronger than what is proved.**
- *Location:* §5, after Ex. 5.7 ("any proof for all 3-nilpotent semigroups must be non-canonical").
- *Fix:* say instead that singletons cannot serve as an intrinsic anchor.

**m12. The asymptotic statement needs a qualifier.**
- *Location:* §1 ("Asymptotically almost all finite semigroups … are 3-nilpotent [KRS76, Dis10]").
- *Problem:* Kleitman–Rothschild–Spencer count labelled semigroups.
- *Fix:* add "(labelled; the same is expected up to isomorphism)", or cite a result that holds up to isomorphism.

**m13. Internal project jargon.**
- *Location:* §8.3 ("written in round 3 of this project"); Data availability (folder names).
- *Fix:* remove "round 3" from the text.

**m14. The data-availability items are unchecked.**
- *Location:* Data availability.
- *Problem:* I did not fetch the GitHub URL or the Zenodo DOI (10.5281/zenodo.24763264).
- *Fix:* before submission, confirm that both resolve and that the snapshot contains `round3/` (gen8, lfc_indep, src, run8, open8) and `paper/v3_support/`.

### Typos and wording

**T1. Ambiguous hypothesis in Thm 1.4 / 5.6.**
- "every row and every column … contains at most one element different from z" can be read as at most one non-z *entry*.
- Fix: write "at most one value different from z", matching the proof.

**T2. "None of the classes above contains them" (§1).** The trivial semigroup is both a group and 3-nilpotent. Fix: "none contains a non-trivial 3-nilpotent semigroup".

**T3. Notation in Lemma 6.11(2).** "{{|N_P(X)| ≠ 0}}_{P∈Q}" should read "the multiset of the non-zero values |N_P(X)|, P ∈ Q".

**T4. §8.4 wording.** "This was found by tscert. We confirmed it with a separate short script" is fine, but keep it consistent with m1.

---

## Citations (item 5)

**Verified on arXiv** (title and authors match):
- Tri24 (2402.11475);
- YZ25 (2502.05746, Yu–Zhao);
- LT25 (2510.00772, Li–Tringali);
- LT26grp (2606.01917);
- LT26inv (2610.29525, Liu–Tringali);
- DL26 (2611.27457, Damele–Loi). Its Remark 9.4 exists and reports a small-order computer search of the kernel K(M).
- LTW26 (2611.40845, Li–Tringali–Wang);
- Lyapin notebook (2604.04763). Its **Problem 5.1** is the finite power-semigroup question, attributed to Mogiljanskaja.

**Not verified:**
- **Tam87.** The page range could not be checked (Springer redirect). The "announced without proof" statement is consistent with Tringali (2024), who notes claims based on Tamura's unproved announcement.

**No invented citations found.** The remaining journal references match my knowledge of the literature: TS67, Sha67, Mog73, Tam86, Kob84, GIT84, GZ14, HN09, KRS76, SYT94, DM12, DJKK12 and nauty II.

## Overclaims and honesty (item 5)

- The theorem statements are not overstated. Thm 1.1 is stated as computer-assisted, and §9 lists the computer-assisted parts accurately, apart from M1, m1, m4 and m7 above.
- The Acknowledgements discloses the AI assistance, but its claim that all results were re-verified by separately written code is overstated; see M1.
- The abstract is accurate.
