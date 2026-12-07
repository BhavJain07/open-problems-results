# The Nosé–Hoover oscillator at Q = 1 is not ergodic: a computer-assisted proof

Status: **proved (computer-assisted), not yet independently audited.** Date: 2026-12-06.

## Theorem
Consider the Nosé–Hoover thermostatted harmonic oscillator at Q = 1:

    x' = p,   p' = -x - ζ p,   ζ' = p² - 1.

The flow preserves the Gibbs measure dμ = exp(-(x² + p² + ζ²)/2) dx dp dζ, since div(ρ f) = 0. The flow is **not ergodic** with respect to μ.

More precisely, the flow has two KAM-stable (Moser-twist) elliptic periodic orbits:

| Orbit | Point on S = {p = 0, x > 0} | Period | Rotation number θ/2π | Twist τ = Im(c/λ) |
|---|---|---|---|---|
| γ₁ | x* ∈ 1.21445265000 ± 3.2e-12, ζ* ∈ 0 ± 1.3e-12 | ∈ 5.5780961 ± 6.7e-8 | ∈ 0.16449685964 ± 6.9e-12 | ∈ −0.03673395 ± 4.9e-9 |
| γ₂ | x* ∈ 2.80267256320 ± 2.1e-12, ζ* ∈ 0 ± 6.0e-12 | ∈ 8.019745 ± 4.7e-7 | ∈ 0.2337387246 ± 9.3e-11 | ∈ −0.007052 ± 2.6e-7 |

Each orbit is surrounded by invariant 2-tori that bound invariant solid tori. Each solid torus has positive μ-measure. Its complement also has positive measure, since the invariant tori lie in a small neighbourhood of the orbit and μ has full support. So neither the solid torus nor its complement is a null set, and μ is not ergodic.

This answers, at the classical value Q = 1 used by Hoover (1985), the question that Legoll, Luskin and Moeckel (ARMA 184, 2007; arXiv math/0511178) settled only for large Q.

## Method
1. **Return map.** S = {p = 0, x > 0} is crossed transversally, since p' = −x < 0 there. Let P(x, ζ) be the first-return map.
2. **Invariant area form.** P preserves the smooth positive area form ω = ρ(x, 0, ζ)·x dx∧dζ, which is the flux form of ρ f through S. At a fixed point u*, the identity det DP(u*)·g(P(u*)) = g(u*) with g = ρx gives **det DP(u*) = 1 exactly**.
3. **Enclosures (CAPD 6.1, C^r Lohner algorithm, interval arithmetic).** `src/nhjet.cpp` encloses P and all of its Taylor coefficients up to order 3 over a box. It uses `ICnPoincareMap` followed by `computeDP`, which converts the flow jet into the Poincaré-map jet.
4. **Existence.** The Krawczyk operator on P(u) − u over the box U = u₀ ± 1e-7 satisfies K(U) ⊂ int U. So there is a unique fixed point in U.
5. **Ellipticity.** The trace is enclosed in (−2, 2) and det = 1, so the eigenvalues are λ = e^{±iθ}. The enclosure of θ/2π avoids 0, 1/4, 1/3 and 1/2 (for γ₁ the distance to 1/4 is 0.085; for γ₂ it is 0.016). So λ^k ≠ 1 for k = 1, …, 4.
6. **Birkhoff normal form, to order 3, in complex eigen-coordinates.** The coordinate change is x − x* = z v + z̄ v̄ with v = (A₀₁, λ − A₀₀). That v is an exact eigenvector of the true DP(u*) because det = 1. The quadratic terms are removed by h₂ = F₂/(λ^m − λ_j). The resonant cubic coefficient is c = [F₃ + DF₂·h₂] at z²z̄, and the normal form reads z ↦ λz(1 + (c/λ)|z|²) + O(4).
   - **Why the twist sign is meaningful in these coordinates.** They are not area-preserving coordinates. But any smooth conjugacy to an area-preserving normal form has a linear part that commutes with diag(λ, λ̄), i.e. z ↦ sz. So c/λ changes only by the positive factor |s|², and the sign of Im(c/λ) is an invariant.
   - **Consistency check.** Re(c/λ) must vanish, and its enclosure does contain 0 (±4e-9 for γ₁, ±1.6e-7 for γ₂).
7. **Conclusion.** The Moser twist theorem (elliptic fixed point, real-analytic area-preserving map, non-resonant to order 4, nonzero first Birkhoff coefficient) gives invariant curves around u* arbitrarily close to it. The map is area-preserving after a real-analytic change of coordinates (Moser's theorem on volume forms, i.e. Darboux in 2D).

## Error control and what is computer-checked
- **CAPD layer.** Every enclosure from the ODE comes from CAPD's interval Taylor/Lohner integrator with outward rounding. On Apple Silicon this uses NATIVE intervals, i.e. FPCR rounding-mode switching. Sanity checks: CAPD's interval unit test passes, apart from one over-strict parse test whose bound was rounded *outward*; a manual check that the sum of 10⁶ copies of [0.1] brackets 100000; and the toy C^1 test `work/lin.cpp` in three-body-kam.
- **Python layer.** CAPD hex-float bounds are read exactly into Arb balls (python-flint 0.9, 160-bit). All later arithmetic (Krawczyk, trace, angle, eigenvector, normal form) is ball arithmetic.
- **Floating point that does not affect validity.** Floats are used only for the centre u₀ and the Krawczyk preconditioner.
- **Runtime.** About 2 s per orbit (`python src/nh_proof.py`).
- **Independent non-rigorous cross-check.** `src/crosscheck.py` measures the rotation number of orbits of P near u* with scipy DOP853 and compares it with θ/2π + τ|z|²/2π; results are in `work/crosscheck.txt`.
  - **γ₁:** the measured shifts ρ − θ/2π are −0.88e-6, −3.26e-6 and −12.5e-6 at |z|² = 1.3e-4, 5.1e-4 and 2.1e-3. The predicted shifts are −0.75e-6, −3.0e-6 and −12.0e-6. They agree to the expected O(|z|⁴).
  - **γ₂:** the measured shifts are −1.1e-6, −2.9e-6 and −8.1e-6, against predicted −0.35e-6, −1.4e-6 and −5.6e-6. The sign and order agree, but the higher-order terms are larger, consistent with θ/2π being near 1/4.
- **What is not computer-checked.** The analytic facts are taken from the literature, namely the Moser twist theorem, the invariance of the twist sign, and the measure argument. Points 2 and 6 above are proved by hand in this note.

## Reproduce
```
cd open-problems/nose-hoover/src
clang++ nhjet.cpp $(../../three-body-kam/ext/capd-src/build/bin/capd-config --cflags --libs) -o nhjet
../../three-body-kam/ext/.venv/bin/python nh_proof.py        # orbit γ1
../../three-body-kam/ext/.venv/bin/python -c "from nh_proof import *; report('γ2',[2.80267256,0.0],1e-7)"
```

## Novelty
The NICHE_PHYSICS scout (2026-12-06) found no rigorous Q = 1 result. The only rigorous non-ergodicity proofs are perturbative and cover large Q: Legoll–Luskin–Moeckel 2007/2009 and arXiv 2409.16624.

**Re-check before any outward claim.** Do one more arXiv and GitHub search for "Nosé–Hoover" together with "computer-assisted" or "KAM" before claiming this anywhere.

**Optional next steps.** A Q-scan to map the rigorously non-ergodic region. A horseshoe in the chaotic sea, which would give positive topological entropy.
