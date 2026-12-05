# AUDIT_R3: adversarial referee report on round3/NOTES.md (Tamura–Shafer, 3-nilpotent case)

Date: 2026-12-05. Scope: NOTES.md §§0–8, `src/lfc3.c` (and lfc/lfc2 by diff), `src/pinv_check.py`, `src/run_strata.sh`, logs.
All checks were made against `paper/main.tex` §3 (detection, structure, functional, reduction, parity, Thm 6, frames) and audit/AUDIT2.md.

Own code (written from scratch, shares no code with round3/src): `round3/audit_r3/src/aud3.c` (C, uses only the nauty library with my own graph encoding) and `round3/audit_r3/src/hand_check.py`. The authors' `lfc3.c` was run only as an **instrumented copy** (`audit_r3/src/lfc3_harn.c`); their file is untouched. Logs are in `round3/audit_r3/logs/`. Compute: 1 core at a time, about 25 CPU-min in total. Nothing committed.

## Verdicts

| Statement | Verdict |
|---|---|
| Lemma 1 (even rows / z-free sum) | **CONFIRMED** (proof checked; identities verified for every X of every 3-nil S, n ≤ 6) |
| Proposition 2 (z-free colours intrinsic) | **CONFIRMED** |
| Theorem 3 (support shadow) | **CONFIRMED** (S̄ is a 3-nilpotent semigroup; ψ̄ checked) |
| Theorem 4 (localisation) | **CONFIRMED WITH FIXES** (cosmetic: Thm 6 is not needed) |
| Corollary 5 (support-twin theorem) | **CONFIRMED**; coverage 1,108,392 / 1,199,990 reproduced exactly |
| (S1)–(S3), Corollary 6 (Criterion C) | **CONFIRMED**; count 1,196,244 reproduced exactly with own implementation |
| Theorem 7 (LFC) | **CONFIRMED WITH FIXES** (cite detection for T; code reviewed and instrumented, not re-implemented) |
| §7 two-value facts | **CONFIRMED WITH FIXES** (the (F2) inequality in 7.3 is mis-written) |
| Order-8 coverage estimates | **CONFIRMED WITH FIXES**. The method is labelled sampling, which is biased; the bias is measured below and is small. "94.6 %" should read ≈ 94.5 %, and some strata were not sampled. |

**No counterexample was found, and I found no logical gap in any proof.** The most serious issue is not in the mathematics. It is the order-8 *plan*:
- The certificate's soundness at order 8 will rest on a **generator of split-class tables** that does not exist yet and must be proved complete.
- It will also rest on a **P-non-isomorphism test for residuals** that is only one-sided (`pinv_check` can only report "differ"). There is no exact n = 8 decider in reserve for the case where it reports AGREE.

See §5.

---

## 1. Line-by-line review of the proofs

**Definitions.** The definitions are precise enough.
- "Colour" means an element of Q² = {XY}. Φ_S is the set of colours not containing z; M_S is the set of colours that contain z and are ≠ Z.
- Support classes are defined only on A = S ∖ Ann(S). Equality of the zero pattern is required in both row and column.
- "Split" means the class is not a single S-twin class.
- Twin classes are those of the paper (same row and column). N is excluded.

**Lemma 1.**
- (a) The map Y ↦ Y △ {z} preserves XY when z ∈ X: X(Y∪{z}) = XY ∪ {z} = XY, and X(Y∖{z}) ∋ z already. It is a fixed-point-free involution on N_P(X), since {z} ∉ N_P(X) for P ≠ Z. Empty fibres count as even. Correct.
- (b) XY is z-free iff Y ⊆ R(X). The sum is therefore 2^{|R|}−1, which is odd, so some z-free fibre is odd. Correct. It applies only to light X: heavy X, and X containing z, have no z-free product.
- **Hand check** on the paper's order-5 example S = {0,1,2,a,b}, aa = ab = 1, ba = bb = 2 (`logs/hand_check.txt`):
  - X = {a,0}: fibres {0,1}: 24, Z: 7. Even off Z.
  - X = {a}: R = {a,b}, the z-free sum is 3 = 2²−1, with |N_{1}| = 3 odd. Note that |N_{0,1}({a})| = 21 is odd: a z-containing colour *can* have odd fibres. This is why the proof must pass to U ∪ {z}, and it does.
