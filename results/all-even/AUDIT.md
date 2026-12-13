# AUDIT: all-even sets in R^3 (Kalmanovich–Nivasch, arXiv:2610.38864)

Date: 2026-12-12. Adversarial referee-style audit of the claims in STATUS.md / WRITEUP.md (work dated 2026-11-30).
Audit artefacts are in `audit/`. Every program there was written for this audit, and none reuses the checkers in `scripts/`. The exception is `test_encoding.py`/`controls.py`, which *import* `scripts/ae3.py` in order to test it.

## Verdict per claim

| # | Claim | Verdict |
|---|---|---|
| 1 | 164-point T-invariant (chiral, not T_d) spanning line-all-even set in [-4,4]^3; its planar projection is a 164-point all-even set in Z^2 that is not height-rigid, with admissible-height space of dim exactly 4 | **CORRECT.** Novelty is reduced: see below |
| 2 | Lean-verified half-turn obstruction; symmetry groups only C_n, C_nv, C_nh, n odd | **CORRECT** (the Lean file is now strengthened to arbitrary axes and centres; the group classification is pen-and-paper only) |
| 3 | Projection reformulation; SAT: no all-even set in boxes up to 6×5×5, none C3-invariant in [-2,2]^3 | **CORRECT AFTER FIX.** The 6×5×5 run was face-restricted, and that restriction was justified only if 6×5×4 is UNSAT, which had never been run. It has now been run: UNSAT |
| 4 | Problem 9.2: no spanning LAE prism over the 56 grid 8-point bases (h ≤ 6) or S_8 (h ≤ 5) | **CORRECT** as a bounded statement. The reduction (8-line base has no singly-determined direction) was re-proved |

## 1. The 164-point set (`audit/fresh_check.py`, `audit/audit_sets.py`, log `audit/audit_sets.log`)
The fresh checker works from KN's definitions. It computes n_S(d) by union-find over all pairs grouped by primitive direction, and m_S(u) as the number of distinct values of <u,p>. The admissible-height system is built by fixing one reference secant per direction class, giving the rows t0(z_j−z_i) − t(z_j0−z_i0). Rank is computed mod 2^31−1 and mod 10^9+7.

- **`results/lae_T_164.txt`:**
  - 164 distinct points with max |coord| = 4.
  - Line-all-even: 829 secant directions, line counts in [60,162], 0 odd.
  - Affine rank 3.
  - T-invariant, not T_d-invariant, not centrally symmetric.
  - m_S(e1) = 9, so it is not all-even (as Thm predicts).
- **Projection π = (x+101z, y+10202z):**
  - injective;
  - the planar set has 829 secant directions, the same as in 3D, so π creates no new parallelisms;
  - the planar set is all-even.
- **Admissible heights:**
  - 1, x, y, z are exactly admissible (integer check), and rank{1,x,y,z} = 4, so z is not affine.
  - Rank is 160 mod both primes (12,537 rows), so the nullity over Q is ≤ 4.
  - **dim = 4 exactly.**
  - The file `results/planar_nonrigid_164.txt` matches π(S) with the z column.
- **Same checks on the 180-point set and the 316-point byigitt set:** all pass, and both have dim 4. For 316 the minimum line count is 80, with 1597 directions.
- **Isometry group = T exactly** (`audit/symcheck.py`): the stabiliser in O_h has order 12. Since S ⊂ Z^3 spans, its symmetry group is crystallographic, and any such finite group containing T lies in N(T) = O_h. Hence the group is T and the set is chiral.
- The orbit structure (15 T-orbits, the listed representatives, two orbits of size 4) was re-derived; see `audit/symcheck.log`.

