# Kotzig's perfect 1-factorisation conjecture: an attempt on K_64, the smallest open order

**Date:** 2026-11-29.
**Outcome:** PARTIAL (negative on construction). No perfect 1-factorisation (P1F) of K_64 was found. What we have instead:
- (i) a structural theorem: every P1F of K_64 has |Aut| ≤ 63, and the only families with |Aut| > 42 are the two families already used on this problem;
- (ii) a calibrated estimate of how hard the standard methods are at order 64;
- (iii) about 1.4×10^11 merge candidates (designations) plus about 3×10^9 DFS nodes tested at K_64, all negative (exact counts in §4);
- (iv) the Burnside-counting part of (i) formalised in Lean.

The status check is in `STATUS_CHECK.md`. As of 2026-11-29, 64 is still the smallest open order (Maciosowski, arXiv 2610.20408; Pike 2019).

## 1. Setting
A P1F of K_{2n} is a partition of the edges into 2n−1 perfect matchings such that every two of them form a Hamilton cycle. Two classical symmetric constructions apply:
- **1-rotational (starter) construction.** A *starter* in a group G of odd order 2n−1 is a set S of pairs. Its "differences" {x⁻¹y, y⁻¹x} partition G∖{e}. The factors are F_g = gS ∪ {g,∞}. The factorisation is perfect iff F_e ∪ F_d is Hamiltonian for one d from each pair {d, d⁻¹}. For 64 that is **31 conditions**.
- **Even-starter construction** (Z_{2n−2} with points ∞₁, ∞₂). Here F_i = E + i ∪ {a+i,∞₁}, {b+i,∞₂}, plus M = {x, x+n−1} ∪ {∞₁∞₂}. The conditions are F_0 ∪ F_d for d = 1..n−1, plus M ∪ F_0. For 64 that is **32 conditions**.

Wolfe (K_52) and Pike (K_56) obtained even starters of Z_{4m−2} by *merging* two starters of Z_{2m−1} (Pike 2019, Algorithm 1), with 2^{m−1} "high/low" designations per pair. For K_64 this means m = 16 and Z_31 starters, giving 2^15 designations.

## 2. Theorem: symmetry cannot help at 64
**Inputs.** We use Ihrig's theorems in the form T1–T4 of Ivanov–Tertitski (arXiv 2611.01807), after Ihrig, JCTB 40 (1986), and Duncan–Ihrig (2000). Specialised to 2n = 64 ≡ 0 (mod 4), they say:
- (a) a non-identity automorphism fixes ≤ 2 vertices;
- (b) every involution fixes exactly 2 vertices (no fixed-point-free involutions when 2n ≡ 0 mod 4);
- (c) no automorphism has order divisible by 4.

We also use Lemmas 2.6 and 2.10 of Maciosowski: an inversion-invariant starter is patterned, and the patterned starter is never perfect in a group of composite order. Their proofs work verbatim in any abelian group.

**Theorem.** Let F be a P1F of K_64 and A = Aut(F). Then:
1. |A|₂ ≤ 2.
2. Every odd prime dividing |A| is 3, 7 or 31. Elements of order 3 or 7 fix exactly 1 vertex; elements of order 31 fix exactly 2.
3. If 31 | |A|, then A ≅ Z_31 or A ≅ Z_62.
   - If A ≅ Z_62, F is induced by an even starter of Z_62.
4. If 31 ∤ |A|, then |A| divides 126 and |A| ≠ 126. The odd part K satisfies |K| | 63.
   - If |K| = 63, then K fixes one vertex, acts regularly on the other 63, and F is induced by a starter in K, where K is one of the four groups of order 63.

Hence |A| ≤ 63, and every P1F of K_64 with |A| ≥ 43 is either 1-rotational over a group of order 63 or induced by a Z_62 even starter. So any symmetric search must still satisfy at least 31 independent Hamiltonicity conditions. For comparison, K_92 was solved with |A| = 273 and 15 conditions.

**Proof sketch.**
1. A Sylow 2-subgroup P has exponent 2 by (c), so it is elementary abelian, and by (b) each non-identity element fixes exactly 2 points. Burnside gives |P|·#orbits = 64 + 2(|P|−1). Hence |P| | 62, so |P| ≤ 2. (Lean: `two_group_card_le_two`.)
2. Let g have odd prime order p and fix f ≤ 2 points. Then p | 64 − f; f = 0 is impossible, f = 1 forces p | 63, and f = 2 forces p | 62. (Lean: `prime_orders`.)
   - The same count applied to Sylow subgroups bounds them: Sylow-3 ≤ 9, Sylow-7 ≤ 7, Sylow-31 ≤ 31. Odd-order {3,7}-subgroups have order dividing 63, and elements of order 31 fix the same pair {a, b}. (Lean: `card_dvd_63`, `card_dvd_62`.)
