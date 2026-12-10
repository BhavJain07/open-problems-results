/-
Correctness of the two Monty-31 kernels of open-problems/zkfield-superopt (core Lean only, no Mathlib).

Each definition transcribes the machine semantics of the instruction sequence / Rust expression
step by step over ℕ (wrap-around written as explicit `% 2^32` / `% 2^64`):

* `canon`  : from_monty / as_canonical_u32, `rs_*_canon` and aarch64 `new_*_canon`
               m = a * (-μ) mod 2^32 ;  r = (m * P + (2^32 - 1)) >> 32          (mul, umaddl, lsr)
* `mulv2`  : Montgomery product, `rs2_*_mul` and aarch64 `new2_*_mul`
               x = a*b ; m = (x mod 2^32)*μ mod 2^32 ; d = x - m*P mod 2^64 ; h = d >> 32 ;
               (t, carry) = h + P (32-bit) ; r = carry ? t : h               (umull, mul, umsubl, lsr, adds, csel)
* `mulpre` : same with m = a * (b*μ mod 2^32) mod 2^32 (`new2_*_mul_pre`)

Theorems: for canonical inputs (< P) the output is canonical and equals a·2^-32 (resp. a·b·2^-32) mod P,
stated without inverses as  r < P ∧ (r * 2^32) % P = a % P  (resp. (a*b) % P).
Proved for BabyBear (P = 15·2^27+1) and KoalaBear (P = 2^31-2^24+1) by a generic lemma + `omega`.
-/

namespace ZKField.Monty31

local notation "B" => (4294967296 : Nat)
local notation "W" => (18446744073709551616 : Nat)

/-- key congruence: if μ·P ≡ 1 (mod 2^32) then ((x mod B)·μ mod B)·P ≡ x (mod B) -/
theorem quot_cancel (x μ P : Nat) (h : (μ * P) % B = 1) :
    (((x % B) * μ % B) * P) % B = x % B := by
  rw [Nat.mul_mod, Nat.mod_mod, ← Nat.mul_mod, Nat.mul_assoc, Nat.mul_mod, h, Nat.mul_one]
  simp

/-- same with (-μ): ((a·ν mod B)·P + a) ≡ 0 (mod B) when ν·P ≡ -1 -/
theorem quot_cancel_neg (a ν P : Nat) (h : (ν * P) % B = B - 1) :
    ((a * ν % B) * P + a) % B = 0 := by
  have h1 : ((a * ν % B) * P) % B = (a * (B - 1)) % B := by
    rw [Nat.mul_mod, Nat.mod_mod, ← Nat.mul_mod, Nat.mul_assoc, Nat.mul_mod, h]
    exact Nat.mod_mul_mod _ _ _
  rw [Nat.add_mod, h1, ← Nat.add_mod]
  have : a * (B - 1) + a = a * B := by
    rw [Nat.mul_sub, Nat.mul_one]
    have : a ≤ a * B := Nat.le_mul_of_pos_right a (by decide)
    omega
  rw [this, Nat.mul_mod_left]

-- ------------------------------------------------------------------ from_monty / canon
def canon (P ν a : Nat) : Nat :=
  let m := a * ν % B          -- mul w  (32-bit wrap)
  (m * P + (B - 1)) % W / B   -- umaddl (64-bit wrap; never wraps, see proof), lsr #32

