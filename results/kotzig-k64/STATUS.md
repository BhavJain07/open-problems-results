# STATUS: PARTIAL (no construction found)

**Problem:** Kotzig's perfect 1-factorisation conjecture, smallest open case K_64. It is still open as of 2026-11-29; see `STATUS_CHECK.md`.

**Result:**
- **No P1F of K_64 was found.** About 1.43×10^11 merge candidates and about 3×10^9 DFS nodes were tested at K_64 (exact counts in WRITEUP.md §4). The runs used the Wolfe–Pike merge of Z_31 starter pairs (all 2^15 designations per pair) and randomized pruned DFS over Z_63 starters. None of this is exhaustive, so no non-existence claim is made.
- **Structural theorem (derived from Ihrig's theorems).** Every P1F of K_64 has |Aut| ≤ 63. The only possibilities with |Aut| ≥ 43 are:
  - 1-rotational over a group of order 63;
  - a Z_62 even starter.

  So at least 31 Hamiltonicity conditions are unavoidable. The Burnside-counting part is formalised in Lean (`formal/Formal/Kotzig/AutBound.lean`, standard axioms).
- **Calibrated hardness.** The merge success rate falls by about 25× per +4 in the order (measured on K_24 to K_36). It predicts about 0.4 expected hits for Pike's K_56 computation, which is consistent with his success. For K_64 it predicts about 1.4×10^17 designations per hit: about 1.5×10^3 core-years, or about 1.7×10^3 times Pike's K_56 effort.
- **Side results.**
  - No starter in the non-abelian group Z_7 ⋊ Z_3 induces a P1F of K_22. This was checked by complete search.
  - A P1F of K_40 is induced by a starter in the non-abelian group Z_13 ⋊ Z_3. It was verified, and it is listed in WRITEUP.md §3. K_40 is a known order, but we found no prior non-abelian-starter P1F (search not thorough).
- **Non-abelian groups at K_64.** Starters in the non-abelian groups of order 63 (Z_7 ⋊ Z_9 and Z_3 × (Z_7 ⋊ Z_3)) were also searched by DFS: about 2.6×10^9 nodes, no hit.

**Novelty:** modest. The theorem is likely folklore; the calibration and the non-abelian-starter observations appear new. **Not audited.**
