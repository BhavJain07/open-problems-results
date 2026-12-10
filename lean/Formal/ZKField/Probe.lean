import Std.Tactic.BVDecide
set_option maxHeartbeats 0
set_option maxRecDepth 20000
def red (x : BitVec 64) : BitVec 32 :=
    let m : BitVec 32 := x.truncate 32 * 0x88000001#32
    let d : BitVec 64 := x - m.zeroExtend 64 * 0x78000001#64
    let r : BitVec 64 := (0x78000001#64 &&& (d.sshiftRight 63)) + (d >>> 32)
    r.truncate 32

theorem bb_probe (x : BitVec 64) (h : x < 0x7800000100000000#64) :
    let m : BitVec 32 := x.truncate 32 * 0x88000001#32
    let d : BitVec 64 := x - m.zeroExtend 64 * 0x78000001#64
    let c : BitVec 64 := if d.msb then 0x7800000100000000#64 else 0
    red x < 0x78000001#32 ∧ ((red x).zeroExtend 64 <<< 32) + m.zeroExtend 64 * 0x78000001#64 = x + c := by
  intro m d c; unfold red; bv_decide (config := {timeout := 600})

theorem bb_red_correct (x : BitVec 64) (h : x.toNat < 0x78000001 * 2^32) :
    (red x).toNat < 0x78000001 ∧ ((red x).toNat * 2^32) % 0x78000001 = x.toNat % 0x78000001 := by
  have h' : x < 0x7800000100000000#64 := by rw [BitVec.lt_def]; simpa using h
  obtain ⟨h1, h2⟩ := bb_probe x h'
  refine ⟨by simpa [BitVec.lt_def] using h1, ?_⟩
  generalize hm : (x.truncate 32 * 0x88000001#32) = m at h2
  generalize hc : (if (x - m.zeroExtend 64 * 0x78000001#64).msb then 0x7800000100000000#64 else 0#64) = c at h2
  have hc0 : c.toNat = 0 ∨ c.toNat = 0x7800000100000000 := by
    subst hc; split <;> simp
  have hr : (red x).toNat < 0x78000001 := by simpa [BitVec.lt_def] using h1
  have hmB := m.isLt
  have hx := x.isLt
  have hA : ((red x).zeroExtend 64 <<< 32).toNat = (red x).toNat * 2^32 := by
    simp [BitVec.toNat_shiftLeft, Nat.shiftLeft_eq]; omega
  have hB : (m.zeroExtend 64 * 0x78000001#64).toNat = m.toNat * 0x78000001 := by
    simp [BitVec.toNat_mul]; omega
  have h3 := congrArg BitVec.toNat h2
  rw [BitVec.toNat_add, BitVec.toNat_add, hA, hB] at h3
  rw [Nat.mod_eq_of_lt (by omega), Nat.mod_eq_of_lt (by rcases hc0 with h | h <;> omega)] at h3
  have E : (red x).toNat * 2^32 + m.toNat * 0x78000001 = x.toNat + (c.toNat / 0x78000001) * 0x78000001 := by
    rcases hc0 with hc' | hc' <;> rw [hc'] at h3 ⊢ <;> omega
  rw [← Nat.add_mul_mod_self_right ((red x).toNat * 2^32) m.toNat, E, Nat.add_mul_mod_self_right]