## 2. Lean (`formal/Formal/AllEven/HalfTurn.lean`)
- `lake env lean Formal/AllEven/HalfTurn.lean` compiles (Lean v4.36.0, Mathlib fc4f59e5). The only output is linter warnings.
- There is no `sorry`, `admit`, `native_decide`, `axiom`, `implemented_by` or `extern`. `#print axioms` reports only [propext, Classical.choice, Quot.sound].
- **Statement check.**
  - `IsAllEven S := S.Nonempty ∧ ∀ u ≠ 0, Even (S.image (dot u)).card` is KN's definition verbatim.
  - The original theorem covered only the half-turn about the z-axis through the origin (plus central symmetry). The general case follows by an isometry, but that step was not formalised.
- **Strengthened during the audit.** Added (and compiled):
  - `not_isAllEven_of_reversal_at`;
  - `not_isAllEven_of_two_reversed`: any map σ with σ(S) ⊆ S that reverses two linearly independent functionals about a common centre c;
  - `not_isAllEven_of_halfTurn_axis`: a half-turn about an arbitrary axis c + Ra, given two independent functionals ⊥ a.
- **Not formalised:** the classification corollary (groups C_n, C_nv, C_nh, n odd). Its pen-and-paper proof is in the paper, and it is short and checked: the rotation subgroup must be C_n with n odd, and the index-2 extensions are C_2n → C_nh and D_n → C_nv.

## 3. SAT encodings (`audit/test_encoding.py`, `audit/controls.py`, `audit/rerun_boxes.sh`)
- **Soundness argument.** Each XOR is a necessary condition: every line direction of U, and every normal d1×d2 of U-directions. A satisfying S is all-even by the finite test, since D(S) ⊆ D(U). The orbit reductions are valid: n_S(gd) = n_S(d), and m_S(g^{-T}u) = m_S(u) for gS = S; the code uses the set {g^T}, which equals {g^{-T}}.
- **Constraint-generation unit test.** For 150 random subsets of boxes 3×3×3, 4×3×3 and 4×4×3, in both ae and lae modes, two counts were compared:
  - the number of violated generated XORs;
  - [|S| odd] + #{d ∈ D(U): n_S(d) odd} + #{u ∈ N(U): m_S(u) odd}, computed by the fresh checker.

  They agreed in all cases.
- **Positive controls:**
  - With U = the KN 40-point set (arXiv:2612.11566), the LAE spanning instance is SAT and returns the 40 points (fresh-checked). The AE instance is UNSAT (66 s).
  - In the Problem 9.2 pipeline (all vertical lines required, spanning), U = KN40 is SAT.
  - T_d-invariant LAE spanning in [-4,4]^3 returns **exactly the byigitt 316-point set** in 5 s.
  - The 164, 180 and 316 sets satisfy the group-reduced instances; removing any orbit violates 27–33 XORs.
  - The negative control T in [-3,3]^3 is UNSAT, as claimed.
- **Re-run of the box chain** (`audit/rerun_boxes.log`, CryptoMiniSat 1 thread):

  | Box | Result | Time | Note |
  |---|---|---|---|
  | 3×3×3 | UNSAT | <1 s | `audit/controls.log` |
  | 4×3×3 | UNSAT | <1 s | `audit/controls.log` |
  | 4×4×3 | UNSAT | <1 s | `audit/controls.log` |
  | 4×4×4 | UNSAT | 2 s | `audit/controls.log` |
  | 5×4×4 | UNSAT | 6 s | |
  | 5×5×4 | UNSAT | 44 s | |
  | **6×5×4** | **UNSAT** | 239 s | new; closes the gap |
  | 5×5×5 | UNSAT | 124 s | |
  | 6×5×5 with all six faces met | UNSAT | 178 s | |
  | C3-invariant [-2,2]^3 | UNSAT | 27 s | |

- **Gap found.** WRITEUP justified the 6×5×5 face restriction with "all smaller boxes are UNSAT". But a subset missing a y- or z-face lies in a 6×4×5 box, which is 6×5×4 up to permutation, and that box was never run. 6×5×4 is now UNSAT, so the claim is valid.
- **Caveat.** There are no DRAT/LRAT certificates (CryptoMiniSat with native XOR). The evidence is the soundness argument plus the controls above.

