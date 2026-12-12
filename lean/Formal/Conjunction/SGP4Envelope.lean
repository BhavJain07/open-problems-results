/-
A machine-checked radial envelope for near-Earth SGP4, and the resulting sound
apogee/perigee filter.

We transcribe the part of the near-Earth SGP4 propagator (Vallado et al.
reference code, `sgp4` routine) that maps the instantaneous mean quantities to
the TEME position:

  axnl = em cos ω,  aynl = em sin ω + aycof / (am (1 - em²))
  E      : any real  (SGP4's eccentric longitude; Kepler's equation is NOT used)
  ecose  = axnl cos E + aynl sin E,   esine = axnl sin E - aynl cos E
  el2    = axnl² + aynl²,  pl = am (1 - el2),  rl = am (1 - ecose)
  betal  = √(1 - el2),     tmp = esine / (1 + betal)
  sinu   = am/rl (sin E - aynl - axnl tmp),  cosu = am/rl (cos E - axnl + aynl tmp)
  cos2u  = 1 - 2 sinu²
  temp1  = ½ j2 / pl,  temp2 = temp1 / pl
  mrt    = rl (1 - 1.5 temp2 betal con41) + ½ temp1 x1mth2 cos2u
  r_TEME = (RE mrt) · (ux, uy, uz),  (ux,uy,uz) the SGP4 unit vector built from
           sin/cos of su, xnode, xinc.

Because the bounds below hold for EVERY real E, ω, su, xnode, xinc, they do not
depend on the accuracy of the Kepler solver nor on any of SGP4's secular angle
rates; the only time-dependent inputs that matter are `am` and `em`, which enter
through the hypotheses `Amin ≤ am ≤ Amax` and `√el2 ≤ Emax`.
-/
import Mathlib

namespace Conjunction.SGP4

open Real

noncomputable section

/-- SGP4's long-period equinoctial components. -/
def axnl (em ω : ℝ) : ℝ := em * cos ω
def aynl (am em ω aycof : ℝ) : ℝ := em * sin ω + aycof / (am * (1 - em ^ 2))

def el2 (A B : ℝ) : ℝ := A ^ 2 + B ^ 2
def ecose (A B E : ℝ) : ℝ := A * cos E + B * sin E
def esine (A B E : ℝ) : ℝ := A * sin E - B * cos E
def betal (A B : ℝ) : ℝ := √(1 - el2 A B)
def pl (am A B : ℝ) : ℝ := am * (1 - el2 A B)
def rl (am A B E : ℝ) : ℝ := am * (1 - ecose A B E)
def tmp (A B E : ℝ) : ℝ := esine A B E / (1 + betal A B)
def sinu (am A B E : ℝ) : ℝ := am / rl am A B E * (sin E - B - A * tmp A B E)
def cosu (am A B E : ℝ) : ℝ := am / rl am A B E * (cos E - A + B * tmp A B E)
def cos2u (am A B E : ℝ) : ℝ := 1 - 2 * sinu am A B E ^ 2

/-- SGP4's radius (Earth radii), exactly as in the reference code. -/
def mrt (j2 con41 x1mth2 am A B E : ℝ) : ℝ :=
  let temp := 1 / pl am A B
  let temp1 := 0.5 * j2 * temp
  let temp2 := temp1 * temp
  rl am A B E * (1 - 1.5 * temp2 * betal A B * con41) + 0.5 * temp1 * x1mth2 * cos2u am A B E

/-- The short-period radial coefficient `k = 1.5 temp2 betal con41`. -/
def kcoef (j2 con41 am A B : ℝ) : ℝ := 0.75 * j2 * con41 * betal A B / pl am A B ^ 2
/-- The short-period amplitude `s = ½ temp1 x1mth2`. -/
def scoef (j2 x1mth2 am A B : ℝ) : ℝ := 0.25 * j2 * x1mth2 / pl am A B

lemma mrt_eq (j2 con41 x1mth2 am A B E : ℝ) (hpl : pl am A B ≠ 0) :
    mrt j2 con41 x1mth2 am A B E =
      rl am A B E * (1 - kcoef j2 con41 am A B) + scoef j2 x1mth2 am A B * cos2u am A B E := by
  unfold mrt kcoef scoef
  field_simp
  ring

/-- `ecose² + esine² = el2` (for any `E`). -/
lemma ecose_sq_add (A B E : ℝ) : ecose A B E ^ 2 + esine A B E ^ 2 = el2 A B := by
  unfold ecose esine el2
  linear_combination (A ^ 2 + B ^ 2) * sin_sq_add_cos_sq E

