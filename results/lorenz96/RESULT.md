# Lorenz-96 (N = 5, F = 8) has positive topological entropy: a computer-assisted proof

Status: **certified** (2026-12-07). All covering relations and all disjointness conditions are verified in interval
arithmetic with CAPD 6, reused read-only from `../three-body-kam/ext/capd-src/build`. The whole proof reruns in
about 20 s on one core (`proof/reproduce.sh`). Novelty checks are in `STATUS_CHECK.md` (2026-12-06 and 2026-12-07): no
earlier rigorous chaos result for Lorenz-96 was found at any N.

## Theorem

Consider ẋ_i = (x_{i+1} − x_{i−2}) x_{i−1} − x_i + 8 for i mod 5, on R^5.
- Let Π = {x_0 = 2, ẋ_0 > 0}.
- Let P be the Poincaré return map to Π.
- Let G = P² (the second return).

There are ten pairwise disjoint compact 4-dimensional parallelepipeds N_0, …, N_9 ⊂ Π. They are listed exactly (as
double-precision numbers) in `proof/l96_chain.in`. On these sets G is defined and continuous, and the following
covering relations hold (Zgliczyński–Gidea, with one exit direction):

  N_0 ⇒ N_0,  N_0 ⇒ N_1 ⇒ N_2 ⇒ … ⇒ N_9 ⇒ N_0.

Consequences:
1. **Symbolic dynamics.** Let A be the 10×10 transition matrix of this graph and Σ_A the associated two-sided
   subshift of finite type. Define Λ = {x : G^k(x) ∈ ∪N_i for all k ∈ Z}, a compact G-invariant set. Then the map
   π: Λ → Σ_A, x ↦ (index of the set containing G^k x)_k, is a continuous surjection with π∘G = σ∘π.
   - Every periodic admissible itinerary is realised by a periodic orbit of G.
   - In particular, the 0→0 loop certifies the period-2 orbit of P near p ≈ (2, 3.04878, 8.32179, −0.32792, 2.84500).
2. **Entropy bounds.**
   - For G: h_top(G|Λ) ≥ log ρ = 0.18022…, where ρ = 1.19749… is the largest root of ρ^10 = ρ^9 + 1. The graph has
     two cycles, of lengths 1 and 10, through N_0.
   - For P: h_top(P) ≥ (1/2) log ρ ≈ 0.0901.
   - For the flow: every return time of G on ∪N_i lies in the certified interval [2.8335, 2.9725]. So the time-one map
     of the flow, restricted to the compact invariant set φ_{[0,τ]}(Λ), has entropy at least log ρ / 2.9725 ≈ 0.0606 > 0.
     This follows from Abramov's formula applied to a G-invariant measure of entropy ≥ log ρ (Λ carries one, by the
     semiconjugacy and the variational principle).

Hence the Lorenz-96 model with N = 5, F = 8 is chaotic in the sense of positive topological entropy. The bound is far
below the Lyapunov exponent λ₁ ≈ 0.477 (a crude lower bound from one horseshoe), but it is strictly positive.

## How the h-sets were found (non-rigorous design: `src/design3.cpp`)

1. **Numerics** (`src/num.cpp`, `src/po.cpp`).
   - Lyapunov spectrum at F = 8: (0.477, 0, −0.530, −1.293, −3.653).
   - Newton search for periodic points of P on Π.
   - The period-2 point p has DP²(p) eigenvalues −8.4659, 0.076 ± 0.074i, −3.8e-6. So there is one unstable
     direction and three stable ones.
2. **Homoclinic orbit.**
   - Scanning a fundamental domain of W^u(p) (`src/scan.cpp`) found a transverse crossing of W^s(p).
   - Bisection gives a homoclinic point q_0 on W^u_loc(p), at u ≈ −1.3e-4 in the eigenframe. Its P²-orbit makes an
     excursion of 5 steps, then returns along W^s(p), with s-distance 3e-2, 3e-3, 1.5e-4, … from p.
3. **Chain of h-sets.**
   - N_0 is a box around p in the eigenframe: u-radius 3e-5, s-radius 6e-5.
   - N_{j+1}, for j = 0..8, is a box around q_j = P^{2j}(q_0). Its frame has two parts:
     - the forward-propagated unstable direction;
     - an orthonormal basis of the backward-propagated stable 3-plane (pulled back from E^s(p) with DP²⁻¹).
     In these frames DP² is nearly block-diagonal, with |A_us| ≤ 2e-10.
   - Radii: u-radius 2e-5 throughout. The s-radius is 3·‖A_ss‖ times the previous one, from 5.7e-5 down to 2e-6.
   - Using a chain of single P² steps, rather than one long map P^20, keeps the stretching per verified step at about
     8–27 instead of 4e9. Rounding and wrapping then stay negligible. The direct P^20 approach failed for exactly
     that reason.

## What is verified rigorously (`src/cover.cpp`)

