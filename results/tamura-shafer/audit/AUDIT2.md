# AUDIT2: adversarial audit of the 2026-12-03 afternoon claims (3-nilpotent theory, frame certificate, order 8)

Date: 2026-12-03. Scope: `WRITEUP.md` §§7–9, `STATUS.md`, `nil3/THEORY.md`, `nil3/src`, `ord8/src`, `ord8/scripts`.
The earlier order ≤ 7 result (audit/AUDIT.md) was taken as given.

All audit code is new: `audit/audit2/src/`. Logs are in `audit/audit2/logs/`. Large work files are in `audit/audit2/work/`; they can be deleted, since they are reproducible from `src/`.
- My own tools share no code with `ord8/` or `nil3/`.
- The authors' code was run only in two places: the equivariance and decider harnesses, which include their sources **verbatim**, and frames.c rebuilt from source.
- Compute: about 3 CPU-h, never more than 3 processes. Peak disk use was about 1.0 GB.

## Verdicts

| # | Claim | Verdict |
|---|---|---|
| 1 | Detection: P(T) 3-nilpotent ⟺ T 3-nilpotent | **CONFIRMED** |
| 2 | One-sided reduction (Theorem 4) | **CONFIRMED** |
| 3 | Parity lemma (Lemma 5) | **CONFIRMED** |
| 4 | Theorem 6: row/column-monochromatic 3-nilpotent S are globally determined, against all T, at every order | **CONFIRMED** |
| 5 | Order-5 exotic automorphism ({a} ↦ {a,b}) | **CONFIRMED** |
| 6 | Order 8, S not 3-nilpotent: P(S) ≅ P(T) ⇒ S ≅ T | **CONFIRMED** (computational; trust base below) |
| 7 | Frame certificate (Theorem 8) re-proves the 3-nilpotent part of order ≤ 7 | **CONFIRMED** (logic sound; spot checks pass) |

No refutations were found. The only issues are minor presentation points, listed at the end.

## 1–4. Paper proofs (line-by-line)

**Lemma 1 (detection).**
- (⇐) XYW = {xyw} = {z}.
- (⇒) The singletons satisfy {x}{y}{w} = {xyw}, and P(T)³ is one element, so all xyw are equal.
- Correct for arbitrary T. The order is forced by |P(T)| = 2^|T| − 1.

**Lemma 2.**
- (b) X ⊄ N gives a w with X{w} ∋ xw ≠ z or {w}X ∋ wx ≠ z. Correct.
- (d) XY = {β} ⟺ Y ⊆ C_β(X). The sets C_β(X) are disjoint, because y in two of them forces β = xy = γ.
- (d) holds in **any** semigroup. It is used in T without needing 3-nilpotency there, though T is 3-nilpotent anyway by Lemma 1.
- Intersections P⁺(C) ∩ P⁺(C') = P⁺(C ∩ C'), so they have size 2^k − 1. Correct.

**Lemma 3.**
- λ(X) = Σ_β |C_β(X)| = |{y : |Xy| = 1}|, using Xy ⊆ S². Equality with n means all of X has one row.
- N is a single twin class, and every twin of an element of N lies in N. So X ⊄ N with equal rows and columns means X ⊆ [a] with a ∈ A₁.
- The twin-class statement follows from X'{y} = X{y} = {ay}. Correct.

**Theorem 4.** Each step was checked.
- **Step 2.** The sum over ψ(𝒜_T) ⊆ 𝒜_S has non-negative terms and equals n, and λ_S ≤ n. So λ_S(ψX) = n. Annihilators are iso-invariant. Correct.
- **Step 3.** ψ maps Q-twin classes onto Q-twin classes, since it is a bijection preserving the twin relation. ψ(P⁺[t]) is therefore the full twin class of an element of Σ_S, which is P⁺[s], so |[s]| = |[t]|.
  - The induced injective, size-preserving map on classes has equal totals, n − |N|, on both sides. Since every class size is positive, it is a bijection. Correct.