lemma abs_ecose_le (A B E : ℝ) : |ecose A B E| ≤ √(el2 A B) := by
  apply Real.abs_le_sqrt
  nlinarith [ecose_sq_add A B E, sq_nonneg (esine A B E)]

/-- The pair `(sinu, cosu)` produced by SGP4 is a unit vector, for every `E`
(this is what makes `|cos2u| ≤ 1`). -/
lemma sinu_sq_add_cosu_sq (am A B E : ℝ) (ham : am ≠ 0) (hel : el2 A B < 1) :
    sinu am A B E ^ 2 + cosu am A B E ^ 2 = 1 := by
  have hb0 : 0 ≤ betal A B := Real.sqrt_nonneg _
  have hb2 : betal A B ^ 2 = 1 - el2 A B := Real.sq_sqrt (by linarith)
  have h1b : 1 + betal A B ≠ 0 := by linarith
  have hec : ecose A B E < 1 := by
    have := abs_ecose_le A B E
    have : √(el2 A B) < 1 := by
      rw [show (1 : ℝ) = √1 by simp]
      exact Real.sqrt_lt_sqrt (by unfold el2; positivity) hel
    linarith [le_abs_self (ecose A B E)]
  have hrl : rl am A B E ≠ 0 := by unfold rl; exact mul_ne_zero ham (by linarith)
  have htmp : tmp A B E * (1 + betal A B) = esine A B E := by
    unfold tmp; field_simp
  have key : (sin E - B - A * tmp A B E) ^ 2 + (cos E - A + B * tmp A B E) ^ 2
      = (1 - ecose A B E) ^ 2 := by
    have hcs := sin_sq_add_cos_sq E
    unfold el2 at hb2
    unfold esine at htmp
    unfold ecose
    linear_combination (1 - (A ^ 2 + B ^ 2)) * hcs + (tmp A B E) ^ 2 * hb2
      - (2 * tmp A B E * betal A B + (A * sin E - B * cos E) - tmp A B E * (1 + betal A B)) * htmp
  unfold sinu cosu
  rw [mul_pow, mul_pow, ← mul_add, key]
  unfold rl
  field_simp

lemma abs_cos2u_le (am A B E : ℝ) (ham : am ≠ 0) (hel : el2 A B < 1) :
    |cos2u am A B E| ≤ 1 := by
  have h := sinu_sq_add_cosu_sq am A B E ham hel
  unfold cos2u
  rw [abs_le]
  constructor <;> nlinarith [sq_nonneg (sinu am A B E), sq_nonneg (cosu am A B E)]