- **Machine check** (`aud3 lem`, every X, both sides, every 3-nil S of order ≤ 6): 0 failures.

**Proposition 2.**
- C = X₀Y₀ ∈ M_T, U = X₀ ∖ N ≠ ∅, X = U ∪ {z}. Both cases of step 3 give XY₀ = C.
- All fibres of X off Z are even. ψ preserves fibre sizes and Z. If ψC were z-free, ψX would have a z-free product, and Lemma 1(b) would give an odd z-free fibre. Contradiction.
- Running the same argument for ψ⁻¹ gives equality.
- Correct. The proof uses only that S and T are 3-nilpotent and that ψ is an isomorphism.

**Theorem 3.**
- S̄ is a semigroup. All products lie in {z, p₀} ⊆ N, and p₀ ∈ S² ⊆ N keeps its all-z row and column in S̄. So (x∘y)∘w = z = x∘(y∘w).
  - S̄ is 3-nilpotent, with Ann(S̄) = N = Ann(S).
  - |S̄²| = 2, so S̄ is row/column-monochromatic.
- X∘Y = μ(XY) is correct: it contains z iff some xy = z, and contains p₀ iff some xy ≠ z.
- ψ̄ is well defined, since {γ₀} and {z,γ₀} are distinct annihilators.
- The homomorphism check splits into the cases "X or Y an annihilator" (both sides Z) and the rest, which is Prop 2. Correct.
- "Not null" holds for T because P(T) ≅ P(S) is not null.

**Theorem 4.**
- **Part 1.** Correct.
  - *Fix (simplification):* Theorem 6 / Thm 5.6 is not needed. ψ̄({γ₀}) = {p₀} and ψ̄(Z) = Z hold **by construction**, so ψ̄(At_{T̄}) ⊆ At_{S̄} is immediate. Reduction Steps 2–3 then apply directly.
  - The twin classes of S̄ inside A are exactly the support classes of S. P(K) is light, so ψ̄ = ψ on it.
- **Part 2.** Correct, by Lemma 5.3(3) and the fact that isomorphisms preserve Q-twins.
- **Part 3.** Correct. A Q-twin X of a light U ⊆ K' has the same singleton products, which are Z or z-free according to the common support. So every x ∈ X has K's zero pattern, which also excludes x ∈ N.
- Not written, but true and used in (S3)/Thm 7: **split ↔ split.** If K_T is a single T-twin class, then ψ(P(K_T)) is one Q_S-twin class, so K' is a single S-twin class, and conversely.

**Corollary 5.**
- T is 3-nilpotent with |T| = |S| by the detection lemma.
- For null S the statement is trivial, since P(T) is null and so T is null.
- ψ({t}) ∈ P(K') ⊆ P([s]). Products of subsets of twin classes are atomic.
- T² = {z} ∪ A_T A_T, since xy ≠ z forces x, y ∉ N. So ψ(At_T) ⊆ At_S, and the one-sided reduction applies.
- **Correct, at every order, for arbitrary T.**
- The remark that Corollary 5 contains Theorem 6 is correct. My count of "monochromatic but split" is 0 at every n ≤ 7.

**(S1)–(S3), Corollary 6.**
- (S1): the twin class of ψ{t} is ψ(P([t])).
- (S2): the fibre of {t} over C ⊆ (row values ∪ {z}) has ∏(2^{c_β}−1) elements, with c_z ≥ 1, Σc = n, and m ≤ |T²| ≤ |N_T| = |N_S|. The fibre multiset is ψ-invariant and the same for all Q-twins.
- (S3): if y lies in a non-split L, then ψ{t'} is a Q-twin of {y}, so Uy = ψ({tt'}), and all its fibres are Mersenne by Lemma 5.2(3) in T.
- All three are necessary conditions. Criterion C then reduces to the Corollary 5 argument.
- Correct. Only a representative of each twin class needs testing: if U ⊆ [a], then its Q-twin class is P([a]).