3. Suppose 31 | |A|. Then n_31 ∈ {1, 63}.
   - If n_31 = 1, a {3,7}-element normalises Q ≅ Z_31, so it permutes {a, b}. Having odd order, it fixes both a and b, contradicting "fixes exactly 1". So |A| ∈ {31, 62}.
   - If n_31 = 63, then Q is self-normalising in the odd part. By Burnside's transfer theorem there is a normal complement R of order 63. Since 31 ∤ |Aut(R)|, Q centralises R, so Q is normal, a contradiction.
   - **D_31 is impossible.** Every r-invariant factor contains the edge ab, so the factor orbits are 62 + 1. The D_31-invariant factor M is then the unique factor fixed by each involution, so it contains the 31 diagonals of each of the 31 involutions. Distinct involutions share no diagonal outside {a, b}, so M would need far more than 32 edges.
   - **The Z_62 case.** The involution's two fixed points coincide with Q's, the generator is a 62-cycle fixing a and b, and T5 gives the fixed factor M. This is exactly the even-starter structure.
4. Suppose 31 ∤ |A|. The Sylow-2 subgroup is cyclic of order ≤ 2, so there is a normal 2-complement K, and Burnside gives |K| | 63.
   - If |K| = 63, there are 2 orbits ({∞} and a regular orbit), and K acts freely on the 63 factors, so F is starter-induced.
   - If moreover |A| = 126, the involution fixes ∞ and one point x₀. It then induces a fixed-point-free automorphism of order 2 of K, so K is abelian and the automorphism is inversion. The starter is inversion-invariant, hence patterned, hence not perfect. ∎

This is a routine consequence of Ihrig's theory and may well be folklore. We have not seen it stated for 64. It explains Maciosowski's remark that his multiplier method "says nothing about K_64".

## 3. Calibrating the standard methods against known orders
We wrote two engines and checked each against known data.
- **`src/msearch.cpp`: Wolfe–Pike merge.**
  - Reproduces Pike's K_56 even starter exactly from his Table 1 (`src/merge_ref.py`, and `msearch 27 2` on Pike's two starters).
  - Pike's starter is verified PERFECT by the independent checker `src/check.py`.
  - Speed: about 3×10^6 designations/s per thread.
- **`src/osearch.cpp`: generic orbit-factor DFS.**
  - Builds the base factor pair by pair. For every orbit condition it keeps the partial union F_0 ∪ gF_0 as vertex-disjoint paths, and rejects a pair as soon as it closes a cycle shorter than 64.
  - Handles starters in any group of odd order (via multiplication tables, `src/gengroup.py`) and even starters.
  - Sample P1Fs it found were re-verified by `check.py` (Z_27, and an even starter of Z_54 found with the merge).

**Merge hit rate per designation** (random independent starter pairs, `mode 0`, 60 s runs; table `runs/mcal_*`):

| q (K_{2q+2}) | designations tested | hits | rate per designation |
|---|---|---|---|
| 11 (K_24) | 6.0e7 | 42 880 | 7.1e-4 |
| 13 (K_28) | 6.9e7 | 1 915 | 2.8e-5 |
| 15 (K_32) | 7.4e7 | 86 | 1.2e-6 |
| 17 (K_36) | 2.62e9 (60 s + 30 min runs) | 139 | 5.3e-8 |
| 19 (K_40) | 2.78e9 (30 min) | 5 | 1.8e-9 |

Each step q → q+2 (two more conditions) costs a factor of about 25: the successive ratios are 25.9, 23.6, 22.1 and 29.6, with geometric mean 25.1. Hits at q = 17 and q = 19 were re-verified PERFECT by `check.py`. Extrapolating:
- **q = 27 (K_56):** about 5×10^-15 per designation. Pike's search tested about 1.03×10^10 starter pairs × 2^13 ≈ 8×10^13 designations, so the expected number of hits is about 0.4. He found one, after earlier failed month-long runs. **The model is consistent with the only data point at this scale.**
- **q = 31 (K_64):** about 7×10^-18 per designation (range 2.5×10^-18 to 1.6×10^-17 if the per-step factor is anywhere from 22 to 30). That means about 1.4×10^17 designations per expected hit (6×10^16 to 4×10^17):
  - about 1.5×10^3 core-years at our speed;
  - about 1.7×10^3 times Pike's entire K_56 computation.

**1-rotational DFS** (Z_n, n = 27…45) decays at a similar rate but with a worse constant. Nodes per hit:
- n = 27: about 3×10^5;
- n = 33: about 2×10^6;
- n = 35: about 1×10^8;
- n = 39 and n = 45: 0 hits in about 6×10^7 nodes each.

