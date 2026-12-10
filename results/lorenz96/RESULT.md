# Lorenz-96 (N = 5) has positive topological entropy for all F in [7.96752, 8.07944]: a computer-assisted proof

Status: **certified** (F = 8: 2026-12-07; parameter interval and complete entropy proofs: 2026-12-08). All covering
relations, disjointness and transversality conditions are verified in interval arithmetic with CAPD 6, reused
read-only from `../three-body-kam/ext/capd-src/build`. Novelty checks are in `STATUS_CHECK.md`: no earlier rigorous
chaos result for Lorenz-96 was found at any N.

## Theorems

System: ẋ_i = (x_{i+1} − x_{i−2}) x_{i−1} − x_i + F, i mod 5, on R^5. Section Π = {x_0 = 2}; P = return map to Π in
the direction ẋ_0 > 0; G = P² with return time τ. Graph A: edges 0→0, 0→1, 1→2, …, 8→9, 9→0 (10 vertices).
ρ = 1.19749… is the largest root of ρ^10 = ρ^9 + 1, so log ρ = 0.18022….

**Theorem 1 (F = 8).** The ten parallelepipeds N_0, …, N_9 ⊂ Π in `proof/l96_chain.in` satisfy (H1)–(H4) below,
with return times τ ∈ [2.8335, 2.9725]. Output: `proof/l96_chain.out` (ALL VERIFIED, about 20 s).

**Theorem 2 (parameter interval).** For every F ∈ [7.96752, 8.01968] there are ten parallelepipeds N_i(F) ⊂ Π satisfying
(H1)–(H4) for G_F with the same graph A. For every F ∈ [8.01968, 8.07944] there are nine, with graph A′: edges
0→0, 0→1, …, 7→8, 8→0, cycle lengths 1 and 9, ρ′ = 1.21315, log ρ′ = 0.19322. In both cases with return times τ ∈ [2.8081, 2.9850]. The interval is the union of
750 closed subintervals [F_k^−, F_k^+] with decimal endpoints (consecutive ones share an endpoint). On subinterval
k the sets are N_i(F) = c_{k,i} + (F − F_k) d_{k,i} + E_{k,i} R_{k,i} (they move with F), given in
`proof/param/{up,dn}_NNNN.in`; outputs in the matching `.out` files, each ending in ALL VERIFIED.
`src/check_param.py proof/param` checks that the verified subintervals tile [7.96752, 8.07944] without gaps.

Hypotheses (all certified by `src/cover.cpp`):
- (H1) the N_i are pairwise disjoint, and the vector field crosses Π upwards on them: (f_F)_0 > 0 on every N_i;
- (H2) for x ∈ ∪N_i the first two upward passages through Π happen at τ_1(x) < τ(x), both transversal; these
  times, P and G are continuous; T_min ≤ τ ≤ T_max;
- (H3) N_i ⇒ N_j (Gidea–Zgliczyński covering, one exit direction) for every edge of A;
- (H4) half-step disjointness: P(N_i) ∩ N_j = ∅ for all i, j.

**Theorem 3 (entropy; paper Section 4, full proofs).** Under (H1)–(H4), let Λ_A be the set of points of ∪N_i with a
full G-orbit in ∪N_i whose itinerary is A-admissible. Then:
- (a) G is injective on ∪N_i (uses H4);
- (b) Λ_A is compact, G|Λ_A is a homeomorphism, and the itinerary map π: Λ_A → Σ_A is a continuous surjection with
  π∘G = σ∘π; every periodic itinerary is realised by a periodic orbit of G;
- (c) h_top(G|Λ_A) ≥ log λ_A (factor map: Walters Thm 7.2; SFT entropy: Walters Thm 7.13);
- (d) K = Λ_A ∪ P(Λ_A) is compact and P-invariant, P|K is continuous, and h_top(P|K) ≥ ½ log λ_A (Walters Thm 7.10);
- (e) X = {φ_t(x) : x ∈ Λ_A, 0 ≤ t ≤ τ(x)} is compact and flow-invariant, and h_top(φ_1|X) ≥ log λ_A / T_max.

Proof of (e): the map (x, s) ↦ φ_s(x) from the suspension of (Λ_A, G) under τ onto X is a continuous bijection, so a
conjugacy. Injectivity is exactly where (H1), (H2) and (H4) are needed. Then apply the variational principle for G,
Abramov's formula h_μ(ψ_1) = h_ν(G)/∫τ dν for the special flow, and the variational principle for ψ_1.

**Corollary.** For every F ∈ [7.96752, 8.07944]:
- h_top(G|Λ_A) ≥ log ρ = 0.1802;
- h_top(P|K) ≥ 0.0901;
- h_top(φ_1|X) ≥ log ρ / 2.9850 ≥ 0.0603 (at F = 8: log ρ / 2.9725 > 0.0606);
- G has a fixed point in N_0, which by (H4) has minimal period 2 for P.

