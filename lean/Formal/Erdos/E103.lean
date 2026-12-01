/-
Erdős Problem 103: a "free point" (rattler) in a minimiser forces `h n = ⊤`.

Definitions copied from google-deepmind/formal-conjectures,
`FormalConjectures/ErdosProblems/103.lean` at commit
7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc (the predicate `Metric.IsSeparated'` is copied
from `FormalConjecturesForMathlib/Topology/MetricSpace/MetricSeparated.lean`).

Main result `Erdos103.h_eq_top_of_free_point`: if some minimiser `A` for `n ≥ 2` has a point
`p` that can be replaced by any point `q` of an open ball and still give a minimiser, then
`h n = ⊤`. The congruence invariant is the sum of squared pairwise distances.

Combined with the Bezdek–Fodor theorem (n = 8: unit regular heptagon plus a free interior
point), this gives h(8) = ⊤. That application is not formalised here, because it needs the
Bezdek–Fodor optimality theorem.
-/
import Mathlib

open Filter Metric
open scoped ENNReal

namespace Erdos103

local notation "ℝ²" => EuclideanSpace ℝ (Fin 2)

/-- Copied from formal-conjectures (`Metric.IsSeparated'`). -/
def IsSeparated' {X : Type*} [EMetricSpace X] (ε : ℝ≥0∞) (s : Set X) : Prop :=
  s.Pairwise (ε ≤ edist · ·)