/-- Pointwise envelope: for every `E`,
`am(1-el)(1-k) - s ≤ mrt ≤ am(1+el)(1-k) + s`, `el = √el2`. -/
theorem mrt_pointwise (j2 con41 x1mth2 am A B E : ℝ) (ham : 0 < am) (hel : el2 A B < 1)
    (hj2 : 0 ≤ j2) (hx : 0 ≤ x1mth2) (hk : kcoef j2 con41 am A B ≤ 1) :
    am * (1 - √(el2 A B)) * (1 - kcoef j2 con41 am A B) - scoef j2 x1mth2 am A B
      ≤ mrt j2 con41 x1mth2 am A B E ∧
    mrt j2 con41 x1mth2 am A B E
      ≤ am * (1 + √(el2 A B)) * (1 - kcoef j2 con41 am A B) + scoef j2 x1mth2 am A B := by
  have hpl : 0 < pl am A B := by unfold pl; exact mul_pos ham (by linarith)
  rw [mrt_eq _ _ _ _ _ _ _ hpl.ne']
  have hs : 0 ≤ scoef j2 x1mth2 am A B := by unfold scoef; positivity
  have hc := abs_le.mp (abs_cos2u_le am A B E ham.ne' hel)
  have he := abs_le.mp (abs_ecose_le A B E)
  have hrl1 : am * (1 - √(el2 A B)) ≤ rl am A B E := by
    unfold rl; nlinarith
  have hrl2 : rl am A B E ≤ am * (1 + √(el2 A B)) := by
    unfold rl; nlinarith
  have h1k : 0 ≤ 1 - kcoef j2 con41 am A B := by linarith
  constructor
  · nlinarith [mul_le_mul_of_nonneg_right hrl1 h1k, mul_le_mul_of_nonneg_left hc.1 hs]
  · nlinarith [mul_le_mul_of_nonneg_right hrl2 h1k, mul_le_mul_of_nonneg_left hc.2 hs]

/-- Bounds on `k` and `s` from bounds on `am` and `el`. -/
lemma pl_bounds {am A B Amin Amax Emax : ℝ} (h0 : 0 < Amin) (h1 : Amin ≤ am) (h2 : am ≤ Amax)
    (hE : √(el2 A B) ≤ Emax) (hE1 : Emax < 1) :
    Amin * (1 - Emax ^ 2) ≤ pl am A B ∧ pl am A B ≤ Amax := by
  have hel0 : 0 ≤ el2 A B := by unfold el2; positivity
  have hsq : el2 A B ≤ Emax ^ 2 := by
    have := Real.sq_sqrt hel0
    have h0' : 0 ≤ √(el2 A B) := Real.sqrt_nonneg _
    nlinarith
  have hE0 : 0 ≤ Emax := le_trans (Real.sqrt_nonneg _) hE
  unfold pl
  constructor
  · have : 0 ≤ 1 - Emax ^ 2 := by nlinarith
    nlinarith [mul_le_mul h1 (by linarith : 1 - Emax ^ 2 ≤ 1 - el2 A B) this (by linarith)]
  · nlinarith

lemma betal_bounds {A B Emax : ℝ} (hE : √(el2 A B) ≤ Emax) (hE1 : Emax < 1) :
    √(1 - Emax ^ 2) ≤ betal A B ∧ betal A B ≤ 1 := by
  have hel0 : 0 ≤ el2 A B := by unfold el2; positivity
  have hsq : el2 A B ≤ Emax ^ 2 := by
    have := Real.sq_sqrt hel0
    have h0' : 0 ≤ √(el2 A B) := Real.sqrt_nonneg _
    nlinarith
  unfold betal
  constructor
  · exact Real.sqrt_le_sqrt (by linarith)
  · calc √(1 - el2 A B) ≤ √1 := Real.sqrt_le_sqrt (by linarith)
      _ = 1 := Real.sqrt_one

/-- Closed-form radial envelope of near-Earth SGP4 at one instant, valid for every
value of the angles.  `plmin = Amin (1 - Emax²)`, `βmin = √(1 - Emax²)`. -/
theorem mrt_envelope {j2 con41 x1mth2 am A B E Amin Amax Emax : ℝ}
    (hj2 : 0 ≤ j2) (hx : 0 ≤ x1mth2) (h0 : 0 < Amin) (h1 : Amin ≤ am) (h2 : am ≤ Amax)
    (hE : √(el2 A B) ≤ Emax) (hE1 : Emax < 1)
    (hkU : 0.75 * j2 * |con41| / (Amin * (1 - Emax ^ 2)) ^ 2 ≤ 1) :
    let plmin := Amin * (1 - Emax ^ 2)
    let βmin := √(1 - Emax ^ 2)
    let S := 0.25 * j2 * x1mth2 / plmin
    let kU := if 0 ≤ con41 then 0.75 * j2 * con41 / plmin ^ 2
              else 0.75 * j2 * con41 * βmin / Amax ^ 2
    let kL := if 0 ≤ con41 then 0.75 * j2 * con41 * βmin / Amax ^ 2
              else 0.75 * j2 * con41 / plmin ^ 2
    Amin * (1 - Emax) * (1 - kU) - S ≤ mrt j2 con41 x1mth2 am A B E ∧
    mrt j2 con41 x1mth2 am A B E ≤ Amax * (1 + Emax) * (1 - kL) + S := by
  intro plmin βmin S kU kL
  have ham : 0 < am := lt_of_lt_of_le h0 h1
  have hel0 : 0 ≤ el2 A B := by unfold el2; positivity
  have hsq0 : 0 ≤ √(el2 A B) := Real.sqrt_nonneg _
  have hel : el2 A B < 1 := by
    have := Real.sq_sqrt hel0; nlinarith
  obtain ⟨hpl1, hpl2⟩ := pl_bounds h0 h1 h2 hE hE1
  obtain ⟨hb1, hb2⟩ := betal_bounds hE hE1
  have hE0 : 0 ≤ Emax := le_trans hsq0 hE
  have hplmin : 0 < plmin := mul_pos h0 (by nlinarith)
  have hpl : 0 < pl am A B := lt_of_lt_of_le hplmin hpl1
  have hbmin0 : 0 ≤ βmin := Real.sqrt_nonneg _
  have hAmax : 0 < Amax := lt_of_lt_of_le ham h2
  -- s ≤ S
  have hS : scoef j2 x1mth2 am A B ≤ S := by
    unfold scoef
    exact div_le_div_of_nonneg_left (by positivity) hplmin hpl1
  -- k bounds
  have hpl2' : pl am A B ^ 2 ≤ Amax ^ 2 := pow_le_pow_left₀ hpl.le hpl2 2
  have hpl1' : plmin ^ 2 ≤ pl am A B ^ 2 := pow_le_pow_left₀ hplmin.le hpl1 2
  have hk : kL ≤ kcoef j2 con41 am A B ∧ kcoef j2 con41 am A B ≤ kU := by
    unfold kcoef
    by_cases hc : 0 ≤ con41
    · simp only [kL, kU, ite_cond_eq_true _ _ (eq_true hc)]
      constructor
      · -- 0.75 j2 con41 βmin / Amax² ≤ 0.75 j2 con41 betal / pl²
        have hn : 0 ≤ 0.75 * j2 * con41 := mul_nonneg (by positivity) hc
        exact div_le_div₀ (mul_nonneg hn (Real.sqrt_nonneg _))
          (mul_le_mul_of_nonneg_left hb1 hn) (by positivity) hpl2'
      · calc 0.75 * j2 * con41 * betal A B / pl am A B ^ 2
            ≤ 0.75 * j2 * con41 * 1 / pl am A B ^ 2 := by gcongr
          _ ≤ 0.75 * j2 * con41 / plmin ^ 2 := by
            rw [mul_one]; exact div_le_div_of_nonneg_left (by positivity) (by positivity) hpl1'
    · push Not at hc
      simp only [kL, kU, ite_cond_eq_false _ _ (eq_false (not_le.mpr hc))]
      have hn : 0 ≤ 0.75 * j2 * (-con41) := by nlinarith
      constructor
      · -- con41 < 0 : k ≥ 0.75 j2 con41 / plmin²
        have : 0.75 * j2 * (-con41) * betal A B / pl am A B ^ 2
            ≤ 0.75 * j2 * (-con41) / plmin ^ 2 := by
          calc 0.75 * j2 * (-con41) * betal A B / pl am A B ^ 2
              ≤ 0.75 * j2 * (-con41) * 1 / pl am A B ^ 2 := by gcongr
            _ ≤ 0.75 * j2 * (-con41) / plmin ^ 2 := by
              rw [mul_one]; exact div_le_div_of_nonneg_left hn (by positivity) hpl1'
        have e1 : 0.75 * j2 * (-con41) * betal A B / pl am A B ^ 2
            = -(0.75 * j2 * con41 * betal A B / pl am A B ^ 2) := by ring
        have e2 : 0.75 * j2 * (-con41) / plmin ^ 2 = -(0.75 * j2 * con41 / plmin ^ 2) := by ring
        linarith
      · have : 0.75 * j2 * (-con41) * βmin / Amax ^ 2
            ≤ 0.75 * j2 * (-con41) * betal A B / pl am A B ^ 2 :=
          div_le_div₀ (mul_nonneg hn (Real.sqrt_nonneg _))
            (mul_le_mul_of_nonneg_left hb1 hn) (by positivity) hpl2'
        have e1 : 0.75 * j2 * (-con41) * betal A B / pl am A B ^ 2
            = -(0.75 * j2 * con41 * betal A B / pl am A B ^ 2) := by ring
        have e2 : 0.75 * j2 * (-con41) * βmin / Amax ^ 2
            = -(0.75 * j2 * con41 * βmin / Amax ^ 2) := by ring
        linarith
  -- kU ≤ 1
  have hkU1 : kU ≤ 1 := by
    refine le_trans ?_ hkU
    by_cases hc : 0 ≤ con41
    · simp only [kU, ite_cond_eq_true _ _ (eq_true hc), abs_of_nonneg hc]; rfl
    · push Not at hc
      simp only [kU, ite_cond_eq_false _ _ (eq_false (not_le.mpr hc))]
      have : 0.75 * j2 * con41 * βmin / Amax ^ 2 ≤ 0 :=
        div_nonpos_of_nonpos_of_nonneg (by
          have := mul_nonpos_of_nonneg_of_nonpos (by positivity : (0:ℝ) ≤ 0.75 * j2) hc.le
          exact mul_nonpos_of_nonpos_of_nonneg this hbmin0) (by positivity)
      exact le_trans this (by positivity)
  obtain ⟨hlo, hhi⟩ := mrt_pointwise j2 con41 x1mth2 am A B E ham hel hj2 hx
    (le_trans hk.2 hkU1)
  have hk1 : 0 ≤ 1 - kcoef j2 con41 am A B := by linarith [hk.2]
  constructor
  · have a1 : Amin * (1 - Emax) ≤ am * (1 - √(el2 A B)) :=
      mul_le_mul h1 (by linarith) (by linarith) ham.le
    have a2 : 0 ≤ Amin * (1 - Emax) := mul_nonneg h0.le (by linarith)
    have := mul_le_mul a1 (by linarith [hk.2] : 1 - kU ≤ 1 - kcoef j2 con41 am A B)
      (by linarith) (by nlinarith)
    linarith
  · have a1 : am * (1 + √(el2 A B)) ≤ Amax * (1 + Emax) :=
      mul_le_mul h2 (by linarith) (by linarith) hAmax.le
    have := mul_le_mul a1 (by linarith [hk.1] : 1 - kcoef j2 con41 am A B ≤ 1 - kL)
      hk1 (by positivity)
    linarith

/-- `el ≤ em + |aycof| / (am (1 - em²))`: the J3 long-period term can raise the
eccentricity by at most the size of SGP4's `aycof` correction. -/
lemma el_le (am em ω aycof : ℝ) (hem : 0 ≤ em) :
    √(el2 (axnl em ω) (aynl am em ω aycof)) ≤ em + |aycof / (am * (1 - em ^ 2))| := by
  set y := aycof / (am * (1 - em ^ 2))
  have hy : 0 ≤ |y| := abs_nonneg y
  apply Real.sqrt_le_iff.mpr
  refine ⟨by positivity, ?_⟩
  unfold el2 axnl aynl
  have hcs := sin_sq_add_cos_sq ω
  have h1 : em * sin ω * y ≤ em * |y| := by
    have : sin ω * y ≤ |y| := by
      calc sin ω * y ≤ |sin ω * y| := le_abs_self _
        _ = |sin ω| * |y| := abs_mul _ _
        _ ≤ 1 * |y| := by gcongr; exact abs_sin_le_one ω
        _ = |y| := one_mul _
    nlinarith
  nlinarith [sq_abs y]

/-! ## The SGP4 unit vector and the position norm -/

/-- SGP4's position direction (`ux, uy, uz` of the reference code). -/
def unitVec (su xnode xinc : ℝ) : EuclideanSpace ℝ (Fin 3) :=
  !₂[-sin xnode * cos xinc * sin su + cos xnode * cos su,
     cos xnode * cos xinc * sin su + sin xnode * cos su,
     sin xinc * sin su]

lemma norm_unitVec (su xnode xinc : ℝ) : ‖unitVec su xnode xinc‖ = 1 := by
  rw [EuclideanSpace.norm_eq, Fin.sum_univ_three]
  simp only [unitVec, Real.norm_eq_abs, sq_abs]
  simp
  have h1 := sin_sq_add_cos_sq su
  have h2 := sin_sq_add_cos_sq xnode
  have h3 := sin_sq_add_cos_sq xinc
  rw [show (-(sin xnode * cos xinc * sin su) + cos xnode * cos su) ^ 2 +
      (cos xnode * cos xinc * sin su + sin xnode * cos su) ^ 2 + (sin xinc * sin su) ^ 2 = 1 by
    linear_combination (cos xinc ^ 2 * sin su ^ 2 + cos su ^ 2) * h2 + sin su ^ 2 * h3 + h1]

/-- SGP4's TEME position `(RE·mrt)·u`. -/
def position (RE j2 con41 x1mth2 am A B E su xnode xinc : ℝ) : EuclideanSpace ℝ (Fin 3) :=
  (RE * mrt j2 con41 x1mth2 am A B E) • unitVec su xnode xinc

/-- **SGP4 radial envelope.**  Under the hypotheses of `mrt_envelope` (bounds on
`am` and on the eccentricity), the norm of the SGP4 position lies in
`[RE·rmin, RE·rmax]`, whatever the values of all angles. -/
theorem position_norm_envelope {RE j2 con41 x1mth2 am A B E su xnode xinc rmin rmax : ℝ}
    (hRE : 0 < RE) (hmin : 0 ≤ rmin)
    (hlo : rmin ≤ mrt j2 con41 x1mth2 am A B E) (hhi : mrt j2 con41 x1mth2 am A B E ≤ rmax) :
    RE * rmin ≤ ‖position RE j2 con41 x1mth2 am A B E su xnode xinc‖ ∧
    ‖position RE j2 con41 x1mth2 am A B E su xnode xinc‖ ≤ RE * rmax := by
  unfold position
  rw [norm_smul, norm_unitVec, mul_one, Real.norm_eq_abs,
    abs_of_nonneg (mul_nonneg hRE.le (le_trans hmin hlo))]
  exact ⟨mul_le_mul_of_nonneg_left hlo hRE.le, mul_le_mul_of_nonneg_left hhi hRE.le⟩

end

end Conjunction.SGP4
