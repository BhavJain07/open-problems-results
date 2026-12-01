# Status check: ETP finite implication 677 ⇒ 255 (checked 2026-11-29)

## Statement
- Eq 677: x = y ◇ (x ◇ ((y ◇ x) ◇ y))
- Eq 255: x = ((x ◇ x) ◇ x) ◇ x
- Question: is there a finite magma satisfying 677 but not 255? (ETP paper arXiv 2512.07087, Problem 8.1; the authors
  "tentatively conjecture" the finite implication is FALSE, i.e. a counterexample exists.)
- Over all (infinite) magmas 677 does not imply 255: the greedy construction (paper Sec. 5.5), and the free 677 magma
  (blueprint Cor. 13.8) refutes 255.

## Verdict: OPEN (not settled as of 2026-11-29)
Sources checked:
- Blueprint chapter 13 (https://teorth.github.io/equational_theories/blueprint/677-chapter.html).
- ETP paper arXiv 2512.07087 (Problem 8.1, Sec. 5.6, Sec. 7.3.1, Tables 3–4).
- Zulip thread "FINITE: 677 -> 255" (public archive, updated to 2026-02-28, ~540k chars; saved to ext/zulip.txt).
- teorth/equational_theories issue #1517 (2026-10-10): a Lean-checked *conditional* theorem (if left translations are
  closed under conjugation then 255 holds). The author says it is not a resolution.
- Equation 677 Database (https://eq677.icarm.cloud, ICARM; manifest downloaded 2026-11-29 into ext/manifest.json):
  8524 non-isomorphic 677 magmas of sizes 1..997, **all satisfy 255**. Recent activity runs to 2026-11-27, so the
  problem is under active attack right now.
- memoryleak47/eq677 (Rudi Schneider's specialised Rust model searcher plus the DB; cloned to ext/eq677).
- Searches for 2026 updates turned up only the above, plus arXiv 2609.05690 (Austin laws, unrelated).

## What is known
Structure (blueprint Lemmas 13.1–13.4):
- Every L_y is a bijection, with inverse x ↦ x◇((y◇x)◇y).
- 255 at x ⇔ ∃y: y◇x = x (then y = (x◇x)◇x). So a counterexample has a point x that is missing from its own column.
  In particular it is not right-cancellative.
- Linear/affine models over abelian groups satisfy 255. So do linear extensions G×M of 255-satisfying 677 magmas.
- The cohomological, piecewise-affine and "affine extension" approaches are immune.
- So are linear models over any ring where left-invertible ⇔ right-invertible, and "boring" word models x^n y^m.
  Many group-word models w(x,y) are also excluded.
- A minimal counterexample is 1-generated, and the generator has trivial stabiliser in Aut. Models that are
  2-transitive are idempotent, so they cannot be counterexamples.

Existence spectrum of 677 magmas:
- No models of sizes 2, 3, 4, 6, 8, 10 (Vampire, Mace4; size 10 took 39 h in Mace4 and about 6 h in CaDiCaL).
- Sizes 12 and 14: existence OPEN (a CaDiCaL run on size 12 went about 1 year without terminating).
- Known sizes: 5, 7, 9, 11, 13, 16, 19, 21, 25, ... up to 997. Non-right-cancellative models are known
  (Tao Z/31×F_q; sizes 33?, 55, 77, 121, 143, 155, 166, 176, 343, ...).

Exhausted counterexample searches (677 ∧ ¬255):
- All magmas of size ≤ 11. Size 11 was done Nov 2026: 139 L_0-cycle-type cases, Kissat plus drat-trim (eq677-work
  repo, per the ICARM size-11 page).
- Size 12: a counterexample must have trivial automorphism group (all prime-order automorphism cases were refuted) and a
  primitive left-multiplication group. The full L_0-cycle-type search for size 12 was "in progress" as of Nov 2026.
- Translation-invariant models x◇y = x·f(x⁻¹y) over all groups of order ≤ 26 (Brox, Mace4/Sage). Cyclic
  translation-invariant models to n=37 and semi-translation-invariant models (one fixed point plus an (n−1)-cycle
  automorphism) to n=31 (Schneider). Translation-invariant models with f⁴=1 to size 34.
- Left-distributive 677 ∧ ¬255 to size 24. Various added-law sweeps (Brox).
- Size 66 with a specified Z_11 ⋊ Z_5 action: partially explored, not finished (ICARM size-66 page, Nov 2026).

## Implication for this attempt
This is a very crowded problem: dozens of experts, a specialised solver, a year-long SAT run on size 12, and active work
this week. Our budget is about 8 h on ≤ 3 threads. Realistically we can (a) reproduce the small-size exclusions with an
independent SAT encoding and (b) explore structured classes with an explicit, documented negative result. The class we
chose, cyclic automorphisms with few orbits at sizes 30–100, is not documented as exhausted for counterexamples.
