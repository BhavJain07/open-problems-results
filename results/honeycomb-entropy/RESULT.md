# Residual entropy of the J1–J2 honeycomb Ising model at J2 = −1/4

Candidate #6 in `NICHE_PHYSICS.md`. Novelty check: see `STATUS_CHECK.md`. Code: `code/`. Logs: `logs/`.

## Summary

| Item | Status |
|---|---|
| Ground states = configurations where every spin agrees with ≥ 2 of its 3 neighbours | **proved** (Theorem 1 below) |
| Equivalent forms: loops on the triangular lattice; matchings with even hexagons | **proved** (Corollary 2) |
| High-precision value | S₀ = **0.230 960 937 233 00(2)** per site. This is a tensor-network value (iTEBD, χ up to 128), **not certified**. It agrees with Monte Carlo 0.230 960 93(14) and with exact cylinder transfer matrices. |
| Certified (rigorous) bounds | **0.2083 ≤ S₀ ≤ 0.2480** (P = 14 strips, Collatz–Wielandt with a directed error margin). The previous best rigorous lower bound was ln2/8 = 0.0866. This is only **1 certified digit**; the goal of ≥ 6 was **not reached** (see §3–4). |
| 12 certified digits via Calkin–Wilf / Engel | **not achievable as proposed**: the model is not reflection positive (spectral obstruction, §3). |
| Closed form | **none found**: no free-fermion structure, and PSLQ finds no relation at 14 digits. Not claimed. |

## 1. Ground-state characterisation (rigorous)

**Setup.** Take H = −J1 Σ_⟨ij⟩ s_i s_j − J2 Σ_⟨⟨ij⟩⟩ s_i s_j, with J1 = 1 and J2 = −1/4, on the honeycomb lattice. Use a finite periodic patch, or any finite patch in which each site has its full neighbourhood.

**Theorem 1.** The ground-state energy per site is −3/4. A configuration is a ground state if and only if every spin agrees with at least two of its three nearest neighbours.

**Proof.**
- Every next-nearest-neighbour pair {j, k} has exactly one common neighbour i. On the honeycomb lattice, two sites at graph distance 2 are joined by a unique path of length 2, because the lattice has no 4-cycles.
- Each NN bond lies in exactly two "stars" (the star of i is i together with its 3 neighbours). Each NNN pair lies in exactly one star.
- Hence H = Σ_i e_i, with e_i = −½ s_i σ_i − J2·Σ_{j<k ∈ N(i)} s_j s_k, where σ_i = Σ_{j∈N(i)} s_j.
- Since Σ_{j<k} s_j s_k = (σ_i² − 3)/2, this gives e_i = −½ s_i σ_i + (σ_i² − 3)/8.
- The possible values are σ_i ∈ {±1, ±3}:

| Case | e_i |
|---|---|
| s_i σ_i = 3 | −3/2 + 3/4 = −3/4 |
| s_i σ_i = 1 | −1/2 − 1/4 = −3/4 |
| s_i σ_i = −1 | +1/4 |
| s_i σ_i = −3 | +9/4 |

- So e_i ≥ −3/4, with equality iff s_i σ_i > 0, i.e. iff s_i agrees with at least 2 of its 3 neighbours.
- The ferromagnetic state attains equality at every site. Hence E_GS = −3N/4, and the ground states are exactly the configurations in which every star is minimal. ∎

**Corollary 2 (equivalent descriptions).**

(a) *Domain walls as loops.* Call a bond unsatisfied if its two spins differ. In a ground state, each site has at most one unsatisfied bond. So the unsatisfied bonds form a matching M of the honeycomb lattice. M is also a cocycle: every hexagon contains an even number of edges of M (0 or 2).

Conversely, every such matching comes from exactly 2 spin configurations on simply connected regions (on the torus, subject to homology constraints). On the dual triangular lattice, M is a family of vertex-disjoint closed loops that only go straight or turn by ±60°; sharp 120° turns are forbidden. The reason: two dual edges at 60° bound a common triangle, i.e. they would meet at a common honeycomb site.

(b) *Row form, used by the code.* Use brick-wall coordinates: the rows are the zigzag chains, and the rung (x,y)–(x,y+1) exists iff x+y is even.

A configuration is a ground state iff:
- every row consists of runs of length ≥ 2;
- for every rung, the two endpoints agree, unless both are interior points of their runs.

The second condition is a pairwise kernel between consecutive rows. So the ground states form a nearest-neighbour 2-D shift of finite type, and S₀ is its topological entropy, normalised per site.

*Definition used.* S₀ = lim (1/N) ln(number of locally admissible patterns on an N-site box). This is the free-boundary limit. Torus ground-state counts are bounded above by box counts, so the residual entropy on tori is at most S₀. Every numerical method below converges to the same number.

