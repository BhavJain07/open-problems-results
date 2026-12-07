# Audit: Nosé–Hoover oscillator at Q = 1 is not ergodic (math and computation)

Auditor: independent adversarial pass, 2026-12-07. Scope: the logic and the computation in `RESULT.md`, `src/nhjet.cpp` and `src/nh_proof.py`. Novelty is out of scope.

## Verdict: CONFIRMED WITH CAVEATS

I could not break the theorem. The chain of logic holds for this flow: elliptic periodic orbit, non-resonance up to order 4, nonzero twist, invariant curves, invariant solid tori of positive μ-measure, so μ is not ergodic.

The rigorous enclosures reproduce from a freshly compiled binary with a fresh cache. Every number was recomputed by separately written code (a Taylor/automatic-differentiation integrator, my own normal form in exactly area-preserving coordinates, and a geometric rotation-number-versus-area measurement), and all of it agrees.

The caveats below are about presentation and trusted components. None of them threatens validity.

---

## 1. Logic

### 1.1 Invariant measure and area form: correct
- With f = (p, −x−ζp, p²−1) and ρ = e^{−(x²+p²+ζ²)/2}: div f = −ζ and ∇ρ·f = ρ(−xp + xp + ζp² − ζp² + ζ) = ρζ. So div(ρf) = 0, and the flow preserves μ (a finite measure with full support).
- The flux form i_f(ρ dx∧dp∧dζ) restricted to {p = 0} is −f_p ρ dx∧dζ = ρ(x,0,ζ)·x dx∧dζ. This is positive on x > 0, and S is transversal there because p' = −x < 0. Every return map of a volume-preserving flow to a transversal section preserves the flux form, so P preserves ω = g dx∧dζ with g = x e^{−(x²+ζ²)/2}. Hence det DP(u*) = g(u*)/g(P u*) = 1 at a fixed point. **Correct.**
- The flow does not preserve a symplectic form, and none is needed. In 2D an area form is a symplectic form, and an exact area-preserving chart exists explicitly:

      X = e^{−ζ²/2}(e^{−x*²/2} − e^{−x²/2}),  Z = ζ,  dX∧dZ = g dx∧dζ.

  This chart is real-analytic and orientation-preserving on x > 0. RESULT.md appeals to "Moser's theorem on volume forms / Darboux". That is fine, but the explicit chart above is simpler and should be quoted.
- Numerical confirmation: in (X, Z) my 3-jet of the map has Jacobian determinant 1 + O(|u|³). Every coefficient of degree ≤ 2 vanishes to about 1e-12. This checks the invariant form and the quadratic and cubic Taylor data at the same time.

### 1.2 Moser twist theorem: applicable
- **Smoothness.** The vector field is polynomial, so the flow is real-analytic. The return time is analytic by the implicit function theorem (transversality), so P is real-analytic near u*. Conjugated by the chart above, it is an analytic, exactly area-preserving map of a planar neighbourhood with an elliptic fixed point.
- **Hypotheses.** The theorem needs |tr| < 2, λ^k ≠ 1 for k = 1..4, and a nonzero first Birkhoff coefficient. All three are verified rigorously (§2). The sub-check θ/2π ∈ (0, 1/2) together with k = 1..4, j = 0..4 covers every case.
- **Which return.** It does not matter whether CAPD's crossing is the *first* return. Every n-th return map also preserves ω, so a fixed point of any return iterate still yields an elliptic periodic orbit to which Moser applies. In any case, my independent integrator finds the same first +→− crossing at the same time.
- **Reversibility.** The system is reversible under R(x,p,ζ) = (x,−p,−ζ), and the orbits are symmetric (ζ* ∈ 0 ± 1e-12, A₀₀ = A₁₁). The proof does not rely on reversibility. It is only a consistency check.

### 1.3 Twist invariance argument: correct, with an incomplete write-up
- A conjugacy from the eigen-coordinates to area-preserving eigen-coordinates has a linear part that commutes with diag(λ, λ̄). With the real structure, that linear part is z ↦ sz. The near-identity remainder cannot change the resonant z²z̄ coefficient, by uniqueness of the order-3 Birkhoff normal form:
  - Quadratic parts of a conjugacy between two maps already in normal form must vanish when λ ≠ 1 and λ³ ≠ 1.
  - Cubic parts drop out of the resonant term because |λ| = 1.

  So q = c/λ is invariant up to the factor |s|² > 0. RESULT.md states only the linear-part half. Add the half-sentence about uniqueness of the normal form.
- Only q ≠ 0 matters for Moser. The sign of the twist also depends on orientation, so the emphasis on the sign is unnecessary.
- **The τ values in the table depend on the coordinates.** The intrinsic quantity is dρ/dA, where A is the ω-area enclosed by the invariant curve. With v = (A₀₁, λ − A₀₀):

      dρ/dA = τ / (8π² g(u*) |A₀₁ sin θ|)

  This gives −2.11453e-3 for γ₁ and −5.7614e-3 for γ₂. Report these alongside τ, or instead of it.

