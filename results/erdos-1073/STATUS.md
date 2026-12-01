# Erdős #1073: STATUS = PARTIAL

The question asks whether A(x) ≤ x^{o(1)}. It is **not resolved**, and the problem is still open as of 2026-11-29 (see STATUS_CHECK.md).

## Proved rigorously
- If u | n!+1, then every prime factor of u is greater than n.
- If such a u is composite, then n² < u.
- A(x) ≫ log x / log log x. The witnesses are (p−1)!+1 for primes p ≥ 5.
- A(x) ≪ x / √(log x · log log x), by an elementary divisor count plus the sieve bound for numbers with no small prime factors. This is weak and probably folklore-level.
- Wilson-type structure mod p:
  - k!(p−1−k)! ≡ (−1)^{k+1};
  - odd solutions of n! ≡ −1 come in pairs;
  - ((p−1)/2)! ≡ ±1 when p ≡ 3 (mod 4).

## Lean
`formal/Formal/Erdos/E1073.lean` uses the definitions from formal-conjectures (FC 7efc6d1b). It is sorry-free and uses only the standard axioms. It covers:
- the two structural lemmas;
- A unbounded;
- the Wilson reflection lemmas.

The upper bound and the open statement are not formalised.

## Evidence on the question itself
The evidence points to **NO**: heuristically A(x) ~ C√x/(log x)² with C ≈ 18.8.
- The model is a random model corrected for the deterministic solutions n = p−1 (Wilson) and n = (p−1)/2 (half factorial, p ≡ 3 mod 4).
- It matches exact counts to within 2.6% for every decade from 10^8 to 10^12, and to within 7% from 10^4 on.

## Data
All composite u ≤ 10^12 dividing some n!+1 are in `data/`. This extends OEIS A256519, which stopped at 719 terms below 10^8.

## Next steps, if anyone continues
- A rigorous disproof needs infinitely many n for which n!+1 has two "small" prime factors. That is out of reach.
- An upper bound beyond x/log x needs joint equidistribution of n! modulo p and modulo q for n < p ≍ √(pq). That is also hard.
- Possible outward step, which needs the user's OK: post the heuristic and the data on the erdosproblems.com thread (currently 0 comments), and submit the extended b-file to OEIS.
