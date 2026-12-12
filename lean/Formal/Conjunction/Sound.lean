/-
A provably sound apogee/perigee filter for near-Earth SGP4.

Combining the SGP4 radial envelope (`SGP4Envelope.lean`) with the padded
apogee/perigee lemma (`Apsides.lean`): if the SGP4 radial envelopes of two
objects over a window are separated by more than `D`, the SGP4 positions of the
two objects stay more than `D` apart at every time of the window.  No pad is
needed beyond the envelope itself.
-/
import Formal.Conjunction.Apsides
import Formal.Conjunction.SGP4Envelope

namespace Conjunction.SGP4

open Real

noncomputable section

/-- Closed-form lower end of the SGP4 radial envelope (Earth radii). -/
def envLo (j2 con41 x1mth2 Amin Amax Emax : ℝ) : ℝ :=
  let plmin := Amin * (1 - Emax ^ 2)
  let βmin := √(1 - Emax ^ 2)
  let S := 0.25 * j2 * x1mth2 / plmin
  let kU := if 0 ≤ con41 then 0.75 * j2 * con41 / plmin ^ 2
            else 0.75 * j2 * con41 * βmin / Amax ^ 2
  Amin * (1 - Emax) * (1 - kU) - S

/-- Closed-form upper end of the SGP4 radial envelope (Earth radii). -/
def envHi (j2 con41 x1mth2 Amin Amax Emax : ℝ) : ℝ :=
  let plmin := Amin * (1 - Emax ^ 2)
  let βmin := √(1 - Emax ^ 2)
  let S := 0.25 * j2 * x1mth2 / plmin
  let kL := if 0 ≤ con41 then 0.75 * j2 * con41 * βmin / Amax ^ 2
            else 0.75 * j2 * con41 / plmin ^ 2
  Amax * (1 + Emax) * (1 - kL) + S

/-- Per-object data of the envelope: SGP4 constants and window bounds on the
mean semi-major axis and on the eccentricity. -/
structure EnvData where
  j2 : ℝ
  con41 : ℝ
  x1mth2 : ℝ
  Amin : ℝ
  Amax : ℝ
  Emax : ℝ
  hj2 : 0 ≤ j2
  hx : 0 ≤ x1mth2
  hA : 0 < Amin
  hE : Emax < 1
  hk : 0.75 * j2 * |con41| / (Amin * (1 - Emax ^ 2)) ^ 2 ≤ 1

/-- A trajectory is *SGP4-generated with data `d` on `T`* when at each time of
`T` it equals SGP4's position formula for some instantaneous mean semi-major
axis `am ∈ [Amin, Amax]`, long-period eccentricity components `(A, B)` with
`√(A²+B²) ≤ Emax`, and arbitrary angles `E, su, xnode, xinc`. -/
def SGP4Generated (RE : ℝ) (d : EnvData) (T : Set ℝ) (p : ℝ → EuclideanSpace ℝ (Fin 3)) : Prop :=
  ∀ t ∈ T, ∃ am A B E su xnode xinc : ℝ,
    d.Amin ≤ am ∧ am ≤ d.Amax ∧ √(el2 A B) ≤ d.Emax ∧
    p t = position RE d.j2 d.con41 d.x1mth2 am A B E su xnode xinc

theorem norm_bounds {RE : ℝ} (hRE : 0 < RE) {d : EnvData} {T : Set ℝ}
    {p : ℝ → EuclideanSpace ℝ (Fin 3)} (hp : SGP4Generated RE d T p)
    (hlo0 : 0 ≤ envLo d.j2 d.con41 d.x1mth2 d.Amin d.Amax d.Emax) :
    ∀ t ∈ T, RE * envLo d.j2 d.con41 d.x1mth2 d.Amin d.Amax d.Emax ≤ ‖p t‖ ∧
      ‖p t‖ ≤ RE * envHi d.j2 d.con41 d.x1mth2 d.Amin d.Amax d.Emax := by
  intro t ht
  obtain ⟨am, A, B, E, su, xnode, xinc, h1, h2, h3, hpt⟩ := hp t ht
  have env := mrt_envelope (E := E) d.hj2 d.hx d.hA h1 h2 h3 d.hE d.hk
  rw [hpt]
  exact position_norm_envelope hRE hlo0 env.1 env.2

/-- **Sound SGP4 apogee/perigee filter.**  If object 2's envelope lies above
object 1's envelope by more than `D`, the objects never come within `D` on `T`. -/
theorem sgp4_apsides_sound {RE D : ℝ} (hRE : 0 < RE) {d₁ d₂ : EnvData} {T : Set ℝ}
    {p₁ p₂ : ℝ → EuclideanSpace ℝ (Fin 3)}
    (h₁ : SGP4Generated RE d₁ T p₁) (h₂ : SGP4Generated RE d₂ T p₂)
    (hlo₁ : 0 ≤ envLo d₁.j2 d₁.con41 d₁.x1mth2 d₁.Amin d₁.Amax d₁.Emax)
    (hlo₂ : 0 ≤ envLo d₂.j2 d₂.con41 d₂.x1mth2 d₂.Amin d₂.Amax d₂.Emax)
    (hgap : D < RE * envLo d₂.j2 d₂.con41 d₂.x1mth2 d₂.Amin d₂.Amax d₂.Emax
               - RE * envHi d₁.j2 d₁.con41 d₁.x1mth2 d₁.Amin d₁.Amax d₁.Emax) :
    ∀ t ∈ T, D < ‖p₁ t - p₂ t‖ :=
  Conjunction.apsides_sound_one (δ₁ := 0) (δ₂ := 0)
    (fun t ht => by simpa using (norm_bounds hRE h₁ hlo₁ t ht).2)
    (fun t ht => by simpa using (norm_bounds hRE h₂ hlo₂ t ht).1)
    (by linarith)

end

end Conjunction.SGP4