**Theorem 7 (LFC).**
- Σ = ψ(Σ_T) is a candidate by Theorem 4 and (S1)–(S3). F = ψ(At_T) = {Z} ∪ ΣΣ satisfies |F| = |T²| ≤ |N|.
- The axiom check (Mersenne fibres for P ∈ F, λ_F, ρ_F ≤ n, and Σ_F equal to the union of the chosen twin classes) consists of necessary conditions. The last one holds because λ_F(ψX) = λ_T(X), so Σ_F = ψ(Σ_T) exactly.
- T ≅ S_Σ follows as in the reduction.
- "Complete" is correct: if P(S_Σ) ≅ P(S) with S_Σ ≇ S, then S_Σ is a counterexample.
- *Fix:* the proof should say that T is 3-nilpotent by the detection lemma; Theorem 4 needs it. It should also say that "classes inside P(K)" are full Q_S-twin classes, which is Thm 4.3.

**§7 (|S²| = 3).**
- 7.1 is correct. Z, {a}, {b}, {c}, {z,a}, {z,b}, {z,c} and one colour containing z, a, b give ≥ 8 > 7 colours.
  - |T²| = 2 is excluded by Theorem 6 applied to ψ⁻¹.
  - |T²| = 1 is excluded because T would be null.
- 7.2 is correct, by Prop 2 plus parity for ψ⁻¹ on {q}.
- 7.3: the Mersenne argument is correct. (2^x−1)(2^y−1) ≡ 1 mod 4 when x, y ≥ 2, whereas 2^k−1 ≡ 3 mod 4 for k ≥ 2.
  - **Fix:** the (F2) step is mis-written. The text has "λ_F({u}) − |N| = c_z + 2x > |A|". The correct statement is **λ_F({u}) = c_z + x + x = c_z + 2x > c_z + x + 1 = n**, using the fibres of Z, {p} and {p,q}, the last being 2^x − 1 when y = 1. The conclusion stands.
- 7.4 is correct.

## 2. Independent empirical tests

**Method.**
- `aud3 aut` computes generators and orbits of Aut(P(S)) with nauty sparsenauty.
- The graph encoding is my own. Each X gets vertices L_X – R_X – O_X joined by a path. There is a pair vertex for each XY ≠ Z, adjacent to L_X, R_Y and O_{XY}. The three copies of Z are individualised.
- Every generator is re-verified on all |Q|² products.

