# STATUS: PARTIAL (no counterexample, no proof; problem still OPEN)

- Status check (2026-11-29): open. The community is very active: the ICARM DB holds 8524 677 magmas, all satisfying
  255. Counterexamples are excluded for order ≤ 11; order 12 is in progress.
- New (modest):
  - Lean-verified fibre-reduction lemma (`formal/Formal/ETP/E677.lean`): a fixer of x lies in the fibre of x
    whenever the image of x is idempotent. So fibrations over idempotent classes cannot produce new counterexamples.
  - Certified exclusion (36 DRAT proofs, all verified) of counterexamples among 677 magmas fibred over Tao's
    idempotent-free B31 (x◇y = 5x−4y+1 mod 31) with a translation-lifting automorphism. This covers all holonomies
    for fibre size k ≤ 4 (order ≤ 124; one case solver-only), k = 5 except trivial holonomy, and k = 6 except 5
    holonomy cases.
  - Symmetry-free fibrations over B31: none exist at all with k = 2 (order 62); no counterexample with k = 3 (order 93).
    Both are solver-only.
- Inconclusive: order-35 fibrations over the 7-element bases.
- Reproduced: no counterexample of order ≤ 9 (own solver); order 10 partially (88 of 97 cases).
- See WRITEUP.md.