## 2. High-precision value (non-rigorous but very well converged)

**Transfer along the armchair direction.**
- Along x, the per-row state is (s, a), where a = [s equals the spin one column back].
- The column-to-column transfer is a **brickwork of identical 16×16 two-row gates**, and each gate is a 0/1 matrix.
- The gate for vertical partners y, y+1 works as follows. Let v = [s_y = s_{y+1}].
  - A site with a + v = 0 is forbidden.
  - A site with a + v = 1 must agree with its right neighbour.
  - A site with a + v = 2 is free.
- This gives an exact infinite-height transfer that is ideal for iTEBD/boundary-MPS. The code is in `code/xgate.py`, `code/itebd3.py`.

**Estimator.**
- Run power iteration (Hastings-form iTEBD) for the right fixed point ψ of G₁G₀ and the left fixed point φ (transposed gates).
- Then λ = ⟨φ|G₁G₀|ψ⟩/⟨φ|ψ⟩ per unit cell, computed from mixed transfer matrices. This is second-order in the MPS error.
- S₀ = ln λ / 4, since one unit cell is 2 rows × 2 columns.
- The estimator was checked to be exact on a product state against ring sums (`code/dbg2.py`).

**Convergence in χ** (iterations 300 vs 600 agree to 1e-15):

| χ | S₀ estimate |
|---|---|
| 8 | 0.230 951 073 2 |
| 16 | 0.230 960 922 4 |
| 24 | 0.230 960 936 197 |
| 32 | 0.230 960 937 220 99 |
| 48 | 0.230 960 937 230 44 |
| 64 | 0.230 960 937 232 91 |
| 96 | 0.230 960 937 233 008 |
| 128 | 0.230 960 937 233 008 |

**→ S₀ ≈ 0.230 960 937 233 00, with an estimated uncertainty of a few × 10⁻¹⁴.** This agrees with the paper's 0.230 960 93(14) and resolves 6 further digits.

**Cross-checks with exact finite-cylinder transfer matrices** (Perron eigenvalue by Arnoldi):

| Cylinder | Values of ln ρ per site |
|---|---|
| zigzag rows, circumference W (`code/tm.py`) | W=12: 0.231142, 14: 0.231096, 16: 0.230911, 18: 0.230963, 20: 0.230972, 22: 0.230958 |
| armchair, circumference H rows (`code/xgate.py`) | H=8: 0.231239, H=10: 0.230923 |

These oscillate around and converge to the iTEBD value. Per two rows, the y-direction gap is |λ₂/λ₁| ≈ 0.29, so the correlation length is short. That is why the tensor network converges so fast.

## 3. Why 12 certified digits via Calkin–Wilf / Engel is not available here

Calkin–Wilf, Engel and Friedland-type bounds need a symmetric (reflection-positive) transfer matrix. That gives λ^{2p} ≤ Tr T^{2p}, which supplies the upper bound from periodic cylinders, and the Rayleigh-quotient lower bound. This model has neither.

- **Zigzag rows.** The two layer kernels A (rungs at even columns) and B = PAP⁻¹ (odd columns) are each symmetric. But A is indefinite: its local factor has eigenvalue (1−√5)/2, and the minimal eigenvalue of A is −1.62, −2.96, −4.63 at W = 6, 8, 10. The two-row transfer AB has genuinely complex spectrum, e.g. max|Im λ|/ρ ≈ 0.07 at W = 12 for the subleading pair.
- **Armchair direction.** Same picture: max|Im λ|/ρ ≈ 0.44 at H = 6.
- **Why no re-encoding helps.** A complex spectrum of the period-2 transfer is basis-independent, because it is fixed by the torus partition functions. So no re-encoding (spins, walls, matchings) gives a symmetric transfer in these directions.
- **Mirror planes.** Every mirror plane of the honeycomb lattice either bisects bonds (kernel not PSD) or contains bonds (site kernel [[1,1],[1,0]], not PSD).
- **Exact proof of the obstruction** (`code/exact_rp.py`, sympy exact integer arithmetic). On the W = 6 cylinder (20 row states):
  - the characteristic polynomial of AB factors as (x+1)⁴(x−1)¹⁰(x³−24x²+120x−49)(x³+8x²+16x−9);
  - the last cubic has discriminant −4491 < 0, so AB has a pair of non-real eigenvalues;
  - A has eigenvalue −(1+√5)/2 < 0.
  
  Hence no change of basis makes the period-2 zigzag transfer symmetric, and the Calkin–Wilf/Engel hypotheses fail as a theorem, not just numerically.
- **Concrete witness.** The "periodic cylinder upper bound" ln ρ_per(L)/(2L) ≥ S₀, which holds for RP models, is **violated** here. Armchair H = 6 gives 0.230100, and zigzag W = 10 gives 0.230266, both below S₀ = 0.230961.