theorem canon_correct (P ν a : Nat) (hP : P < 2 ^ 31) (hν : (ν * P) % B = B - 1) (ha : a < P) :
    canon P ν a < P ∧ (canon P ν a * B) % P = a % P := by
  unfold canon
  dsimp only
  generalize hm : a * ν % B = m
  have hmB : m < B := by rw [← hm]; exact Nat.mod_lt _ (by decide)
  have hc := quot_cancel_neg a ν P hν
  rw [hm] at hc
  generalize hM : m * P = M at hc ⊢
  have hMle : M ≤ (B - 1) * P := by rw [← hM]; exact Nat.mul_le_mul_right P (by omega)
  have hBP : (B - 1) * P < (B - 1) * 2 ^ 31 := Nat.mul_lt_mul_of_pos_left hP (by decide)
  have hW : (M + (B - 1)) % W = M + (B - 1) := Nat.mod_eq_of_lt (by omega)
  rw [hW]
  -- (M + a) = k·B ;  r = (M + B - 1)/B = k  (a ≥ 1)  or 0 (a = 0, then M = 0)
  have hk : (M + (B - 1)) / B * B = M + a ∨ (a = 0 ∧ M % B = 0) := by omega
  have hr : (M + (B - 1)) / B < P := by
    have : (B - 1) * P + P = B * P := by rw [Nat.sub_mul, Nat.one_mul]; have := Nat.le_mul_of_pos_left P (show 0 < B by decide); omega
    omega
  refine ⟨hr, ?_⟩
  rcases hk with hk | ⟨ha0, hM0⟩
  · -- r·B = m·P + a  ⇒  r·B ≡ a (mod P)
    rw [hk, ← hM, Nat.add_comm, Nat.add_mul_mod_self_right]
  · subst ha0
    -- M ≡ 0 (mod B) and M < B·P with M = m·P, m < B: m·P ≡ 0 (mod B), P odd ⇒ handled by r·B = M
    have : (M + (B - 1)) / B * B = M := by omega
    rw [this, ← hM, Nat.mul_mod_left]
    simp

-- ------------------------------------------------------------------ Montgomery reduction (v2 tail)
/-- d := x - M (mod 2^64), h := d >> 32, then 32-bit `adds h, P` and `csel hs` -/
def red2 (P x M : Nat) : Nat :=
  let d := (x + W - M % W) % W
  let h := d / B
  if h + P ≥ B then (h + P) % B else h

theorem red2_correct (P x m : Nat) (hP : P < 2 ^ 31) (hx : x < P * P) (hm : m < B)
    (hcong : (m * P) % B = x % B) :
    red2 P x (m * P) < P ∧ (red2 P x (m * P) * B) % P = x % P := by
  unfold red2
  dsimp only
  generalize hM : m * P = M at hcong ⊢
  have hMle : M ≤ (B - 1) * P := by rw [← hM]; exact Nat.mul_le_mul_right P (by omega)
  have hBP : (B - 1) * P < (B - 1) * 2 ^ 31 := Nat.mul_lt_mul_of_pos_left hP (by decide)
  have hPP : P * P < 2 ^ 31 * 2 ^ 31 := Nat.mul_lt_mul'' hP hP
  have hBP' : (B - 1) * P + P = B * P := by
    rw [Nat.sub_mul, Nat.one_mul]; have := Nat.le_mul_of_pos_left P (show 0 < B by decide); omega
  have hxB : x < B * P := by
    have : P * P ≤ B * P := Nat.mul_le_mul_right P (by omega)
    omega
  have hMW : M % W = M := Nat.mod_eq_of_lt (by omega)
  rw [hMW]
  -- result r satisfies r·B + M = x  or  r·B + M = x + P·B, and r < P
  have key : ∃ r, (if ((x + W - M) % W / B + P ≥ B) then ((x + W - M) % W / B + P) % B
      else (x + W - M) % W / B) = r ∧ r < P ∧ (r * B + M = x ∨ r * B + M = x + P * B) := by
    refine ⟨_, rfl, ?_⟩
    split <;> omega
  obtain ⟨r, hr, hrP, hrel⟩ := key
  rw [hr]
  refine ⟨hrP, ?_⟩
  have h1 : (r * B + M) % P = r * B % P := by rw [← hM, Nat.add_mul_mod_self_right]
  rcases hrel with h | h
  · rw [← h1, h]
  · rw [← h1, h, Nat.add_mul_mod_self_left]

def mulv2 (P μ a b : Nat) : Nat :=
  let x := a * b                 -- umull (exact, < 2^64)
  let m := (x % B) * μ % B       -- mul w
  red2 P x (m * P)               -- umsubl, lsr, adds, csel