### 1.4 From invariant tori to non-ergodicity: correct
- Moser gives P-invariant analytic curves arbitrarily close to u*. Each bounds a P-invariant disc D of positive ω-area. Its flow saturation is an invariant solid torus: P preserves orientation (det > 0), so the mapping torus of D is a solid torus. By the flow-box theorem it has positive Lebesgue measure, and hence positive μ-measure.
- If D is small, the saturation lies in a thin tube around γ. The complement then contains an open set, which has positive μ-measure because μ has full support. Hence μ is not ergodic.
- One orbit is enough; γ₂ is redundant.

### 1.5 Comparison with Legoll–Luskin–Moeckel (math/0511178)
LLM work with the large-Q averaged system, which is integrable with an elliptic equilibrium at (τ, α) = (1, 0). They apply Moser's invariant curve theorem (Siegel–Moser §32–34) to the section map P_ε. That map preserves the *weighted* area element λ⁰_ε dτ dα, not a symplectic form, and they use this preservation only to get the curve-intersection property. They then conclude: "These tori separate the phase space into invariant 3D regions, showing that the flow is not ergodic."

The Q = 1 argument here has the same structure: a weighted area form on a section, a Moser-type invariant-curve theorem, and tori that separate positive-measure regions. The perturbative small parameter is replaced by a computer-assisted Birkhoff normal form at an isolated elliptic orbit. There is no structural gap relative to LLM; the present argument is if anything more explicit about the measure step. Note also that the intersection-property form of Moser's theorem needs only preservation of a smooth positive area density, so the chart in §1.1 is a convenience, not a necessity.

---

## 2. Computation (rigorous layer)

### 2.1 Code reading
- `nhjet.cpp`: the vector field matches the system (par = 1/Q = 1). The section is p = 0 with direction PlusMinus, which is exactly x > 0. It uses ICnPoincareMap over a CnMultiMatrixRect2Set built from the input box, so the enclosures hold for every point of the box. `computeDP` converts the flow jet into the Poincaré-map jet. Hex floats go in and out with no decimal loss.
- `nh_proof.py`:
  - `run`/`F` parse the bounds exactly. `hull` builds an exact midpoint and inflates the radius. Multi-indices with a p-component are dropped, which is correct because the section has p ≡ 0.
  - The TPS built over Ks = K ∩ U encloses the Taylor coefficients at the unknown u*, because u* ∈ Ks.
  - **Krawczyk.** The operator is the standard form K = u₀ − C f(u₀) + (I − C(DP(U) − I))(U − u₀). f(u₀) comes from a one-ulp box and DP(U) is enclosed over U. Only C is a float, which is legitimate.
  - **Normal form.** λ = tr/2 + i√(1 − tr²/4) relies on det = 1 exactly, which is proved analytically (§1.1). The eigenvector v = (A₀₁, λ − A₀₀) is exact for any matrix with det 1 and trace tr, so the ball computation encloses the true v.
  - The homological denominators are checked to exclude 0. I re-derived the resonant coefficient c = F₃ + DF₂·h₂ at z²z̄ (conjugation by z = w + h₂(w) with Λh₂ − h₂∘Λ = −F₂) and it is correct. The index bookkeeping in the DF₂·h₂ loop is also correct.
  - Including "Re(c/λ) ∋ 0" in the verdict is harmless. It is a consistency check, not a hypothesis.
- **CAPD jet normalisation.** CAPD returns normalised Taylor coefficients (derivative divided by multi-factorial), and the pipeline assumes exactly that. This is confirmed by agreement with my AD jets to 10 digits (§3).

### 2.2 Fresh reproduction
I recompiled `src/nhjet.cpp` (into `audit/nhjet_audit`) and ran the full pipeline with an empty cache (`audit/rerun.py`, `audit/cache_fresh`). The output is bit-for-bit the same as RESULT.md for both orbits: K(U) ⊂ int U, the same enclosures, all hypotheses TRUE. I also checked:
- The det DP enclosures contain 1: 1 ± 7.7e-11 for γ₁ and 1 ± 6.5e-10 for γ₂.
- A larger box (r = 1e-6) still proves γ₁, with τ = −0.036734 ± 3.9e-7.

### 2.3 Margins
| | needed | enclosure |
|---|---|---|
| γ₁ trace | in (−2, 2) | 1.0235199042 ± 8e-11 |
| γ₁ θ/2π, nearest of {0, 1/4, 1/3, 1/2} | ≠ | 0.1644968596 ± 7e-12 (distance 0.085) |
| γ₁ τ | ≠ 0 | −0.03673395 ± 4.9e-9 (ratio about 7×10⁶) |
| γ₂ θ/2π | ≠ 1/4 | 0.2337387246 ± 9e-11 (distance 0.016) |
| γ₂ τ | ≠ 0 | −0.007052 ± 2.5e-7 (ratio about 3×10⁴) |