X lies in the global attractor, so the time-one map on the attractor has positive entropy.

## What changed on 2026-12-08

1. **Parameter interval.**
   - Fixed sets cannot work: the periodic point moves at |dp/dF| ≈ 2.1 while the sets have radius ~1e-5. Even with
     F treated well, fixed sets fail beyond |F − 8| ≈ 1e-6.
   - The verifier now runs the **extended system** (x, F) with F' = 0. F enters the Lohner set as a linear
     direction instead of a wrapped interval constant.
   - The **sets move with F**: N_i(F) = c_i + (F − F_c) d_i + E_i R_i, where d_i ≈ dc_i/dF comes from central
     differences of the continued periodic point and homoclinic orbit (`src/design4.cpp`). The target chart is
     B (y − c − (F − F_c) d), computed in the same affine form, so the parameter enters only at second order.
   - Geometry along the sweep. Tags in `proof/param/` and their radii, given as (u, s) for N_0 and (u, s) for the
     chain sets:

     | tag | F range | N_0 (u, s) | chain sets (u, s) | sets | other changes |
     |---|---|---|---|---|---|
     | `dn`, `up` | [7.99232, 8.01968] | (4e-5, 6e-5) | (2.5e-5, 5e-5) | 10 | none |
     | `dnb` | [7.98536, 7.99232] | (4e-5, 6e-5) | (2.5e-5, 5e-5) | 10 | s-radius of N_4 ×1.6 (= 8e-5) |
     | `dnc` | [7.96752, 7.98536] | (6e-5, 6e-5) | (3e-5, 5e-5) | 10 | N_4 s-radius 8e-5 |
     | `upb` | [8.01968, 8.07944] | (1e-4, 6e-5) | (2.5e-5, 5e-5) | 9 | N_4 s-radius 8e-5 |

     In `upb` the chain starts at q_1, because q_0 slides towards p as F grows and the box at q_0 would hit N_0.
   - Why the sweep stopped:
     - below 7.96752, both halves of a subinterval failed;
     - above 8.07944, the non-rigorous homoclinic continuation lost the orbit ("BAD homoclinic orbit").

     Neither is evidence against chaos there. The design would need rework to go further. Margins are thin
     near the ends: 45 of 750 subintervals have some max|Q_s| ≥ 0.99. This is still a proof, because the
     comparison with 1 is strict on outward-rounded bounds.
   - Superseded runs are in `work/superseded/` and are not part of the proof.
   - Restart states for the continuation are `proof/param/*.state` and `guess_F*.txt`.
   - The remaining limit is Lohner wrapping (∝ set diameter², and the φ-direction adds diameter |d|·ΔF). With
     radii (4e-5, 6e-5) for N_0 and (2.5e-5, 5e-5) for N_1..N_9, one design verifies a subinterval of width
     1.6e-4. `src/sweep.py` continues the homoclinic orbit along F, redesigns at every midpoint, verifies, and on a
     failure retries the two halves.
2. **New certified conditions** (needed for the entropy proofs, previously not checked):
   - (H1) transversality: (f_F)_0 > 0 on every N_i;
   - (H4) half-step disjointness: P(N_i) ∩ N_j = ∅.

   Both hold with large margins. The F = 8 input now ends with the line `half 2`, which enables (H4).
3. **Entropy proofs.**
   - Λ is now restricted to admissible itineraries (Λ_A). Before, π could land outside Σ_A.
   - G is injective; this needs (H4).
   - The flow bound goes through an explicit conjugacy with the suspension flow, followed by Abramov's formula.
     The earlier text applied Abramov to the flow on φ_{[0,τ]}(Λ) without showing that this flow is the special
     flow. That is a gap when P(Λ) meets Λ, and (H4) closes it.

## How the h-sets were found (non-rigorous)

- **F = 8** (`src/design3.cpp`).
  - Period-2 point p; DP²(p) has eigenvalues −8.4659, 0.076 ± 0.074i, −3.8e-6.
  - Homoclinic point q_0 ∈ W^u_loc(p) at |u| ≈ 1.3e-4. Its orbit makes a 5-step excursion and returns along W^s(p).
  - N_0 is a box at p in the eigenframe. N_{j+1} is a box at q_j = G^j(q_0), j = 0..8, with frame (forward-propagated
    unstable direction, backward-propagated stable 3-plane).
  - Radii: N_0 3e-5 / 6e-5; N_j u-radius 2e-5, with s-radii shrinking from 6.6e-5 to 2e-6.
