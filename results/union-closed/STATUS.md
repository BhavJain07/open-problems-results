# STATUS: ALREADY SOLVED ELSEWHERE (we add an independent re-certification and negative results)

- **Liu's 0.38271 is now rigorous.** Costa–Sadhu, arXiv:2610.02295 (Oct 2026), use interval arithmetic and Bernstein certificates.
- **0.38272 has been beaten twice, both computer-assisted:**
  - Costa–Sadhu: 0.3828852549667978;
  - Jiang, arXiv:2609.08291 (Sep 2026): 0.38288525.
- **Ceiling.** Both papers prove that the product method cannot exceed C* = 0.38288525996678…. Moffat (GitHub, unrefereed) claims the same cap for every single-letter coupling-class argument.
- **Our independent certification.** We wrote our own Arb interval code (`cert/`, `cert/run_all.sh`; all checks pass) and certify c_UC ≥ 0.3828852595. It relies on Costa–Sadhu's analytic K-side lemma, whose finite inputs we re-checked exactly. This is 4.6e-10 above the published value. That increment is cosmetic and is not claimed as an improvement.
- **Beyond C\*.** We tried richer relaxations: conditionally PSD (quadratic), perspective, and maximal-correlation-restricted classes. All are capped at C*. The obstruction is analysed in WRITEUP §5 and NOTES_maxcorr.md. We did not improve on C*.
- **Lean.** `formal/Formal/UnionClosed/{Reduction,Ceiling,Bernstein}.lean` compile with standard axioms only and no native_decide. They cover the certificate-checking lemma, the product-method ceiling, and the two polynomial certificates. They do not cover the entropy reduction itself.
- **Housekeeping.** formal-conjectures `Constant6a.c6a_lower_bound_improved` (`0.38272 < C6a`) is marked open but is settled by the preprints. If the user approves, this could be reported upstream.
