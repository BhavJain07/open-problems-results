PARTIAL (obstruction only)

Erdős #195 is still open: is there a listing ℕ ≃ ℤ with no monotone 4-term AP? Nobody had solved or claimed it as of 2026-12-03 (STATUS_CHECK.md).

**New (rigorous, Lean-verified): the symmetric-centre obstruction.**
- Fix a 2-adic designation: at every residue class mod 2^k, one of its two halves mod 2^(k+1) is the "centre" half.
- SC_D: whenever y is listed before x and x is in the centre half at level v₂(x−y), the reflection 2x−y is listed before x.
- SC_D implies the listing has no monotone 4-AP.
- B. S. Ho's 4AP-free listing of ℕ (arXiv:2609.12780) satisfies SC for the bit-0 designation (ℕ-version).
  - Proved by induction along Ho's recursion.
  - Computer-checked on the length-354 prefix: 0 violations in 13,130 pairs.
- **Theorem: for every 2-adic designation, no listing of ℤ satisfies SC.**
  - Proof idea: max-records and min-records must both be 2-adically deep. Every non-record element must then be deep too, or be the exact midpoint of the current hull. But a whole parity class is shallow.
  - Formalised in `formal/Formal/Erdos195/`. Main theorem `Designation.no_SC_listing`; standard axioms only; no sorry, no native_decide.
- So Ho's mechanism cannot transfer to ℤ. Any 4AP-free listing of ℤ must break SC at infinitely many levels, in every residue class.

**Also shown (paper proofs plus checks, not in Lean):**
- (B1) Ho's saturation bounds fail when the progression mixes signs.
- (B2) With Ho's 2-adic completion on ℤ, the prefix (−1) is dead. Hence no negative integer can ever be placed in a chain of safe words.

**Computation.**
- The literal finite version (orderings of [−n,n] with no monotone 4-AP) is SAT for every n. This is trivial: DEGS, or the explicit 2-adic order.
  - CaDiCaL certificates for n ≤ 30 are in `sat/certificates.txt`.
  - This version is irrelevant to the ω-type question.
- Meaningful bounded-lag SAT has already been done by kogaion, Alex-lop and Roma-Shem.

**Not excluded:** r-dependent designations, other completion orders, and Roma-Shem's sign-split route. See WRITEUP.md §5.

No paper: the problem is not solved.
