# All-even sets in R^3 (Kalmanovich–Nivasch, arXiv:2610.38864): attempt report

Date: 2026-11-30.
Status: **ALREADY SOLVED ELSEWHERE** for the assigned target (the height-rigidity / strong conjecture). We have some small new partial results on the neighbouring open questions. See STATUS_CHECK.md for the literature check.

## 1. Status of the targets
| Statement in KN | Status |
|---|---|
| Conj. 2.1 (strong): no spanning line-all-even set in R^3. Equivalently, every planar all-even set is height-rigid | **FALSE.** 316-point T_d-invariant set in [-4,4]^3, GitHub `byigitt/line-all-even`, 2026-11-27. **Independently verified here.** |
| Conj. 9.1: every planar all-even set has a monotonically contagious triangle | **FALSE.** Levinstein, Zenodo 10.5281/zenodo.24536092, 2026-11-25. Not re-checked here. |
| Conj. 1.2 (weak; Seoane-Sepúlveda's question): no all-even set in R^3 | **open** |
| Problem 9.2: n_A(ℓ) ≤ 8 for some ℓ ⇒ height-rigid? | **open** |

## 2. Independent certification of the refutation of Conj. 2.1
- `scripts/check_lae.py` was written from scratch; we did not run their `verify.py`. On `dl/byigitt/points.txt` it reports:
  - n = 316 points;
  - 1597 secant directions, with line counts in [80, 314], all even;
  - the set affinely spans R^3 and is not centrally symmetric.
  
  The line count along a primitive direction d is |{d × p : p ∈ S}|, which is exact integer arithmetic.
- **Reproduced from scratch.** Our own SAT search (`scripts/ae3.py`, CryptoMiniSat with native XORs) over T_d-invariant subsets of [-4,4]^3 finds exactly this set in 15 s. Enumerating all solutions gives exactly **2** T_d-invariant spanning line-all-even subsets of [-4,4]^3: S and its mirror image −S. None exist in [-3,3]^3 for T_d, T or O, and none exist in [-4,4]^3 for O.
- **Explicit non-height-rigid planar all-even set.** Apply π(x,y,z) = (x+101z, y+10202z) to S. This gives `results/planar_nonrigid_316.txt`: 316 integer points in Z^2, with the height column = z. `scripts/planar_cert.py` checks exactly that:
  - π is injective on S;
  - A = π(S) is planar all-even (1597 secant directions, all with an even number of lines);
  - z is admissible (every parallel class lifts with a common slope);
  - z is not affine.
  
  This is a direct certificate against "every planar all-even set is height-rigid". It does not use KN's Theorem 3.3, only its definitions. Note that the smaller projection (x+10z, y+100z) creates new parallelisms and is *not* all-even, so the genericity of π matters.
- **The lift space is exactly one-dimensional beyond the affine heights.** `scripts/liftdim.py` computes the rank of the full height-rigidity matrix of A (48173 rows) modulo p = 2147483629. The nullity is 4, so dim_Q ker R(A) = 4 = 3 + 1. The only non-affine admissible height is z. Equivalently, S admits no further parallelism-preserving lift to R^4.

## 3. New observations on the weak conjecture (Seoane-Sepúlveda's question)
- **(a) Projection reformulation.** S ⊂ R^3 is all-even ⇔ *every* parallel projection of S to a plane is a planar all-even set ⇔ every nonzero linear functional takes an even number of values on S.
  - Proof: m_S(u) = m_{π_d S}(u) for every u ⊥ d, and every u is ⊥ some d.
  - As a finite test: |S| even, plus n_S(d) even for every secant direction d, plus m_S(u) even for every u = d_1 × d_2 with d_1, d_2 non-parallel secant directions. A u orthogonal to exactly one secant class d has m_S(u) = n_S(d).
  - This is what `scripts/ae3.py --mode ae` and the independent `scripts/check_ae.py` implement.
- **(b) Half-turn obstruction. Lean-verified; new as far as we know. No set with a half-turn symmetry is all-even.**
  - Proof: let ρ be the half-turn about an axis a through c, and let p ∈ S. Choose u ⊥ a with u ⊥ (p − c). Then ρ negates u·(x − c), so the value set {u·(q − c)} is symmetric and contains 0. It therefore has odd size.
  - More generally, any symmetry whose linear part has a 2-dimensional (−1)-eigenspace on functionals is forbidden.
  - Consequences:
    - Every symmetry group containing a 2-fold rotation is excluded. This includes T, T_d, O, D_n, C_2, the symmetry group of the line-all-even counterexample, and all C_n with n even.
    - The admissible finite symmetry groups of an all-even set in R^3 are among C_n, C_nv and C_nh with n odd. The reflection groups must have S avoid the mirror planes; C_nh requires S to avoid the horizontal plane through the centre.
    - So the strong-conjecture counterexample's T_d symmetry is exactly what *cannot* survive for the weak conjecture.
  - Lean: `formal/Formal/AllEven/HalfTurn.lean`, theorem `AllEven.not_isAllEven_of_halfTurn`. It also contains `not_isAllEven_of_centrallySymmetric` (KN's remark) and the general reversal criterion `not_isAllEven_of_reversal`.
  - The file is sorry-free, uses no `native_decide`, and its axioms are `[propext, Classical.choice, Quot.sound]`. Check with `cd formal && lake env lean Formal/AllEven/HalfTurn.lean`.
  - The file is not imported from `Formal.lean`, because we may only write in `formal/Formal/AllEven/`.
- **(c) Exhaustive SAT: no all-even set inside small integer boxes.** CryptoMiniSat with all line and plane parity constraints; every UNSAT run is sound because each constraint is necessary. No all-even subset of:
  - {0..a−1}×{0..b−1}×{0..c−1} for (a,b,c) = (3,3,3), (4,3,3), (4,4,3), (4,4,4), (5,4,4), (5,5,4), (5,5,5) and (6,5,5). The 6×5×5 run used the face-touching restriction, which is valid because all smaller boxes are UNSAT. It took 388 s.
  - C3-invariant subsets (cyclic coordinate permutation) of [-2,2]^3.
  
  Nobody has reported such a computation before, but it is modest evidence: integer planar all-even sets already need boxes as wide as 11×4 (KN's S_8).

## 4. Problem 9.2 (8-line case): bounded search, negative
- If a spanning line-all-even S has n_S(d) = 8 for some d, its generic projection answers Problem 9.2 negatively.
- The 8 projected lines must form an 8-point planar set with no singly-determined direction (KN §8 argument). We enumerated all such 8-subsets of the 5×5 grid (56 classes up to grid symmetry; `results/bases8_5x5.txt`), plus KN's S_8.
- For each base B, we searched spanning line-all-even S ⊂ B × {0,…,h−1} meeting all 8 vertical lines, for h = 3..6 (S_8: h = 2..5).
- **No solution** was found (`logs/p92_bases5x5.log`, `logs/p92_S8.log`). The minimum line count of the 316-point set is 80, so it says nothing about Problem 9.2.

## 5. Smaller line-all-even counterexamples
We searched for smaller spanning line-all-even sets with other symmetry groups in [-k,k]^3. Groups lacking −I are needed, since central symmetry kills line-all-evenness.

| Box | Groups | Result |
|---|---|---|
| [-3,3]^3 | T, T_d, O, D_3 | none |
| [-4,4]^3 | O | none |
| [-4,4]^3 | T_d | exactly the 316-point set and its mirror image |
| [-4,4]^3 | D_3 | timed out after 40 min |
| [-4,4]^3 | **T** (chiral tetrahedral rotation group, order 12) | **new spanning line-all-even sets with 164 and 180 points**, plus the 316 one |

- **New smaller counterexample to KN Conj. 2.1.** `results/lae_T_164.txt` is a 164-point subset of [-4,4]^3.
  - Structure: it is a union of 15 orbits of T, with representatives
    (4,4,−1) (4,2,−3) (4,2,−1) (4,1,−2) (4,1,0) (4,1,2) (4,0,3) (3,3,−3)[size 4] (3,3,1) (3,2,0) (3,2,2) (3,1,−1) (2,2,−1) (2,0,1) (1,1,1)[size 4].
  - It is invariant under T but **not** under T_d, and not centrally symmetric.
  - Line counts: 829 secant directions, line counts in [60, 162], all even (independent checker).
  - The set spans R^3.
  - Its parallelism-preserving lift space has dimension exactly 4 (rank mod p).
  - Planar certificate: `results/planar_nonrigid_164.txt` is π(S) with π = (x+101z, y+10202z). It is a **164-point planar all-even set in Z^2 with an explicit admissible non-affine height**, checked by `planar_cert.py`. Its admissible-height space has dimension exactly 4.
  - The 180-point solution is `results/lae_T_180.txt`; it also verifies.
- **Minimality is not established.**
  - Within T-invariant subsets of [-4,4]^3, the enumeration hit its 40-min timeout after finding 10 solutions: 4 of size 164, 4 of size 180 and 2 of size 316. These are presumably images of one another under O_h; see `logs/lae_T_k4_enum.log` and `results/lae_T_k4_enum.txt.stream`.
  - The cardinality-constrained run (|S| ≤ 162) timed out after 40 min, so we have no proof that 164 is minimal even within this family.
  - Unconstrained small boxes up to 4×4×3 contain no spanning line-all-even set.
- Like every T-invariant set, these sets are **not** all-even, by the half-turn obstruction. For example, 9 planes ⊥ e_1 meet the 164-point set.
- Lean: the per-direction parity check of the 164-point set (829 directions × 164 points) is too large for kernel `decide` without `native_decide`, so it is certified only by the two independent Python checkers. These are our own `check_lae.py` and the CryptoMiniSat model.

## 6. Files
- `STATUS_CHECK.md`: literature check and definitions.
- `scripts/check_lae.py`: independent line-all-even checker.
- `scripts/check_ae.py`: independent all-even checker.
- `scripts/planar_cert.py`: planar non-rigid certificate.
- `scripts/liftdim.py`: exact (mod p) lift-space dimension.
- `scripts/ae3.py`: SAT generator and solver, with `run_*.sh`/`minimize.sh` drivers.
- `scripts/bases8.py`, `scripts/p92_batch.py`: the Problem 9.2 search.
- `results/`: certificates and solutions. `logs/`: all run logs.
- `dl/`: the arXiv source/PDF and the downloaded third-party point set. This is untrusted data, used only as input to our checkers.
- `formal/Formal/AllEven/HalfTurn.lean`: the Lean proof.