At K_36 the merge reaches a hit about 20× faster in wall-clock time. Simulated annealing on starters (`src/sa.cpp`, energy = unused differences + Σ(#cycles − 1)) stalls at energy 1–2 even for Z_27, where the DFS finds solutions in under a second. We dropped it.

**Non-abelian starters** are a family we have not seen searched before. Exhaustive DFS shows that *no starter in the non-abelian group Z_7 ⋊ Z_3 induces a P1F of K_22* (543 782 nodes, complete). By contrast, random DFS over Z_21 finds hundreds per second. For the order-39 non-abelian Frobenius group Z_13 ⋊ Z_3 (r = 3), the DFS *did* find a perfect starter after 2.99×10^8 nodes:

`{1,16} {2,10} {3,4} {5,29} {6,20} {7,11} {8,19} {9,32} {12,25} {13,26} {14,18} {15,23} {17,22} {21,36} {24,31} {27,30} {28,33} {34,37} {35,38}`

The element encoding is in `groups/na39.txt`: element i = (a, b) with i = 3a + b, a ∈ Z_13, b ∈ Z_3, and (a1, b1)(a2, b2) = (a1 + 3^{b1} a2, b1 + b2). Factors are left translates.

`check.py grp` confirms a P1F of K_40: 741 pairs, all Hamiltonian. K_40 itself is a known order. However, we found no prior example in the literature of a P1F induced by a starter in a non-abelian group (a quick search, not a thorough one). This shows the non-abelian groups of order 63 are not excluded a priori, so we spent part of the K_64 budget on Z_7 ⋊ Z_9 and Z_3 × (Z_7 ⋊ Z_3).

## 4. The K_64 runs (negative)
All runs used ≤ 3 threads, with logs in `runs/long/`.

| run | what | volume | hits |
|---|---|---|---|
| `merge31_mode0` | random independent Z_31 starter pairs S1, S2 (S1 ∪ S2 a Hamilton path), all 2^15 designations each | 9.58×10^6 starter pairs, 2.14×10^6 with Hamilton-path union, **7.02×10^10 designations** (7 h) | 0 |
| `merge31_mode1` | random S1, S2 over all affine images cS1 + t with a Hamilton-path union, all 2^15 designations | 9.65×10^6 pairs, 2.21×10^6 valid, **7.24×10^10 designations** (7 h) | 0 |
| `c63_dfs` | randomized restarting DFS for perfect starters in Z_63 (31 conditions, incremental cycle pruning) | 3.4×10^8 nodes (30 min), max depth 29 of 31 | 0 |
| `na63_7x9_dfs` | same DFS, starters in non-abelian Z_7 ⋊ Z_9 | 8.4×10^8 nodes (75 min), max depth 29 of 31 | 0 |
| `na63_21x3_dfs` | same DFS, starters in non-abelian Z_3 × (Z_7 ⋊ Z_3) | 1.8×10^9 nodes (75 min), max depth 29 of 31 | 0 |

Under the calibrated model, the expected number of hits for the 1.43×10^11 merge designations was about 1×10^-6. **The negative outcome is therefore uninformative about existence.** None of these runs is exhaustive: the search spaces (all starters of a group of order 63; all compatible pairs of Z_31 starters × 2^15) are astronomically larger than what was sampled; a heuristic count puts Z_63 starters near 10^28. So no non-existence claim is made for any family.

## 5. What would be needed
- **Brute force.** About 10^3 core-years for the merge method, or a new idea that raises the per-candidate success rate by orders of magnitude. By §2, symmetry beyond order 63 cannot supply that.
- **Possible directions:**
  - structured choices of (S1, S2) in Z_31, which is a field, so S1, S2 can be multiplier-invariant;
  - a smarter choice of designations by DFS with incremental pruning, a constant-factor gain only;
  - |Aut| = 31 constructions with two base orbits;
  - SAT with lazy subtour cuts on the full 1-rotational problem (31 conditions × 64 vertices).

  We did not get a positive signal on any of these within the budget.

## 6. Files
- `STATUS_CHECK.md`: the literature status.
- `src/`: `msearch.cpp` (merge search), `osearch.cpp` (orbit DFS), `mkinst.py` (instances), `gengroup.py` (groups of order 63 etc.), `check.py` (independent checker), `merge_ref.py` (reference merge and Pike reproduction), `sa.cpp`, `pstart.cpp` (first prototype).
- `runs/`: calibration and long-run logs.
- `lean/Formal/Kotzig/AutBound.lean`: Burnside divisibility (`card_dvd_of_fixed_eq`), `card_dvd_62`, `card_dvd_63`, `two_group_card_le_two`, `prime_orders`.
  - Standard axioms only (propext, Classical.choice, Quot.sound), no `native_decide`.
  - Ihrig's theorems and the Sylow/transfer steps are hypotheses or are on paper (§2).
  - The file is not yet imported from `Formal.lean`, since that is outside our write scope.

**Trust base for the negative runs:** the C++ engines. Every reported hit at smaller orders was re-verified by `check.py`, and the merge engine reproduces Pike's K_56.