Without reflection positivity, every bound we could make rigorous converges only like O(1/P) in the strip size, not exponentially. The scout's "10⁻¹² or better" estimate assumed RP, so it does not apply.

## 4. Certified bounds (rigorous, O(1/P))

Both bounds use the exact armchair strip transfer. ρ is bracketed by Collatz–Wielandt quotients min/max (Mx)_i/x_i, where x is a float Perron approximation, with a 10⁻⁹ relative margin for floating-point summation of non-negative terms (`code/strips.py`).

- **Lower bound.** Make every P-th row all-'+' (P even). A '+' row's sites agree with both horizontal neighbours, so these rows glue arbitrary blocks of P−1 free rows. Hence S₀ ≥ ln ρ_cc(P)/(2P).
- **Upper bound.** Cut the plane into P-row blocks. For sites whose rung partner lies outside the block, keep only the necessary condition "at least one horizontal agreement" (row validity). Then Z ≤ Π Z_block, so S₀ ≤ ln ρ_relax(P)/(2P).

| P | lower bound | upper bound |
|---|---|---|
| 4 | 0.163926 | 0.290484 |
| 6 | 0.176646 | 0.270445 |
| 8 | 0.191766 | 0.260543 |
| 10 | 0.199202 | 0.254628 |
| 12 | 0.204551 | 0.250701 |
| 14 | 0.208311 | 0.247930 |

**Certified: 0.2083 ≤ S₀ ≤ 0.2480.** The first certified digit is 0.2. This improves the published rigorous lower bound (0.0866) by a factor of 2.4. The interval contains the tensor-network value 0.230960937233 and the Monte Carlo value.

The P = 14 runs took about 1 h each (4^13 to 4^14 states). P = 16 would need about 8–30 GB per vector, which breaks the memory limit and the 1-hour-per-step rule. The bound gap shrinks only like about 0.55/P, so reaching 6 digits this way would need P ≈ 10⁵.

Pushing these bounds further costs 4^P memory and gains only about 0.3/P. An exponentially convergent certificate would need a different idea, for example:
- a Collatz–Wielandt bound with an MPS test vector plus an intertwiner LP certificate;
- a computer-assisted proof of exponential mixing (disagreement percolation).

Both are substantial projects; see §6.

## 5. Closed form? (negative evidence; nothing claimed)

- **Free-fermion test.** In a free-fermion transfer matrix, products of single-excitation ratios λ_iλ_j/λ_0 reappear in the spectrum. For W = 6, 8, 10, 12, **0 of 28** such products among the top 8 eigenvalues are eigenvalues (`code/fftest.py`). Together with the complex spectrum and the lack of RP, this is strong evidence that the model is **not** Pfaffian / free-fermion in this form.
- **PSLQ at 14 digits** (`code/pslq.py`, tolerance 1e-13, coefficients ≤ 200). S₀ was tested against 1 and pairs from {ln2, ln3, ln φ, π, Catalan G, ln(1+√2), π√3, Cl₂(π/3), ln5, ln7, ζ(3)}, also divided by π. No relation was found.
- **Algebraic test.** e^{S₀} = 1.259810026822515 and e^{4S₀} = 2.518954032602985 show no low-height algebraic relation. The only "hit" is a degree-4 polynomial with coefficients near 900, which is at the noise level for 14 digits and is spurious.
- **Conclusion.** No closed form is conjectured.

## 6. What would finish the job

1. **More non-rigorous digits.** 20+ digits would make the PSLQ search meaningful. VUMPS or CTMRG at χ ≈ 200–400 should reach 1e-18 given the short correlation length. Run it with mpmath or double-double arithmetic, because float64 limits the estimator at about 1e-15.
2. **Certified digits.** This needs a non-RP certification scheme, e.g. a Collatz–Wielandt quotient for the infinite-height column transfer with a non-negative MPS test vector, with an LP/intertwiner proof that the quotient is uniform over all columns. The short ξ_y makes this plausible in principle, but it is a research project.

## Files
- `code/probe.py` — dense row transfer (small W); spectra of A and AB.
- `code/tm.py` — zigzag-row cylinder transfer (W ≤ 22).
- `code/xgate.py` — the armchair gate and exact armchair cylinders.
- `code/xdir.py` — brute-force armchair check.
- `code/itebd3.py` — iTEBD and second-order estimator (the main high-precision value). Depends on `code/itebd2.py`.
- `code/strips.py` — rigorous strip bounds.
- `code/fftest.py`, `code/pslq.py` — closed-form tests.
- `code/exact_rp.py` — exact proof that the transfer spectrum is non-real (no reflection positivity).
- `code/dbg.py`, `code/dbg2.py` — estimator validation.
- `logs/` — background run logs.
- `.venv/` — local Python 3.12 environment (numpy, scipy, mpmath, python-flint).
