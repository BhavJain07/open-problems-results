/-
Properly coloured Hamiltonian paths from properly coloured cycle factors in edge-coloured
complete balanced bipartite graphs.

Source: Büyükçolak–Yetgin, arXiv 2611.38955 (1 Dec 2026), Question `ques:cycle-factor`:
  "Does every edge-colored complete balanced bipartite graph with a PC cycle factor contain a
   PCHP?"

Encoding of `K_{n,n}` with parts `A = Fin n` (rows) and `B = Fin n` (columns); an edge colouring
is `c : Fin n → Fin n → ℕ` (`c a b` = colour of edge `a b`).  Colours in `ℕ` lose no generality
(only equalities of colours matter, and there are finitely many edges).

* PC cycle factor.  A spanning 2-regular subgraph of a bipartite graph is the union of two
  perfect matchings, i.e. of two bijections `σ τ : A ≃ B`, edge-disjoint iff `σ a ≠ τ a` for all
  `a` (all cycles then have length ≥ 4, as cycles in a simple bipartite graph must).  Conversely
  every cycle factor (all cycles even, length ≥ 4) is such a union.  It is properly coloured iff
  at every vertex its two factor edges have different colours.
* PCHP.  A Hamiltonian path of `K_{n,n}` alternates sides and has `n` vertices on each side, so its
  ends lie on opposite sides; reversing it if necessary it reads
  `a_{p 0} b_{q 0} a_{p 1} b_{q 1} … a_{p (n-1)} b_{q (n-1)}` for bijections `p q`.  It is
  properly coloured iff consecutive edges have different colours.
-/
import Mathlib

namespace Fresh72h.PCHP

/-- `K_{n,n}` coloured by `c` has a properly coloured cycle factor. -/
def HasPCCycleFactor (n : ℕ) (c : Fin n → Fin n → ℕ) : Prop :=
  ∃ σ τ : Equiv.Perm (Fin n),
    (∀ a, σ a ≠ τ a) ∧ (∀ a, c a (σ a) ≠ c a (τ a)) ∧
    (∀ b, c (σ.symm b) b ≠ c (τ.symm b) b)

/-- `K_{n,n}` coloured by `c` has a properly coloured Hamiltonian path. -/
def HasPCHP (n : ℕ) (c : Fin n → Fin n → ℕ) : Prop :=
  ∃ p q : Equiv.Perm (Fin n), ∀ i : Fin n, ∀ h : i.val + 1 < n,
    c (p i) (q i) ≠ c (p ⟨i.val + 1, h⟩) (q i) ∧
    c (p ⟨i.val + 1, h⟩) (q i) ≠ c (p ⟨i.val + 1, h⟩) (q ⟨i.val + 1, h⟩)

/-- The open question of arXiv 2611.38955 (`ques:cycle-factor`). -/
def Question : Prop := ∀ (n : ℕ) (c : Fin n → Fin n → ℕ), HasPCCycleFactor n c → HasPCHP n c

/-- Colour-free structural fact: if the factor `σ ∪ τ` is a single Hamiltonian cycle, some
Hamiltonian path uses only consecutive pairs of factor edges.  Checked for `n ≤ 3`, where every
cycle factor is a Hamiltonian cycle (two disjoint cycles need `n ≥ 4`). -/
def PathFollowsFactor (n : ℕ) (σ τ p q : Equiv.Perm (Fin n)) : Prop :=
  ∀ i : Fin n, ∀ h : i.val + 1 < n,
    ((p i = σ.symm (q i) ∧ p ⟨i.val + 1, h⟩ = τ.symm (q i)) ∨
      (p i = τ.symm (q i) ∧ p ⟨i.val + 1, h⟩ = σ.symm (q i))) ∧
    ((q i = σ (p ⟨i.val + 1, h⟩) ∧ q ⟨i.val + 1, h⟩ = τ (p ⟨i.val + 1, h⟩)) ∨
      (q i = τ (p ⟨i.val + 1, h⟩) ∧ q ⟨i.val + 1, h⟩ = σ (p ⟨i.val + 1, h⟩)))

instance (n : ℕ) (σ τ p q : Equiv.Perm (Fin n)) : Decidable (PathFollowsFactor n σ τ p q) := by
  unfold PathFollowsFactor; infer_instance

theorem follows_of_small :
    ∀ σ τ : Equiv.Perm (Fin 3), (∀ a, σ a ≠ τ a) →
      ∃ p q : Equiv.Perm (Fin 3), PathFollowsFactor 3 σ τ p q := by
  decide

theorem pchp_of_follows {n : ℕ} {c : Fin n → Fin n → ℕ} {σ τ p q : Equiv.Perm (Fin n)}
    (hA : ∀ a, c a (σ a) ≠ c a (τ a)) (hB : ∀ b, c (σ.symm b) b ≠ c (τ.symm b) b)
    (hf : PathFollowsFactor n σ τ p q) : HasPCHP n c := by
  refine ⟨p, q, fun i h => ?_⟩
  obtain ⟨h1, h2⟩ := hf i h
  constructor
  · rcases h1 with ⟨e1, e2⟩ | ⟨e1, e2⟩ <;> rw [e1, e2]
    · exact hB _
    · exact fun e => hB _ e.symm
  · rcases h2 with ⟨e1, e2⟩ | ⟨e1, e2⟩ <;> rw [e1, e2]
    · exact hA _
    · exact fun e => hA _ e.symm

/-- The question has a positive answer for `n = 3` (sanity check of the encoding). -/
theorem question_three (c : Fin 3 → Fin 3 → ℕ) (h : HasPCCycleFactor 3 c) : HasPCHP 3 c := by
  obtain ⟨σ, τ, hne, hA, hB⟩ := h
  obtain ⟨p, q, hf⟩ := follows_of_small σ τ hne
  exact pchp_of_follows hA hB hf

end Fresh72h.PCHP