- **Parameter interval** (`src/design4.cpp`, `src/sweep.py`).
  - Same chain geometry.
  - Fixed-step (h = 0.02) double integration, so that the numerical map is smooth in the initial point.
  - The homoclinic point is found as a root of the u-coordinate of G^6, then refined along W^u by the
    u-coordinate of G^8.
  - The continuation in F uses the predicted dt/dF of the W^u parameter.

## What is verified rigorously (`src/cover.cpp`)

- **Charts.**
  - Each set is N = {c + (F − F_c) d + E q : q ∈ Π_a [−r_a, r_a]}, with the first row of E and d zero, so N ⊂ Π exactly.
  - Targets are read through y − c − (F − F_c) d = τ v + E q, with v ≈ f(c). Projecting along the flow removes the
    crossing-time smear.
- **Covering N ⇒ M** via (E) and (A):
  - (E): the images of the two u-faces lie on opposite sides of |Q_u| ≤ 1;
  - (A): image points with |Q_u| ≤ 1 have |Q_s|_∞ < 1, checked by adaptive bisection in q_u.

  These imply the GZ covering through an explicit homotopy (paper Lemma 3.4). The GZ chain theorem then gives
  orbits and periodic orbits for admissible chains.
- **Disjointness.** Each pair is checked in the chart of one set, splitting into up to 12^4 sub-boxes.
- **Transversality.** (f_F)_0 > 0 on 4^4 boxes covering each set.
- **Half-step.** Each set is split into 2 pieces; P(piece) is enclosed as a box and shown to miss every set.
- **ODE enclosures.**
  - CAPD `IPoincareMap`, Taylor order 20, adaptive steps, `C0HOTripletonSet`, affine output A(P^n(X) − c).
  - With an interval parameter, the extended vector field (x, F) has F' = 0.
- **Margins.**
  - F = 8: edges |Q_u| ≥ 4.79, max |Q_s| ≤ 0.397.
  - Over the whole parameter interval: edges |Q_u| ≥ 1.010, max |Q_s| ≤ < 1 (strictly; the closest cases print as 0.99999 or 1 at 6 digits).
- **Consistency check.** `proof/l96_chain_par8.in` contains the F = 8 sets run through the extended-system code
  path, with F ∈ [8 − ulp, 8 + ulp] and d = 0. It verifies with essentially the same margins as the fixed-parameter run (max |Q_s| 0.3969 vs 0.3966).

## Validation on a known case

Rössler (a = b = 0.2, c = 5.7), section {x = 0, ẋ > 0}. The same `cover` binary proves a full 2-shift for P² with two
boxes, so h_top(P) ≥ ½ log 2, reproducing Zgliczyński 1997 (`proof/rossler.in`, `proof/rossler.out`).

## Files and how to re-run

- `proof/reproduce.sh` rebuilds and reruns Rössler, Theorem 1 and the F = 8 extended-system check (about 1 min).
- `proof/reproduce_param.sh` reruns all 750 subintervals of Theorem 2 from the stored inputs, then the tiling
  check. It takes about 20 s per subinterval; use `JOBS=2` for 2 cores, about 2.3 h. Results go to
  `proof/param_rerun/`.
- `python3 src/check_param.py proof/param` re-checks the tiling and the margins of the stored outputs (instant).
- `proof/param/`: inputs and outputs per subinterval, sweep logs `{up,dn,dnb,dnc,upb}.log` (the logs also list
  failed attempts), and the starting guesses `guess_F*.txt`. Files named `*_failed.*` are subintervals that failed and were then covered by their two halves
  `*_h0`, `*_h1`; they are not part of the proof.
- Sources:
  - `src/cover.cpp`: the rigorous verifier;
  - `src/design3.cpp` and `src/design4.cpp`: design, non-rigorous;
  - `src/sweep.py`: parameter sweep driver;
  - `src/check_param.py`: tiling and margin check.

## Caveats

- **Trusted base.** CAPD, the compiler and rounding mode, and `cover.cpp`. There is no independent second verifier.
- **Weak bound.** The bounds log ρ ≈ 0.18 (G), 0.09 (P) and ≈ 0.06 (flow) are far below λ₁ ≈ 0.477.
- **Possible improvements** (not done):
  - a shorter excursion cycle, which needs larger N_0, and wrapping limits that;
  - a second homoclinic excursion;
  - N = 4 or 6.
- **Parameter range.** The interval [7.96752, 8.07944] is limited by the set designs and the homoclinic continuation (see
  above), not by a failure of chaos. The target [7.9, 8.1] was not reached.
- **Bug found and fixed (2026-12-09).** `check_param.py` and `sweep.py` treated "NOT ALL VERIFIED" as containing
  "ALL VERIFIED". The sweep had also required exit code 0, so it was not fooled; `check_param.py` was. Both now
  require the exact final line. The tiling above was computed after the fix.