- **Steps 4–5.** Twins can be substituted in products, so ψ({tt'}) = {θt·θt'}. Hence θ defined on T² via ψ agrees with θ(t)θ(t').
  - θ(T²) = {z_S} ∪ A₁(S)A₁(S) = S².
  - |N_T \ T²| = |N_S \ S²|.
  - T² ⊆ N_T and A₁ ∩ N = ∅, so there is no domain clash.
- **Step 6.** All products involving N are the zero on both sides. Correct.

**Lemma 5 (parity).**
- U = X₀ \ N ≠ ∅, otherwise P = {z}.
- With X = U ∪ {z}, both cases (X₀ ∩ N empty or not) give XY₀ = P, using z ∈ P.
- Y ↦ Y △ {z} preserves UY ∪ {z}, because Uz = {z}. It never produces ∅, because Y = {z} gives X{z} = Z ≠ P (|P| ≥ 2). It is a fixed-point-free involution. Correct.
- The consequence uses only that ψ is a bijection on Q and that atomic-colour counts are 2^c − 1, by Lemma 2(d) in T. Correct.

**Theorem 6.**
- **Where T is arbitrary.** T enters only through Lemma 1 (T is 3-nilpotent with |T| = |S|) and Lemma 2(d) in T (all counts 2^c − 1). Both are valid for every T.
- **Direction.** The isomorphism used is ψ : P(T) → P(S), and the hypothesis is used only on S's colours. That is exactly what Theorem 4 needs (ψ(𝒜_T) ⊆ 𝒜_S).
- **No transfer of the property to T is needed.** "Row/column-monochromatic" is never assumed or transported to T, so there is no correspondence issue.
- **Case z ∈ P.** Lemma 5 gives |P| = 1.
- **Case z ∉ P.** P = X₀Y₀ has all values non-zero. Row x gives xy = c_x for y ∈ Y₀, and column y gives xy = d_y for x ∈ X₀, so all values are equal and |P| = 1. Correct.
- The claimed equivalence with "all z-free colours atomic" is correct: a row with two values gives {x}{y, y'}. It is also machine-checked (lemmas.c C5).
- Class counts were reproduced with my own code (`ad_nil3 rc/census`): **106/119 (n = 5), 3,068/4,672 (n = 6), 292,523/1,199,990 (n = 7)**. Identical to the claims.

**Machine checks.**
- `nil3/logs/lemmas_n*.log` reports 0 failures. I did not re-run lemmas.c; the code was reviewed and the lemma checks match the statements.
- My independent checks of the derived counts agree.

## 5. Negative example (Proposition 7)

Own code: `audit2/src/ad_nil3.c`, log `logs/nil3_examples_census.log`.

**Order-5 example.**
- S = {0, 1, 2, a, b} with aa = ab = 1 and ba = bb = 2. S is 3-nilpotent and not column-monochromatic.
- I built the map exactly as worded in THEORY.md: swap {a} ↔ {a,b} on the A-part, and relabel f(U) ↦ f(πU) on the subsets of B.
- It is a bijection of the 31 elements with **0 violations over all 961 products**. Images: {a} ↦ {a, b} and {1} ↦ {1, 2}.
- My own search (an individualised-refinement decider with an initial colouring) independently finds automorphisms {a} ↦ {a,b} and {1} ↦ {1,2}.

**Order-6 commutative example.** My own search finds automorphisms {a} ↦ {a,b} and {1} ↦ {1,2,3}.

**Census of S where some automorphism maps an atomic colour to a non-singleton.**
- My decider gives **0, 0, 2, 11** at n = 3–6. That matches the claim.
- At n = 7, run over the 155 listed S: **66**, and the list is identical to `autorb_n7.log`.
- The restriction to the 155 is justified: an exotic α gives a genuine non-atomic frame α(𝒜_S), which the complete frame enumeration must find.
- Consistency check at n = 6: all 11 exotic S found by my search are among frames.c's 16 S with non-atomic frames.

## 6. Order 8, non-3-nilpotent

**Soundness structure (checked).**
- The claim needs four things:
  - (i) data8 is complete up to iso and anti-iso. This is the trust base.
  - (ii) Every library entry and its opposite is an object, so self-duality is **not** needed for soundness, only for the count.
  - (iii) The P-invariants are truly isomorphism-invariant.
  - (iv) Every within-group decision is correct.
- By Lemma 1 the 3-nilpotent case is self-contained, so the null semigroup is correctly excluded.

**Decode (independent).**
- I wrote my own decoder (zlib, from `RecoverMultiplicationTableNC`) and my own index parse of `info8.g.gz`. The index is byte-identical to `ord8/work/diag_index.txt`.
- 11,433,106 tables decoded, 0 out of range, **0 non-associative**, exactly 1 3-nilpotent (null).
- Monoids: **858,977 = A058133(8)**. Commutative: 141,808. Bands: 60,601.
- The FNV-64 of all decoded tables equals validate8's (`5e355f82dee5aa2f`). The two decoders produce identical tables.
- The monoid index set equals Smallsemi's stored `IsMonoidAsSemigroup` list exactly.

**OEIS, fetched by curl.**
- A027851(8) = 3,684,030,417.
- A383885(8) = 3,661,522,792. Its offset is 1, and it excludes the null semigroup: A383885(7) = 1,199,989 = 1,199,990 − 1. So the "−1" is correct.
- A058133(8) = 858,977. A058129(8) = 1,668,997. A001423(8) = 1,843,120,128.

**Self-duality and classes (independent, exact, all objects, not just a sample).**
- Method: an exact canonical form for every S and S^op. This is the least relabelled table over all bijections consistent with an equivariant colour refinement.
  - It is validated against **brute force over all 8! = 40,320 bijections on 200,000 random entries**: 0 self-duality disagreements, and 0 failures of invariance under random relabellings.
- Results:
  - **358,586 self-dual entries.** The set is identical to Smallsemi's stored `IsSelfDualSemigroup` list, minus the null semigroup.
  - **Self-dual monoids: 48,957 = 2·A058133(8) − A058129(8)**, an independent cross-check.
  - **22,507,624 distinct canonical forms among the 22,507,624 class objects.** This is an exact sort with no hashing. Library entries are pairwise non-isomorphic and non-anti-isomorphic, and the class count equals A027851(8) − A383885(8) − 1.

**Invariant equivariance (the key soundness risk).**
- `harn_inv.c` includes `a8_inv.c` (with only a hook call inserted after P is built) and `b8_inv.c` verbatim.
- I checked 20,000 random objects × both orientations × 3 repetitions, under both:
  - (a) random relabellings of S, and
  - (b) **arbitrary random relabellings of all 255 elements of P(S)**.
- Result: **120,000 tests, 0 failures for A8 and for B8**. A negative control (a corrupted P) is detected.
- Code review agrees: all features are abstract and aggregated by sums.

**The authors' exact deciders under arbitrary P-relabellings.** Planted isomorphic pairs: P(S) vs a random relabelling of P(S), or of P(S^op) for self-dual S.
- B8 `P_iso` (verbatim): **200/200 found**, 100 of them self-dual.
- A8 (WL + colour-seeded nauty `canon_col`): **60/60 found**, 30 of them self-dual.
- Code review:
  - A8's seeded partition is a joint, equivariant colouring with comparable colour values. The E/L/R/O/Q encoding gives magma isomorphisms.
  - B8's twin pruning is applied only to non-individualised free twins, and every map is verified.

**Re-decision of A8's collision groups with my own tools: ALL groups, not a sample.**
- My tools: exact S-level canonical forms, and my own P-decider (hash-content refinement + individualised refinement + complete search with entry-by-entry verification, no twin pruning).
- Result: **359,645 groups, 719,294 members; 358,586 self-dual pairs; 0 other S-isomorphisms; 1,063 P-pairs, 0 isomorphic, 0 undecided.**
  - By reason: WL 26, IWL 493, search 544. Maximum 13,996 nodes.
- This also covers the 296 pairs that A8 run 3 took from run 2's log.

**Re-decision of B8's groups (sample).**
- B8's records were deleted, so I recomputed B8's invariant with `b8_inv.c` rebuilt from source on data8 files 69–318:
  - files 146–318 complete;
  - files 69–145 partial, because the run hit a time limit. Only whole records were used.
- That gives 6,302,296 objects and 116,935 B8 collision groups, all of size 2. Each was re-decided with my own tools:
  - 116,895 self-dual pairs;
  - 0 other S-isomorphisms;
  - **40 P-pairs, 0 isomorphic, 0 undecided** (IWL 30, search 10).
- Log: `logs/b8sub_groups_redecided.log`.

**My own positive controls (my decider).** 309/309 planted isomorphic pairs found: P(S) vs an arbitrarily relabelled P(S), and P(S^op) for 9 self-dual S. 0 wrongly declared non-isomorphic. Maximum 222 nodes.

**Trust base.**
- Completeness of Smallsemi data8 for the non-3-nilpotent semigroups of order 8. The library is irredundant and the counts are consistent with OEIS, but completeness itself is not independently re-derived.
- The C compiler.
- nauty, for A8 only. My re-decision uses no nauty.

## 7. Frame certificate (Theorem 8)

**Logic.**
- For any T and isomorphism ψ : P(T) → P(S), F = ψ(𝒜_T) satisfies (F0)–(F5). I checked each against Lemmas 2–3 in T and found all of them correct and iso-invariant.
- For a genuine F, the reconstruction S_F ≅ T follows from the proof of Theorem 4:
  - the twin classes of Σ_F correspond to the classes [t];
  - F ↔ T²;
  - the remaining |N| − |F| points are isolated annihilators.
- So "every non-atomic F has S_F ≅ S or P(S_F) ≇ P(S)" plus Theorem 4 for atomic F gives T ≅ S for **every** T.
- Running over L_7 ∪ {opposites} suffices; even L_7 alone would, by P(S^op) = P(S)^op.

**Code (`nil3/src/frames.c`).**
- The candidate tests (sizes 2^c − 1; odd-or-zero intersections with N_P, N'_P, N_Z, N'_Z) are all *necessary* for images of atomic colours, so no genuine colour is dropped. Atomic colours failing would be reported as ERROR.
- The enumeration covers **all** subsets of the candidates containing Z. A skip at more than 24 candidates is counted as a problem; it never occurs, since max |Pi| = 10.
- The recon checks are all necessary, and the twin-class check restricted to Σ_F is weaker, which is still safe.
- `iso_magma` is a complete backtracking search with a full final check.
- `fake_frame` uses an exact, hash-free, sorted-profile invariant of P. It is iso-invariant.

**Spot checks.**
- frames.c, rebuilt from source:
  - n = 2–6: identical output (n = 5: 2 S / 4 frames; n = 6: 16 S / 24 frames; 0 problems).
  - All 85 n = 7 entries with non-atomic frames (155 objects): **155 S, 286 frames, 8 fakes, 0 problems**.
  - The n = 7 slice k ∈ [0, 90000) (162,971 3-nilpotent objects): 0 problems, and its non-atomic list equals the logged list on that range (68).
- The 8 fake frames, checked independently (`ad_fakes.c`): every S_F is a semigroup, S_F ≇ S by brute force over 7! bijections, and P(S_F) ≇ P(S) by my own decider.

**Trust base.** Same as the published order-≤ 7 result: Smallsemi completeness for n ≤ 7, and the already-audited `au_n7.tables`/`.sd`. No nauty. The claim of independence from the earlier pairwise computation is accurate.

## Minor issues (none affects correctness)
- **WRITEUP §8, A8 run history.** A8 run 3 decided P-pairs only for groups ≥ 100,000; the first 296 pairs rely on the logged, killed run 2. This is disclosed, and it is covered by B8 and by this audit's full re-decision.
- **STATUS/WRITEUP: "independent per-semigroup certificate".** It is independent of nauty and of library-pair comparison, but not of the Smallsemi data and decoding, which are shared with the published result. The wording "independent re-proof" should keep that caveat.
- **THEORY Lemma 2(d)** is stated for 3-nilpotent S but holds in every semigroup. That is harmless, and in fact makes the step "atomic colours of P(T) have counts 2^c − 1" valid even before Lemma 1 is applied.
