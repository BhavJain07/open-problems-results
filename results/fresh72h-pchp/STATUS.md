# Status: fresh72h-pchp (arXiv 2611.38955, `ques:cycle-factor`)

**PARTIAL.** There is no full answer.

## What was done

**Exhaustive-in-shape CEGAR SAT search (validated).**

- n ≤ 8: every cycle-factor shape, ≤ 4 colours (n ≤ 7: ≤ 5 colours).
- n = 9: every shape, ≤ 3 colours.
- Larger n: symmetric and structured families up to n = 24.
- No colouring was found that has a PC cycle factor but no PCHP.
- The method is validated: it reproduces the paper's 1-path-cycle-factor counterexamples, at K_{5,5} and K_{7,7}.

**Observations.**

- Chained PCHPs (whole cycles in sequence) are insufficient. There is a K_{6,6} three-colour example, so a proof must re-route cycles.
- YES whenever the factor has ≤ 2 cycles (elementary), hence YES for n ≤ 5. This is proved on paper only.
- A prescribed endpoint cannot be required: there are counterexamples at n = 5 and 6.

**Lean.** File: `formal/Formal/Fresh72h/PCHP.lean`.

- It compiles, with no `sorry` and no `native_decide`.
- It contains:
  - a faithful statement of `Question` (σ/τ two-matching encoding of PC cycle factors);
  - the colour-free bridge lemma `pchp_of_follows`;
  - `question_three`, the n = 3 case (kernel `decide`).
- The general question is not proved or refuted in Lean.

## Assessment

- The evidence favours YES.
- A YES proof must contain the 2-colour case (the cited BYTwo theorem). That is beyond this session.

## Novelty

- Still open as of 2026-12-02 07:56 EST. See STATUS_CHECK.md: AFTD still `open`, no links; lefttosolve2, GitHub code search and Zenodo show nothing.