**h-set charts.** Each h-set is N = {c + E q : q ∈ Π_a [−r_a, r_a]}. Here c is a double vector with c_0 = 2. E is a
double 5×4 matrix whose rows of index 0 are zero, so N ⊂ Π exactly.

Target coordinates are read through the chart y − c = τ v + E q, where v ≈ f(c) is any fixed vector transverse to Π.
- For y ∈ Π this gives τ = 0 and the same q as the parametrisation, so the chart is consistent.
- The inverse of [v | E] is enclosed by interval Gaussian elimination.
- Projecting along the flow direction removes the first-order crossing-time "smear" of CAPD's C0 Poincaré
  enclosures. That smear is what made the projection along e_0 fail.

**Covering N ⇒ M (u = 1)** is certified by two sufficient conditions on the normalised coordinates Q of G(·) in M:
- **(E)** the image of the left face {q_u = −r_u} lies entirely in {Q_u < −1} or entirely in {Q_u > 1}, and the right
  face goes to the opposite side;
- **(A)** every point x ∈ N with |Q_u(Gx)| ≤ 1 has |Q_s(Gx)|_∞ < 1. This is checked on adaptive sub-boxes of q_u:
  - a sub-box is accepted if its image misses |Q_u| ≤ 1, or meets it with all |Q_s| < 1;
  - otherwise it is bisected.

(E) and (A) imply covering in the sense of Gidea–Zgliczyński (JDE 2004, Def. 6). An explicit homotopy:
- for t ∈ [0, ½], h_t = (g_u, (1−2t) g_s);
- for t ∈ [½, 1], h_t = ((2−2t) g_u + (2t−1)·2σ q_u, 0), with σ = ±1 the orientation from (E).

Along this homotopy:
- the faces never enter M, since by (E) and convexity their u-coordinate stays beyond ±1;
- no point hits M⁺ = {|Q_u| ≤ 1, |Q_s| = 1}, by (A) in the first stage and because s = 0 in the second;
- the homotopy ends at the linear map q_u ↦ 2σ q_u, which maps ∂[−1, 1] outside [−1, 1].

Gidea–Zgliczyński Thm 9 then gives orbits, and periodic orbits, for all admissible chains.

**Disjointness.** For each pair, one set is split into 12^4 sub-boxes. Each sub-box is mapped into the other set's
chart in interval arithmetic and shown to miss [−1, 1] in some coordinate. All 45 pairs are certified.

**ODE enclosures** use CAPD `IPoincareMap` with a Taylor method of order 20, adaptive steps, `C0HOTripletonSet`
(Lohner-type) initial sets, and the affine output form A(P^n(X) − c). CAPD also certifies that every crossing of Π is
transversal in the direction ẋ_0 > 0, so G is well defined and continuous on each N_i. The vector field has integer
coefficients only, so the formula string is exact.

**Margins** (from `proof/l96_chain.out`):
- Edge images lie at |Q_u| between 5.6 and 28, against the required 1.
- On the accepted pieces, max |Q_s| ≤ 0.40, against the required 1.
- Return times are enclosed to width ≤ 1e-4.

## Validation on a known case

Rössler (a = b = 0.2, c = 5.7), section {x = 0, ẋ > 0}. The same `cover` binary (same code paths) proves
N_0 ⇒ N_0, N_0 ⇒ N_1, N_1 ⇒ N_0, N_1 ⇒ N_1 for P², with two disjoint boxes of y-width 1.5 and 2.2 and z-width 0.004.
This is a full 2-shift, so h_top(P) ≥ ½ log 2. It reproduces the known Rössler horseshoe (Zgliczyński 1997). See
`proof/rossler.in` and `proof/rossler.out`: ALL VERIFIED, max |Q_s| ≤ 0.28, about 30 s.

## Files

- `proof/l96_chain.in` and `proof/l96_chain.out`: the theorem's input data (exact h-sets) and the certified output.
- `proof/l96_design.log`: the non-rigorous design diagnostics.
- `proof/rossler.in` and `proof/rossler.out`: the validation.
- `proof/reproduce.sh`: reruns everything.
- `src/cover.cpp`: the verifier (rigorous).
- `src/design2.cpp` and `src/design3.cpp`: the homoclinic point and h-set design (non-rigorous).
- `src/num.cpp`, `src/po.cpp`, `src/scan.cpp`: exploration.

## Caveats and possible extensions

- **Trusted base.** The proof trusts CAPD's rigorous Poincaré map and interval arithmetic: double precision with
  directed rounding, compiled with `-frounding-math`. There is no independent re-verification in a second package yet.
- **Entropy bound.** The bound log ρ / 2.97 is weak. Longer chains, several homoclinic excursions, or a 2-shift on
  P^{2k} would raise it.
- **Parameter range.** Covering relations are robust, so rerunning with F as an interval parameter (for example
  F ∈ [8 − ε, 8 + ε]) should extend the result to a parameter range. This has not been done.