def separatedSets (n : ℕ) : Set (Finset ℝ²) :=
  {B | B.card = n ∧ IsSeparated' 1 (B : Set ℝ²)}

def IsMinimiser (n : ℕ) (A : Finset ℝ²) : Prop :=
  A ∈ separatedSets n ∧
    IsMinOn (fun B : Finset ℝ² => Metric.diam (B : Set ℝ²)) (separatedSets n) A

def Congruent (A B : Finset ℝ²) : Prop :=
  ∃ f : ℝ² ≃ᵢ ℝ², f '' A = B

noncomputable def h (n : ℕ) : ℕ∞ :=
  ⨆ (S : Finset (Finset ℝ²)) (_ : (∀ A ∈ S, IsMinimiser n A) ∧
      ∀ A ∈ S, ∀ B ∈ S, A ≠ B → ¬ Congruent A B), (S.card : ℕ∞)

/-- Sum of squared pairwise distances (a congruence invariant). -/
noncomputable def SS (A : Finset ℝ²) : ℝ := ∑ x ∈ A, ∑ y ∈ A, dist x y ^ 2

lemma SS_congr {A B : Finset ℝ²} (hAB : Congruent A B) : SS A = SS B := by
  obtain ⟨f, hf⟩ := hAB
  have hB : B = A.image f := by
    ext x
    have := congrArg (fun s : Set ℝ² => x ∈ s) hf
    simp only [Set.mem_image, Finset.mem_coe, eq_iff_iff] at this
    simp [Finset.mem_image, ← this]
  subst hB
  have hinj : Set.InjOn f A := fun a _ b _ hab => f.injective hab
  unfold SS
  rw [Finset.sum_image hinj]
  refine Finset.sum_congr rfl fun x _ => ?_
  rw [Finset.sum_image hinj]
  refine Finset.sum_congr rfl fun y _ => ?_
  rw [f.dist_eq]

lemma SS_insert (A : Finset ℝ²) {q : ℝ²} (hq : q ∉ A) :
    SS (insert q A) = SS A + 2 * ∑ a ∈ A, dist q a ^ 2 := by
  unfold SS
  rw [Finset.sum_insert hq, Finset.sum_insert hq, dist_self]
  simp_rw [Finset.sum_insert hq]
  rw [Finset.sum_add_distrib]
  simp_rw [dist_comm _ q]
  ring

/-- Expansion of the sum of squared distances along a line. -/
lemma sum_dist_line (A : Finset ℝ²) (c u : ℝ²) (t : ℝ) :
    ∑ a ∈ A, dist (c + t • u) a ^ 2 =
      ∑ a ∈ A, ‖c - a‖ ^ 2 + 2 * t * ∑ a ∈ A, inner ℝ (c - a) u +
        t ^ 2 * (A.card * ‖u‖ ^ 2) := by
  have key : ∀ a ∈ A, dist (c + t • u) a ^ 2 =
      ‖c - a‖ ^ 2 + 2 * t * inner ℝ (c - a) u + t ^ 2 * ‖u‖ ^ 2 := by
    intro a _
    rw [dist_eq_norm, show c + t • u - a = (c - a) + t • u by abel, norm_add_sq_real,
      norm_smul, inner_smul_right, Real.norm_eq_abs, mul_pow, sq_abs]
    ring
  rw [Finset.sum_congr rfl key, Finset.sum_add_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum, Finset.sum_const, nsmul_eq_mul]
  ring

theorem h_eq_top_of_free_point {n : ℕ} (hn : 2 ≤ n) (A' : Finset ℝ²) (c : ℝ²) {r : ℝ}
    (hr : 0 < r) (hmin : ∀ q ∈ ball c r, IsMinimiser n (insert q A')) : h n = ⊤ := by
  -- A' has n-1 ≥ 1 points (use q = c)
  have hc := hmin c (mem_ball_self hr)
  set e : ℝ² := EuclideanSpace.single 0 1 with he
  have he1 : ‖e‖ = 1 := by simp [he]
  -- the ball is infinite
  have hballinf : (ball c r).Infinite := by
    have himg : ((fun t : ℝ => c + t • e) '' Set.Ico 0 r).Infinite := by
      refine (Set.Ico_infinite hr).image fun a _ b _ hab => ?_
      have := congrArg (fun v : ℝ² => v 0) hab
      simpa [he] using this
    refine himg.mono ?_
    rintro _ ⟨t, ⟨ht0, htr⟩, rfl⟩
    rw [mem_ball, dist_eq_norm]
    simpa [norm_smul, he1, abs_of_nonneg ht0] using htr
  have hcard : ∀ q ∈ ball c r, q ∉ A' ∧ (insert q A').card = n := by
    intro q hq
    have h1 := (hmin q hq).1.1
    refine ⟨fun hqA => ?_, h1⟩
    have h2 := hc.1.1
    rw [Finset.insert_eq_of_mem hqA] at h1
    by_cases hcA : c ∈ A'
    · exfalso
      obtain ⟨z, hz, hzA⟩ : ∃ z ∈ ball c r, z ∉ A' := by
        by_contra hcon
        push Not at hcon
        exact hballinf ((A'.finite_toSet).subset fun z hz => hcon z hz)
      have h3 := (hmin z hz).1.1
      rw [Finset.card_insert_of_notMem hzA] at h3
      omega
    · rw [Finset.card_insert_of_notMem hcA] at h2
      omega
  have hA'card : A'.card = n - 1 := by
    have := (hcard c (mem_ball_self hr))
    rw [Finset.card_insert_of_notMem this.1] at this
    omega
  -- choose a unit direction u with nonnegative linear coefficient
  obtain ⟨u, hu1, hβ⟩ : ∃ u : ℝ², ‖u‖ = 1 ∧ 0 ≤ ∑ a ∈ A', inner ℝ (c - a) u := by
    by_cases hb : 0 ≤ ∑ a ∈ A', inner ℝ (c - a) e
    · exact ⟨e, he1, hb⟩
    · refine ⟨-e, by rw [norm_neg, he1], ?_⟩
      simp_rw [inner_neg_right, Finset.sum_neg_distrib]
      linarith
  set q : ℝ → ℝ² := fun t => c + t • u with hqdef
  have hqball : ∀ t, 0 ≤ t → t < r → q t ∈ ball c r := by
    intro t ht0 htr
    rw [mem_ball, hqdef, dist_eq_norm]
    simp [norm_smul, hu1, abs_of_nonneg ht0, htr]
  -- the invariant is strictly increasing in t ≥ 0
  have hM : (0 : ℝ) < A'.card * ‖u‖ ^ 2 := by
    rw [hu1, hA'card]; norm_num; omega
  have hmono : ∀ s t, 0 ≤ s → s < t → t < r → SS (insert (q s) A') < SS (insert (q t) A') := by
    intro s t hs hst htr
    rw [SS_insert _ (hcard _ (hqball s hs (hst.trans htr))).1,
      SS_insert _ (hcard _ (hqball t (hs.trans hst.le) htr)).1]
    simp only [hqdef]
    rw [sum_dist_line, sum_dist_line]
    have : 2 * s * ∑ a ∈ A', inner ℝ (c - a) u + s ^ 2 * (A'.card * ‖u‖ ^ 2) <
        2 * t * ∑ a ∈ A', inner ℝ (c - a) u + t ^ 2 * (A'.card * ‖u‖ ^ 2) := by
      have h1 : 0 ≤ 2 * (t - s) * ∑ a ∈ A', inner ℝ (c - a) u :=
        mul_nonneg (by linarith) hβ
      have h2 : 0 < (t - s) * (t + s) * (A'.card * ‖u‖ ^ 2) :=
        mul_pos (mul_pos (by linarith) (by linarith)) hM
      nlinarith
    linarith
  -- build k incongruent minimisers
  refine ENat.eq_top_iff_forall_ge.mpr fun k => ?_
  set tt : ℕ → ℝ := fun i => r * i / (k + 1) with htt
  have htt0 : ∀ i, 0 ≤ tt i := fun i => by positivity
  have httr : ∀ i, i < k → tt i < r := by
    intro i hi
    rw [htt, div_lt_iff₀ (by positivity)]
    have : (i : ℝ) < k + 1 := by exact_mod_cast Nat.lt_succ_of_lt hi
    nlinarith
  have httmono : StrictMono tt := by
    intro i j hij
    simp only [htt]
    apply div_lt_div_of_pos_right _ (by positivity)
    exact mul_lt_mul_of_pos_left (by exact_mod_cast hij) hr
  set F : ℕ → Finset ℝ² := fun i => insert (q (tt i)) A' with hF
  have hSSF : ∀ i j, i < j → j < k → SS (F i) < SS (F j) :=
    fun i j hij hjk => hmono _ _ (htt0 i) (httmono hij) (httr j hjk)
  have hne : ∀ i < k, ∀ j < k, i ≠ j → SS (F i) ≠ SS (F j) := by
    intro i hi j hj hij
    rcases lt_or_gt_of_ne hij with h | h
    · exact (hSSF i j h hj).ne
    · exact (hSSF j i h hi).ne'
  have hinj : Set.InjOn F (Finset.range k) := by
    intro i hi j hj hFij
    by_contra hij
    exact hne i (Finset.mem_range.mp hi) j (Finset.mem_range.mp hj) hij (congrArg SS hFij)
  let S := (Finset.range k).image F
  have hScard : S.card = k := by
    rw [Finset.card_image_of_injOn hinj, Finset.card_range]
  have hprop : (∀ A ∈ S, IsMinimiser n A) ∧
      ∀ A ∈ S, ∀ B ∈ S, A ≠ B → ¬ Congruent A B := by
    constructor
    · intro A hA
      obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp hA
      exact hmin _ (hqball _ (htt0 i) (httr i (Finset.mem_range.mp hi)))
    · intro A hA B hB hAB hcong
      obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp hA
      obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp hB
      have hij : i ≠ j := fun h => hAB (by rw [h])
      exact hne i (Finset.mem_range.mp hi) j (Finset.mem_range.mp hj) hij (SS_congr hcong)
  calc (k : ℕ∞) = (S.card : ℕ∞) := by rw [hScard]
    _ ≤ h n := le_iSup₂ (f := fun (S : Finset (Finset ℝ²)) (_ : (∀ A ∈ S, IsMinimiser n A) ∧
      ∀ A ∈ S, ∀ B ∈ S, A ≠ B → ¬ Congruent A B) => (S.card : ℕ∞)) S hprop

end Erdos103
