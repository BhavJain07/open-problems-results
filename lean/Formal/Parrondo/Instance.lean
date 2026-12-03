/-
Parrondo atlas, target (c): the concrete instance ε = 1/200 (Velleman–Wagon's setting).

Harmer–Abbott capital-dependent games, M = 3, house edge ε = 1/200:
  game A wins w.p. a = 1/2 - ε from every capital;
  game B wins w.p. p₁ = 1/10 - ε if capital ≡ 0 (mod 3), w.p. p₂ = 3/4 - ε otherwise.
Main results (exact rationals, no floating point):
* `openLoop_upper` : for every open-loop game sequence `s`, every initial capital `x₀` and every
  horizon `T`, `E[X_T - X_0] ≤ T g* + 1`.
* `ababb_lower`    : the periodic sequence ABABB… satisfies `E[X_T - X_0] ≥ T g* - 1`.
* `ababb_optimal`  : the paper's theorem at ε = 1/200 (both parts, plus the long-run limits).
Here `g* = 779810053265279380514829/11951648050262561194762300 ≈ 0.0652470730`.
The certificate data are copied verbatim from `research/certs/openloop.json`.
-/
import Formal.Parrondo.Reduction

open Finset Matrix Filter Topology

namespace Parrondo.Eps200

/-- The two Parrondo games. -/
inductive Game
  | A
  | B
  deriving DecidableEq

open Game

instance : Fintype Game := ⟨⟨{A, B}, by decide⟩, fun x => by cases x <;> decide⟩

/-- House edge. -/
def ε : ℚ := 1 / 200

/-- Win probability of each game as a function of capital mod 3. -/
def W : Game → ZMod 3 → ℚ
  | A => fun _ => 1 / 2 - ε
  | B => fun i => if i = 0 then 1 / 10 - ε else 3 / 4 - ε

/-- The ABABB word. -/
def word : Fin 5 → Game := ![A, B, A, B, B]

/-- Phase `t mod 5`. -/
def phase (t : ℕ) : Fin 5 := ⟨t % 5, Nat.mod_lt _ (by norm_num)⟩

/-- The open-loop sequence ABABBABABB… -/
def ababb (t : ℕ) : Game := word (phase t)

def gStar : ℚ := (779810053265279380514829 / 11951648050262561194762300 : ℚ)

/-- The 7 certificate vectors `c_0, …, c_6` (indexed by residue `0,1,2` of capital mod 3).
`c_0..c_4` are the relative values of the five phases of ABABB; `c_5` = "A, then ABABB from
phase 4", `c_6` = "BA, then ABABB from phase 4". -/
def Ccert : Fin 7 → ZMod 3 → ℚ :=
  ![![(0 : ℚ), (-80565364845737424372460 / 119516480502625611947623 : ℚ), (-71232280676269425551540 / 119516480502625611947623 : ℚ)],
    ![(-3574015886550736202784387 / 2987912012565640298690575 : ℚ), (422103921540306989515613 / 2987912012565640298690575 : ℚ), (31465727286186709515613 / 2987912012565640298690575 : ℚ)],
    ![(-904396365434923672428129 / 2987912012565640298690575 : ℚ), (-2211307267865251199039629 / 2987912012565640298690575 : ℚ), (-827381715590109228516629 / 2987912012565640298690575 : ℚ)],
    ![(-1936885289082095153412516 / 2987912012565640298690575 : ℚ), (705362645440602218887484 / 2987912012565640298690575 : ℚ), (-2037067804922862421112516 / 2987912012565640298690575 : ℚ)],
    ![(-4418134335303710623056258 / 2987912012565640298690575 : ℚ), (-57576854754674149667758 / 2987912012565640298690575 : ℚ), (755520171949267820855242 / 2987912012565640298690575 : ℚ)],
    ![(128205510288840297330744 / 2987912012565640298690575 : ℚ), (-143586688803825002857633 / 206062897418320020599350 : ℚ), (-4881768882136846904221357 / 5975824025131280597381150 : ℚ)],
    ![(-10043904652977361305329253 / 5975824025131280597381150 : ℚ), (-41331370450518183581875301 / 239032961005251223895246000 : ℚ), (66698055692310957973998461 / 239032961005251223895246000 : ℚ)]]

/-- Convex weights for game A applied to `c_j` (row `j`). -/
def lamA : Fin 7 → Fin 7 → ℚ :=
  ![![(681789612950725 / 1388258436619951 : ℚ), (1352211836151825 / 2776516873239902 : ℚ), (0 : ℚ), (60725811186627 / 2776516873239902 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(1 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(66900902121708347 / 134297912645470676 : ℚ), (32089059314074305 / 134297912645470676 : ℚ), (0 : ℚ), (8826987802422006 / 33574478161367669 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (0 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (1 : ℚ), (0 : ℚ)],
      ![(2563292273518432 / 8540841822459255 : ℚ), (38251073931244111 / 76867576402133295 : ℚ), (15546872009223296 / 76867576402133295 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (1 : ℚ), (0 : ℚ)]]

/-- Convex weights for game B applied to `c_j` (row `j`). -/
def lamB : Fin 7 → Fin 7 → ℚ :=
  ![![(0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(90816198647020 / 1734332475118501 : ℚ), (16539331314486 / 42300792076061 : ℚ), (0 : ℚ), (965403692577555 / 1734332475118501 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (3756552697289700 / 34181257700905831 : ℚ), (4048121863281925 / 34181257700905831 : ℚ), (0 : ℚ), (26376583140334206 / 34181257700905831 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (0 : ℚ), (0 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ)],
      ![(0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (0 : ℚ), (1 : ℚ)],
      ![(0 : ℚ), (0 : ℚ), (0 : ℚ), (920203 / 944110 : ℚ), (0 : ℚ), (23907 / 944110 : ℚ), (0 : ℚ)]]

/-- Convex weights `λ` of the certificate, for each game and each `c_j`. -/
def lam : Game → Fin 7 → Fin 7 → ℚ
  | A => lamA
  | B => lamB

/-! ### The certificate inequalities, discharged by kernel computation on exact rationals -/

theorem W_nonneg : ∀ a i, 0 ≤ W a i := by decide +kernel
theorem W_le_one : ∀ a i, W a i ≤ 1 := by decide +kernel

/-- The weights are convex. -/
theorem lam_convex : ∀ a j, (∀ k, 0 ≤ lam a j k) ∧ ∑ k, lam a j k = 1 := by decide +kernel

/-- The 14 vector inequalities (eq. dom): `r_a + P_a c_j - g* ≤ ∑_k λ_k c_k` componentwise. -/
theorem dom_ineq : ∀ a j i, ringR (W a) i + (ringP (W a) *ᵥ Ccert j) i - gStar ≤
    ∑ k, lam a j k * Ccert k i := by decide +kernel

/-- The 5 cycle identities: `c_k = r_{s_k} + P_{s_k} c_{k+1} - g*` around ABABB. -/
theorem cycle_eq : ∀ k : Fin 5, ∀ i, Ccert (Fin.castLE (by norm_num) k) i =
    ringR (W (word k)) i + (ringP (W (word k)) *ᵥ Ccert (Fin.castLE (by norm_num) (k + 1))) i
      - gStar := by decide +kernel

theorem Ccert_le : ∀ j i, Ccert j i ≤ 3 / 10 := by decide +kernel
theorem Ccert_ge : ∀ i, -7 / 10 ≤ Ccert 0 i := by decide +kernel

/-! ### Assembling the theorem -/

theorem dominates : Dominates (fun a => ringP (W a)) (fun a => ringR (W a)) gStar Ccert := by
  intro a j
  exact ⟨lam a j, (lam_convex a j).1, (lam_convex a j).2, dom_ineq a j⟩

theorem stochastic : ∀ a, IsStochastic (ringP (W a)) :=
  fun a => ringP_isStochastic (W_nonneg a) (W_le_one a)

/-- **Open-loop upper bound at ε = 1/200.** For every game sequence fixed in advance, every
initial capital and every horizon: `E[X_T - X_0] ≤ T g* + 1`. -/
theorem openLoop_upper (s : ℕ → Game) (x₀ : ℤ) (T : ℕ) :
    expectedGain W s x₀ T ≤ T * gStar + 1 := by
  rw [expectedGain_eq]
  have h := bellman_bound dominates stochastic Ccert_le 0 Ccert_ge s
    (dist_isProb W_nonneg W_le_one s x₀ 0) T
  norm_num at h
  exact h

lemma phase_succ (t : ℕ) : phase (t + 1) = phase t + 1 := by
  ext; simp [phase, Fin.val_add, Nat.add_mod]

/-- **ABABB attains g*.** `E[X_T - X_0] ≥ T g* - 1` for the periodic sequence ABABB…. -/
theorem ababb_lower (x₀ : ℤ) (T : ℕ) : (T : ℚ) * gStar - 1 ≤ expectedGain W ababb x₀ T := by
  rw [expectedGain_eq]
  set d : ℕ → ZMod 3 → ℚ := fun t => Ccert (Fin.castLE (by norm_num) (phase t))
  have hd : ∀ t i, d t i = ringR (W (ababb t)) i + (ringP (W (ababb t)) *ᵥ d (t + 1)) i
      - gStar := by
    intro t i
    simp only [d, ababb, phase_succ]
    exact cycle_eq (phase t) i
  have h := cycle_telescope (r := fun a => ringR (W a)) stochastic ababb d hd
    (dist_isProb W_nonneg W_le_one ababb x₀ 0) T
  have h0 := (dist_isProb W_nonneg W_le_one ababb x₀ 0).le_dot (v := d 0) (L := -7/10)
    (fun i => by simpa [d, phase] using Ccert_ge i)
  have hT := (dist_isProb W_nonneg W_le_one ababb x₀ T).dot_le (v := d T) (U := 3/10)
    (fun i => Ccert_le _ i)
  simp only [dist, traj_zero] at h h0 hT ⊢
  rw [h]
  linarith

/-- Randomised open-loop strategies / random initial capital: any finite mixture
(weights `μ`, independent of the coin flips) obeys the same bound. -/
theorem openLoop_upper_mixture {κ : Type*} [Fintype κ] (μ : κ → ℚ) (hμ0 : ∀ k, 0 ≤ μ k)
    (hμ1 : ∑ k, μ k = 1) (s : κ → ℕ → Game) (x : κ → ℤ) (T : ℕ) :
    ∑ k, μ k * expectedGain W (s k) (x k) T ≤ T * gStar + 1 := by
  calc ∑ k, μ k * expectedGain W (s k) (x k) T ≤ ∑ k, μ k * (T * gStar + 1) :=
        sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (openLoop_upper _ _ _) (hμ0 k)
    _ = T * gStar + 1 := by rw [← sum_mul, hμ1, one_mul]

/-- **Paper's Theorem (open-loop optimality of ABABB) at ε = 1/200.** -/
theorem ababb_optimal :
    (∀ (s : ℕ → Game) (x₀ : ℤ) (T : ℕ), expectedGain W s x₀ T ≤ T * gStar + 1) ∧
    (∀ (x₀ : ℤ) (T : ℕ), (T : ℚ) * gStar - 1 ≤ expectedGain W ababb x₀ T) ∧
    (∀ (s : ℕ → Game) (x₀ : ℤ), ∀ δ > 0, ∀ᶠ T : ℕ in atTop,
        expectedGain W s x₀ T / T ≤ gStar + δ) ∧
    (∀ x₀ : ℤ, Tendsto (fun T : ℕ => expectedGain W ababb x₀ T / T) atTop (𝓝 gStar)) := by
  refine ⟨openLoop_upper, ababb_lower, fun s x₀ δ hδ => ?_, fun x₀ => ?_⟩
  · obtain ⟨N, hN⟩ := exists_nat_gt (1 / δ)
    filter_upwards [eventually_ge_atTop (max N 1)] with T hT
    have hT1 : (1 : ℚ) ≤ T := by exact_mod_cast (le_max_right _ _).trans hT
    have hTN : (N : ℚ) ≤ T := by exact_mod_cast (le_max_left _ _).trans hT
    have hTpos : (0 : ℚ) < T := by linarith
    rw [div_le_iff₀ hTpos]
    have h1 : 1 ≤ δ * T := by
      rw [div_lt_iff₀ hδ] at hN; nlinarith
    have := openLoop_upper s x₀ T
    nlinarith
  · have hlim : Tendsto (fun T : ℕ => ((T : ℚ))⁻¹) atTop (𝓝 0) :=
      tendsto_inv_atTop_zero.comp tendsto_natCast_atTop_atTop
    have hup : Tendsto (fun T : ℕ => gStar + ((T : ℚ))⁻¹) atTop (𝓝 gStar) := by
      simpa using hlim.const_add gStar
    have hlo : Tendsto (fun T : ℕ => gStar - ((T : ℚ))⁻¹) atTop (𝓝 gStar) := by
      simpa using hlim.const_sub gStar
    refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hlo hup ?_ ?_
    · filter_upwards [eventually_ge_atTop 1] with T hT
      have hTpos : (0 : ℚ) < T := by exact_mod_cast hT
      rw [le_div_iff₀ hTpos, sub_mul, inv_mul_cancel₀ hTpos.ne']
      have := ababb_lower x₀ T; linarith
    · filter_upwards [eventually_ge_atTop 1] with T hT
      have hTpos : (0 : ℚ) < T := by exact_mod_cast hT
      rw [div_le_iff₀ hTpos, add_mul, inv_mul_cancel₀ hTpos.ne']
      have := openLoop_upper ababb x₀ T; linarith

end Parrondo.Eps200

#print axioms Parrondo.Eps200.ababb_optimal
#print axioms Parrondo.Eps200.openLoop_upper_mixture
#print axioms Parrondo.bellman_telescope
#print axioms Parrondo.expectedGain_eq