**Checks.** The block-system and set-invariance properties are closed under composition, so generators suffice for:
- Prop 2 (z-type of every colour preserved);
- Thm 3 (ψ̄ = α off P(N), identity on P(N), is an automorphism of P(S̄), checked on all products);
- Thm 4.1 (P(K) ↦ P(K') for a support class K' with |K'| = |K|).

Orbits suffice for the following, checked on every element of the orbit of {t}, t ∈ A:
- the Q-twin class size equals 2^{|[t]|} − 1 (Thm 4.2);
- the element passes my own S1–S3;
- if Criterion C certifies S, the orbit element lies in an S-twin class.

Thm 4.3 is checked directly for every light U inside a support class.

Within the 3-nilpotent semigroups of order ≤ 7 there are no non-isomorphic S, T with P(S) ≅ P(T). So isomorphisms P(T) → P(S) are induced isomorphisms composed with automorphisms, and testing Aut covers them.

| set | S tested | failures (all checks) | exotic S found (sanity) |
|---|---:|---:|---:|
| n = 3, 4, 5, 6: all 3-nil | 2, 10, 119, 4,672 | 0 | 0, 0, 2, 11 (= paper) |
| n = 7: all 3,746 S failing Criterion C (includes all 155 non-atomic-frame S) | 3,746 | 0 | **66** (= paper) |
| n = 7: every 40th split S (systematic sample) | 2,290 | 0 | 2 |

Logs: `logs/aut_n6.txt`, `logs/aut_n7_notC.txt`, `logs/aut_n7_splitsample.txt`.
- The checks are not vacuous. The exotic automorphisms ({a} ↦ {a,b}, {1} ↦ {1,2}) occur in the tested sets, and their images pass S1–S3.
- Not tested: the order-7 non-split S (Aut runs), and split S outside the two lists. Corollary 5's proof does not need them.

**Coverage at order 7.** My own support-class and twin test, and my own S1–S3 / Criterion C, over `audit/work/au_n7.tables` plus opposites:
- 3-nil objects **1,199,990**.
- Theorem 6: **292,523**.
- No split class: **1,108,392 (92.37 %)**. Exact match.
- Corollary 5 + Criterion C: **1,196,244**. Exact match. The not-C set has 3,746 elements, which matches LFC 3,744 + residual 2.
- Orders 5 and 6 match as well: 114/116 and 4,422/4,606.
- All 155 non-atomic-frame S of round 2 are split, and none is certified by Criterion C. This is a consistent cross-check between independent methods.

**Implementation details that differ from the authors'.**
- My (S1) computes the twin class over all of Q, not only inside P(K).
- My (S2) enumerates all compositions c₁ ≤ … ≤ c_m of n instead of choosing subsets of the fibre list.

**Authors' LFC, instrumented copy** (`logs/lfc3_harness.txt`, n = 5, 6, 7). For every split S:
- (a) the true singleton classes P([t]) are never rejected by the filters;
- (b) at least one enumerated Σ reconstructs S (the identity Σ is always found).

0 violations. The output is identical to the NOTES: n = 7 gives LFC 3,744 and residual 2.

**Code review of `lfc3.c`.**
- Support and split computation, Q-twin signatures on singletons, and the S1/S2/S3 filters are all necessary conditions.
- The subset DFS in `rec` is complete; I traced it.
- `iso_magma` is a complete backtracking search with a final full check.
- The axiom check uses only necessary conditions.
- Array bounds are fine for n ≤ 8: m ≤ 4, at most 15 fibres, nc ≤ 50 < 64, |K| ≤ 6.

I did **not** write an independent LFC enumeration.

**`pinv_check.py`.** It is sound as a "differ ⇒ P(S) ≇ P(S_Σ)" test.
- Every ingredient is isomorphism-invariant: fibre profiles, factorisation and square-root counts, refinement.
- `hash` of int tuples is deterministic in CPython, and in any case is consistent within one process. Collisions can only hide a difference.
- It **cannot** prove isomorphism.

## 3. Order-8 coverage: methodology and bias

**Sampling.** `lfc3 rand` draws uniform **labelled** A×A tables (entries uniform in {0..s−1}), rejecting non-surjective or dead-row tables. So it samples isomorphism classes with probability ∝ 1/|Stab|. Stab is the stabiliser in Sym(A) × Sym(values), i.e. the image of Aut(S). This is biased.

**Measuring the bias.** `aud3 rand` samples the same way. It also computes |Stab| by brute force over Sym(A) and reweights by it, which gives an unbiased ratio estimate of the class-uniform fraction.
- Validation at order 7 against exact library counts (`logs/rand_bias_n7.txt`):

| stratum | exact (classes) | labelled estimate | reweighted estimate |
|---|---|---|---|
| (4,3,3) no-split | 0.90023 | 0.90214 | **0.90020** |
| (4,3,3) Cor5 + C | 0.99646 | 0.99678 | **0.99654** |
| (3,4,4) no-split | 0.74321 | 0.75454 | **0.74500** |
| (3,4,4) Cor5 + C | 0.91595 | 0.92062 | **0.91551** |

- So labelled sampling **overestimates coverage**. Equivalently, it underestimates the uncovered set by about 7 % relative, rising to about 1 pp absolute in small-a strata.
- Order 8 (`logs/rand_n8.txt`, my samples):

| stratum | sample | labelled no-split / +C | reweighted | mean \|Stab\| |
|---|---:|---|---|---:|
| (5,3,3) | 400k | 0.94585 / 0.999877 | 0.94554 / 0.999875 | 1.0015 |
| (4,4,4) | 50k | 0.78988 / 0.99170 | 0.78945 / 0.99161 | 1.0017 |

  - The authors' (5,3,3) 0.9460 / 0.99989 is reproduced. The bias at order 8 is about 0.03 pp and negligible.
  - The uncovered (5,3,3) share is 1.25·10⁻⁴, i.e. about 4.4·10⁵ classes. The authors give about 4·10⁵, which rests on only **23** sample hits (Poisson ±20 %).

**Other order-8 points.**
- **Arithmetic.** The authors' numerator 3.459·10⁹ divided by A383885(8)+1 = 3.6615·10⁹ is **94.47 %**. The 94.6 % comes from dividing by the strata-estimate sum, 3.656·10⁹.
  - My inclusion–exclusion gives a strata-estimate sum of 3.6545·10⁹, ratio 0.9981. The missing about 0.2 % are classes with nontrivial stabiliser.
  - With reweighting and exact order-7-derived strata (next point), I get **Corollary 5 alone ≈ 94.5 %**. Corollary 5 + Criterion C ≈ 99.98 % stands.
- **Exact strata for free.** An order-8 stratum (a, |N|, s) with |N| ≥ s+1 is in bijection with the order-7 stratum (a, |N|−1, s): add an isolated annihilator. That stratum's split / no-split counts are therefore **exact** from the library.
  - (4,4,3): 900,575 classes, 810,722 no-split. The authors' estimate was 8.9·10⁵ / 90.14 %.
  - (5,3,2): 288,924. Their estimate was 2.8·10⁵.
  - (4,4,2): 2,940.
  - (3,5,2), (3,5,3), (3,5,4): 94 / 1,607 / 5,818.
  - (2,6,s): 8 / 15 / 6 / 1.
  - Criterion C and the LFC do depend on n, so those must still be run at n = 8.
- **Unsampled strata.** run_strata.sh omits (2,6,2..5), (1,7,2), (4,4,2) and (3,5,2). These are tiny (about 3·10³ classes), but the order-8 computation must include them.
  - The (2,6,·) strata are where order-7 residual-type S live: the order-7 residual k = 203398 has a = 2.
- All strata used the same seed (11). Harmless.

## 4. Summary of fixes

1. Thm 4 Part 1: drop the appeal to Theorem 5.6, since ψ̄(At) ⊆ At by construction.
2. Thm 7 proof: cite the detection lemma for T, and Thm 4.3 for "twin classes inside P(K)". State explicitly that split corresponds to split.
3. §7.3: correct the (F2) inequality to λ_F({u}) = c_z + 2x > n = c_z + x + 1.
4. §5: replace 94.6 % with ≈ 94.5 %. State that the sampling is labelled and that labelled sampling slightly overstates coverage. Quote the order-7-derived exact strata. Give error bars for counts based on ≤ 25 hits. List the unsampled strata.
5. NOTES §2 remark on zfree.c: it checks orbits of *product* colours only. That is fine, but my test covers all colours and the block structure.

## 5. Overall

**(i) Is it safe to state Corollary 5 as a theorem in a paper? Yes.**
- The proof chain is Prop 2 → Thm 3 → Thm 4.1 → reduction. It is short, self-contained, and uses only the previously audited paper lemmas.
- Every step checks, including associativity of S̄, the annihilator, zero and null cases, and T being arbitrary.
- It is corroborated by exhaustive automorphism tests at n ≤ 6, a targeted test of all 3,746 hard order-7 S including all 66 exotic ones, and an exact recount of the order-7 coverage.
- Recommend applying fix 1.

**(ii) Is it safe to use Criterion C + LFC as the certificate for an order-8 computation? The logic, yes; the computation as currently planned, not yet.**
- The theorems (Cor 6, Thm 7) are sound. The `lfc3` code is consistent with an independent implementation of Criterion C at n ≤ 7, and passes the identity-candidate harness.
- The real risks are elsewhere:
  - **(a) Completeness of the order-8 split-class generator, which is the most serious issue.**
    - Option (a) means decoding Smallsemi `data8-3nil`. That data is stored as about 86 compressed "diag" files expanded by GAP code (`gap/3nil.gi`), so a C decoder is a re-implementation.
    - Option (b) is a new orderly generator.
    - Either must be validated by exact recount against Distler's formulas (`Nr3NilpotentSemigroups(8, "UpToIsomorphism")`), at least per stratum. The 94.5 % non-split part may be skipped only if the filter is the audited support-twin test.
  - **(b) Residuals.** `pinv_check` can only certify "differ". Any residual where it reports AGREE needs an exact P-isomorphism decider at |Q| = 255, and none is in place. On current evidence the residuals number only about 10–20 classes in (3,5,·), plus possibly some in (2,6,·).
  - **(c) An independent re-implementation of the LFC enumeration.** I re-implemented only Criterion C. The NOTES' own audit plan (§6.4) calls for this before the order-8 run is relied on.