def mulpre (P μ a b : Nat) : Nat :=
  let x := a * b
  let m := a * (b * μ % B) % B   -- mul w with precomputed b·μ
  red2 P x (m * P)

theorem mulv2_correct (P μ a b : Nat) (hP : P < 2 ^ 31) (hμ : (μ * P) % B = 1)
    (ha : a < P) (hb : b < P) :
    mulv2 P μ a b < P ∧ (mulv2 P μ a b * B) % P = (a * b) % P := by
  unfold mulv2
  dsimp only
  exact red2_correct P (a * b) _ hP (Nat.mul_lt_mul'' ha hb) (Nat.mod_lt _ (by decide))
    (quot_cancel _ μ P hμ)

theorem mulpre_correct (P μ a b : Nat) (hP : P < 2 ^ 31) (hμ : (μ * P) % B = 1)
    (ha : a < P) (hb : b < P) :
    mulpre P μ a b < P ∧ (mulpre P μ a b * B) % P = (a * b) % P := by
  unfold mulpre
  dsimp only
  have : a * (b * μ % B) % B = (a * b % B) * μ % B := by
    rw [Nat.mul_mod_mod, ← Nat.mul_assoc, Nat.mod_mul_mod]
  rw [this]
  exact red2_correct P (a * b) _ hP (Nat.mul_lt_mul'' ha hb) (Nat.mod_lt _ (by decide))
    (quot_cancel _ μ P hμ)

-- ------------------------------------------------------------------ instances
def BB_P : Nat := 0x78000001
def BB_MU : Nat := 0x88000001
def KB_P : Nat := 0x7f000001
def KB_MU : Nat := 0x81000001

theorem bb_canon_correct (a : Nat) (ha : a < BB_P) :
    canon BB_P (B - BB_MU) a < BB_P ∧ (canon BB_P (B - BB_MU) a * B) % BB_P = a % BB_P :=
  canon_correct _ _ a (by decide) (by decide) ha
theorem kb_canon_correct (a : Nat) (ha : a < KB_P) :
    canon KB_P (B - KB_MU) a < KB_P ∧ (canon KB_P (B - KB_MU) a * B) % KB_P = a % KB_P :=
  canon_correct _ _ a (by decide) (by decide) ha
theorem bb_mulv2_correct (a b : Nat) (ha : a < BB_P) (hb : b < BB_P) :
    mulv2 BB_P BB_MU a b < BB_P ∧ (mulv2 BB_P BB_MU a b * B) % BB_P = (a * b) % BB_P :=
  mulv2_correct _ _ a b (by decide) (by decide) ha hb
theorem kb_mulv2_correct (a b : Nat) (ha : a < KB_P) (hb : b < KB_P) :
    mulv2 KB_P KB_MU a b < KB_P ∧ (mulv2 KB_P KB_MU a b * B) % KB_P = (a * b) % KB_P :=
  mulv2_correct _ _ a b (by decide) (by decide) ha hb
theorem bb_mulpre_correct (a b : Nat) (ha : a < BB_P) (hb : b < BB_P) :
    mulpre BB_P BB_MU a b < BB_P ∧ (mulpre BB_P BB_MU a b * B) % BB_P = (a * b) % BB_P :=
  mulpre_correct _ _ a b (by decide) (by decide) ha hb
theorem kb_mulpre_correct (a b : Nat) (ha : a < KB_P) (hb : b < KB_P) :
    mulpre KB_P KB_MU a b < KB_P ∧ (mulpre KB_P KB_MU a b * B) % KB_P = (a * b) % KB_P :=
  mulpre_correct _ _ a b (by decide) (by decide) ha hb

end ZKField.Monty31

#print axioms ZKField.Monty31.bb_mulv2_correct
#print axioms ZKField.Monty31.kb_canon_correct
#print axioms ZKField.Monty31.bb_mulpre_correct
