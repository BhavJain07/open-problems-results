OPEN — NOT SOLVED (no new mathematical result of substance)

Erdős #734, also known as the Erdős–Purdy conjecture: for all large n, is there a non-trivial PBD
on [n] in which every block size occurs O(√n) times?

**Known bounds.**
- Lower: f(n) ≥ (3 − o(1))√n (Davis, Nov 2026, building on de Bruijn–Erdős).
- Upper: f(n) = O(n^{3/4}) (Erdős–Purdy 1978, random restriction of a projective plane).

**This session.** We independently proved several obstructions (WRITEUP §§2–3). All of them turned
out to be subsumed by known work, most of it on Davis's page (WRITEUP §1b):
- Prop. A, the necessary profile;
- Lemma 1: dense restrictions of any Steiner 2-design S(2,K,N) are concentrated, with σ² ≤ μ;
- Prop. C: no semiregular automorphism group of order ≥ n^{1/2+ε};
- Prop. D: no realisation in R² or C².

The only extension is Lemma 1 for general Steiner systems rather than planes, which is routine.

**Construction attempts.** All failed, for the reasons recorded in WRITEUP §3 "other dead ends"
and §4:
- truncated and punctured planes;
- Wilson inflation;
- truncated transversal designs;
- points at infinity on partial classes;
- vector-space partitions and derivation;
- arc + matchings extensions;
- partial difference matrices with affine or Boolean entries.

**Artifacts.**
- `scripts/pbd734.c` is a C checker for arbitrary designs plus a PG(2,q) experiment for all prime
  powers q ≤ 100. On all 245 instances the induced design passes the PBD check, both Lemma 1
  identities hold exactly, and σ² ≤ μ holds. The Corollary 1 bound applies to 184 instances and
  holds in all of them. Output: `results/planes_q_le_100.txt`.
- `formal/Formal/Erdos734/Basic.lean` (standard axioms only, no `native_decide`) contains:
  - the pair-count identity Σ|e|(|e|−1) = n(n−1);
  - its restricted form Σ|e∩S|(|e∩S|−1) = |S|(|S|−1);
  - r_x ≥ |B| for x ∉ B;
  - the Fano plane as a kernel-checked PBD instance (`decide +kernel`).

  It uses formal-conjectures' `IsPairwiseBalancedDesign` definition, copied locally.

**Paper.** Not written: the result is not new.

**Race.** The problem is actively worked on by Davis (GPT-assisted), OMA, Bado and Zribi. Nobody
has posted a solution as of 2026-12-03 (STATUS_CHECK.md).
