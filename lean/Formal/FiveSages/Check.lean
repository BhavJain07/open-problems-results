/-
A kernel-checkable sufficient condition for `Succeeds p`, via lists.
`checkProtocol p = true` (evaluated by `decide +kernel`) implies `Succeeds p`.
-/
import Formal.FiveSages.Defs

namespace FiveSages

/-- All seatings as lists (seat order). -/
def perms5 : List (List (Fin 5)) := (List.finRange 5).permutations'

/-- Local view of seat `i` in a seating given as a list. -/
def lview (l : List (Fin 5)) (i : Fin 5) : View :=
  (l.getD i.val 0,
   if i.val = 0 then none else some (l.getD (i.val - 1) 0),
   if i.val = 4 then none else some (l.getD (i.val + 1) 0))

/-- The symbol counts announced for seating `l`. -/
def lcounts {n : ℕ} (p : View → Fin n) (l : List (Fin 5)) : List ℕ :=
  (List.finRange n).map fun c => ((List.finRange 5).map fun i => p (lview l i)).count c

/-- What the sage in seat `i` knows after the announcement. -/
def lkey {n : ℕ} (p : View → Fin n) (li : List (Fin 5) × Fin 5) : View × List ℕ :=
  (lview li.1 li.2, lcounts p li.1)

/-- A numeric digest of a key (any function works for soundness; it only has to be injective
enough for the check to pass). -/
def optCode : Option (Fin 5) → ℕ
  | none => 0
  | some a => a.val + 1

def digest (k : View × List ℕ) : ℕ :=
  ((k.1.1.val * 6 + optCode k.1.2.1) * 6 + optCode k.1.2.2) * 10 ^ 8 +
    k.2.foldr (fun c acc => acc * 10 + c) 0

/-- The check: no two (seating, seat) pairs give the same view together with the same counts
(compared through `digest`). -/
def checkProtocol {n : ℕ} (p : View → Fin n) : Bool :=
  ((perms5 ×ˢ List.finRange 5).map (digest ∘ lkey p)).Nodup

lemma viewAt_eq_lview (σ : Seating) (i : Fin 5) : viewAt σ i = lview (List.ofFn σ) i := by
  fin_cases i <;> simp [viewAt, lview, leftNbr, rightNbr, List.getD]

lemma ofFn_mem_perms5 (σ : Seating) : List.ofFn σ ∈ perms5 := by
  unfold perms5
  rw [List.mem_permutations']
  have h := Equiv.Perm.ofFn_comp_perm σ (id : Fin 5 → Fin 5)
  rw [List.ofFn_id] at h
  exact h

lemma slips_eq_coe {n : ℕ} (p : View → Fin n) (σ : Seating) :
    slips p σ = ((List.finRange 5).map fun i => p (lview (List.ofFn σ) i) : List (Fin n)) := by
  unfold slips
  simp only [viewAt_eq_lview]
  rfl

theorem succeeds_of_check {n : ℕ} (p : View → Fin n) (h : checkProtocol p = true) :
    Succeeds p := by
  intro x σ τ hv hs
  have hnd : ((perms5 ×ˢ List.finRange 5).map (digest ∘ lkey p)).Nodup := by
    unfold checkProtocol at h
    exact of_decide_eq_true h
  have hkey : lkey p (List.ofFn σ, σ.symm x) = lkey p (List.ofFn τ, τ.symm x) := by
    unfold lkey
    have h1 : lview (List.ofFn σ) (σ.symm x) = lview (List.ofFn τ) (τ.symm x) := by
      rw [← viewAt_eq_lview, ← viewAt_eq_lview]; exact hv
    have h2 : lcounts p (List.ofFn σ) = lcounts p (List.ofFn τ) := by
      unfold lcounts
      apply List.map_congr_left
      intro c _
      have := congrArg (Multiset.count c) hs
      rw [slips_eq_coe, slips_eq_coe, Multiset.coe_count, Multiset.coe_count] at this
      exact this
    rw [h1, h2]
  have := List.inj_on_of_nodup_map hnd
    (List.mem_product.2 ⟨ofFn_mem_perms5 σ, List.mem_finRange _⟩)
    (List.mem_product.2 ⟨ofFn_mem_perms5 τ, List.mem_finRange _⟩)
    (show digest (lkey p _) = digest (lkey p _) from congrArg digest hkey)
  have hl : List.ofFn σ = List.ofFn τ := congrArg Prod.fst this
  ext i
  rw [List.ofFn_inj] at hl
  rw [hl]

end FiveSages