The margins are enormous. A hidden rounding or implementation slip in the order of ulps could not move any conclusion.

---

## 3. Independent recomputation (separately written code)
The code is `audit/indep.py`, `audit/contain.py` and `audit/geom2.py`. None of it imports anything from `src/` or `three-body-kam/`. It is float64 and non-rigorous, used only as a cross-check.

1. **Taylor/AD integrator** (order 24, h = 0.05; the time coefficients are 3-jets in (δx, δζ)). The section crossing is solved in jet arithmetic, so the return time is itself a jet. Newton gives the fixed point.
   - γ₁: x* = 1.214452649997515, ζ* ≈ 7e-16, period 5.578096104359, det A = 1.000000000000000, θ/2π = 0.16449685963809.
   - γ₂: x* = 2.802672563199698, period 8.019745302713, θ/2π = 0.23373872463908.
   - Changing the step to h = 0.025, N = 30 moves everything by at most 7e-14.
   - **Containment test.** My fixed point, period and all 18 Taylor coefficients (degrees 1–3, both components) lie inside the CAPD enclosures for both orbits.
2. **Own Birkhoff normal form in exact area-preserving coordinates (X, Z)**, using an eigenvector normalised so that the circle |z| = r has area πr². This is explicit polynomial conjugation, not the closed formula used in `nh_proof.py`.
   - γ₁: q = c/λ = 5e-16 − 0.0417392 i, so Re q/|q| = 1e-14, as area preservation demands.
   - γ₂: q = −9e-15 − 0.1137265 i.
   - Intrinsic twist dρ/dA = Im q/(2π²): **−2.1145341e-3 (γ₁)** and **−5.761451e-3 (γ₂)**.
   - The project's τ converted to the same intrinsic quantity gives −2.1145340e-3 and −5.76137e-3 (the latter within its ±2.5e-7 enclosure). **They agree.**
3. **Geometric check** (`geom2.py`, scipy DOP853 at rtol 1e-13; independent of all jet code and of any normal form). For P-orbits starting at x* + d (d = 0.004 to 0.016, 500 returns each), it measures:
   - the rotation number, by a weighted Birkhoff average of angle increments in the linear eigen-coordinates;
   - the ω-area enclosed by the orbit, by the shoelace formula in (X, Z).

   It then fits ρ − θ/2π against A:
   - γ₁: fitted dρ/dA = **−0.002115** (predicted −0.0021145). Pointwise, e.g. A = 9.07e-4 gives ρ − θ/2π = −1.9200e-6 measured against −1.9188e-6 predicted.
   - γ₂: fitted dρ/dA = **−0.005762** (predicted −0.0057614). Pointwise, A = 1.54e-4 gives −8.850e-7 measured against −8.863e-7 predicted.
   - Intercepts are about 1e-13.

   The twist is real, nonzero, and has the claimed magnitude in coordinate-free terms. (A first naive attempt, with angles in non-normalised coordinates and plain averages, showed an endpoint bias of 1e-6 to 1e-4 that swamped the signal. It was discarded and replaced by the version above.)
   - Logs: `audit/geom2_g1.txt`, `audit/geom2_g2.txt`.

---

## 4. Caveats (non-fatal)
1. **Trusted components.** These are not independently verified: CAPD 6.1's C^r Lohner and Poincaré-map code, and its ARM64 rounding control (FPCR via `msr`, compiled by Apple clang with `-frounding-math`; the code path exists in `capdAlg/src/capd/rounding/DoubleRounding.cpp`). Also python-flint/Arb. Given margins of 10⁴ to 10⁷ and full float agreement, the practical risk is negligible. Formally, the proof is as rigorous as CAPD is on this platform.
2. **Packaging.** `nh_proof.py` imports `TPS`, `hull` and `subset_interior` from `three-body-kam/src/kam.py`. A standalone archive must ship that file. The cache key uses the binary's mtime, which is fine but fragile.
3. **Write-up.**
   - Report the intrinsic twist dρ/dA (§1.3), not only the coordinate-dependent τ.
   - Give the explicit area chart (§1.1).
   - Add the normal-form uniqueness half-sentence to the invariance argument.
   - Say "nonzero" rather than stressing the sign.
4. **The repo's cross-check `src/crosscheck.py`** uses |z|² at the initial point as the amplitude. It is cruder than the area-based check in §3.3, which is why γ₂ looked off by a factor of about 2. It is superseded by §3.2–3.3.
5. **Not checked:** the claim in RESULT.md that the CAPD unit tests pass.