## 4. Problem 9.2 search
- **Reduction re-proved.** If S is spanning LAE with n_S(d) = 8, then B = π_d(S) has no singly-determined direction. Otherwise, take fibres F1 and F2 over the unique pair; the extreme height-difference pair is unique, so its direction has |S|−1 lines, which is odd. Moreover, Problem 9.2 fails ⇔ such an S exists (KN Lemma 3.1/3.2 and Thm 8.1).
- **Bases.** `bases8.py` enumerates translation-normalised 8-subsets of {0..4}^2 with no singly-determined direction, modulo D4. It was re-enumerated independently (`audit/bases_check.py`), giving the same 56 classes.
- **Logs.** `logs/p92_bases5x5.log` has 224 "none" lines (56 bases × h = 3..6) and 0 FOUND. `logs/p92_S8.log` has h = 2..5, all ending UNSAT after cutting coplanar solutions.
- **Re-run during the audit:**
  - `audit/p92_rerun.log`: 224/224 none, 0 FOUND.
  - `audit/p92_S8_rerun.log`: h = 2..5, 4/4 none.
  - Pipeline positive control (`audit/controls.log`): with U = KN40 and all 36 vertical lines required, the instance is SAT.
- This is a bounded search only: integer bases in a 5×5 grid and integer heights below 7.

## 5. Novelty re-check (2026-12-12)
- **KN arXiv:2610.38864:** still v1 only.
- **NEW: KN arXiv:2612.11566v1 (7 Dec 2026), "Line-all-even sets in all dimensions".**
  - They disprove their own Conj. 2.1 with a **40-point** spanning LAE set in R^3, which is S_8 lifted by K = {−16,−9,9,12,16}. We verified it: 266 directions, min line count 20.
  - They also give sizes 8·5^{d−2} in R^d.
  - They pose Problem 5.1 (minimum size).
  - The weak conjecture is stated as open.
  - There is no symmetry obstruction beyond central symmetry.
- **byigitt/line-all-even:** a single commit (2026-11-27), unchanged; no issues, no forks.
- **Bronder (GitHub Aargau/line-all-even-r3, 2026-12-09):** N = 10 excluded, so 12 ≤ N_min ≤ 40. CP-SAT no-gos; Problem 9.2 is named as open.
- **Omega Institute trureturing #42059 (closed 2026-12-10):** a Lean exclusion of ten-point spanning LAE sets.
- **Levinstein (Zenodo 10.5281/zenodo.24536092)** refutes Conj. 9.1.
- **He (Zenodo 10.5281/zenodo.24668723, 2026-11-30)** shows that repetition can destroy property M.
- **Lean formalisations:**
  - google-deepmind/formal-papers(-2026) formalised KN v1, including central symmetry but no half-turn.
  - formal-conjectures issue #9799 plans to formalise 2612.11566.
- **Searches with no relevant hit:** MathOverflow (StackExchange API), Zenodo (keywords), arXiv API ("all-even", "line-all-even"; only the two KN papers), and GitHub code/issues. lefttosolve.org was not reachable (DNS failure).
- **Consequences:**
  - The 164-point set is **no longer the smallest known** spanning LAE set: 40 < 164 < 316.
  - It is still a valid, distinct example; its symmetry group is exactly T, whereas KN40 is a layered cone.
  - The half-turn/symmetry-group obstruction, the box SAT results and the bounded Problem 9.2 search were not found anywhere.
  - Weak conjecture: open. Problem 9.2: open.
- **User's own priority.** These results (including the 164-point set) were pushed to the public repo BhavJain07/open-problems-results on 2026-12-01. This is before KN's 40-point paper, but the 40-point set is smaller anyway.

## 6. Changes made
- `formal/Formal/AllEven/HalfTurn.lean`: added the general theorems (section 2). The original theorems are unchanged.
- `audit/`: new checkers, tests, controls and logs.
- `paper/`: write-up, which claims only what survives here.
