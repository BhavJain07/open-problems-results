# Status check: Kourovka 20.51 (MacHale), done 2026-11-29

## Exact wording (Kourovka Notebook v50, arXiv:1401.0300v50, 2 Nov 2026)
> **20.51.** Is it true that for every odd integer t > 3 there exists a finite non-abelian
> group G of odd order with exactly t conjugacy classes? — D. MacHale (20th Issue, 2022)

We pulled the v50 PDF with `pdftotext` and grepped it.
- The problem carries no asterisk (solved) and no sharp sign (unconfirmed AI solution).
- It is not in the Archive of solved problems.
- The index lists MacHale's problems as 16.59–63, 17.76–77, 20.51–52 and 21.88–89, with only 16.59 in the archive.
- The sister problem 20.52 (|G| − k(G) = 16m for every m) is also open.

The Lean statement is `FormalConjectures/Kourovka/20_51.lean` at FC commit 7efc6d1. It asks for a
finite non-abelian group G of odd order with `Nat.card (ConjClasses G) = t` for every odd t > 3. This
is faithful to the source.

## Literature and online search (arXiv, Google, MathOverflow, GitHub; 2020–2026)
- **arXiv:2608.03003**, B. Beyer de Ryke, "The solution to Kourovka problem 21.88" (2026). It shows
  that no odd-order group has commuting probability 1/17. It does not mention 20.51. Its tools are
  Burnside's congruence and the structure of groups with cp = 1/p.
- **Buckley–MacHale**, "Conjugate deficiency in finite groups", Irish Math. Soc. Bull. 71 (2013) 13–19.
  - The first version of this file said it "contains nothing on 20.51". **That was wrong**, as the
    audit (`audit/AUDIT.md` §7) caught.
  - Pp. 17–18 note k(C_q ⋊ C_p) = p + (q−1)/p.
  - Problem 7 asks whether every odd n > 3 is p + (q−1)/p with primes p | q−1. It reports
    "computer results" (Ch. van den Bosch, personal communication) for 3 < n < 10^7, and says a
    positive answer would settle MacHale's question, citing the 17th Kourovka edition.
  - Problem 7 taken literally is false (n = 21; see WRITEUP).
- **Left to Solve** (github.com/lefttosolve2/open-math-agents, 27–29 Nov 2026) has Lean
  reductions R1 and R2 of the FC statement:
  - every prime t > 3 is p + (q−1)/p ⇒ FC statement, via direct products and C_19 ⋊ C_3;
  - R2 generalises to fixed-point-free units of odd order on cyclic Z/N.
  - This predates our Lean reduction.
- **formal-conjectures** issue #8030 and PRs #8033 and #8053 (2026) only add the statement. The PR
  text notes the t = 5 witness C7 ⋊ C3 and the fact that k(G) is odd. No solution is claimed.
- **GitHub tracker** "Justus42/open-conjecture-targets" lists the problem as "not started".
- MathOverflow and Google turned up no thread or paper addressing 20.51.

## Conclusion
The problem is **open** as of 2026-11-29. Nothing we found settles it or claims to.
Novelty caveat: the following are **prior work** and not ours:
- the Frobenius family and its arithmetic reformulation (Buckley–MacHale 2013);
- verification up to 10^7 (van den Bosch, via Buckley–MacHale);
- the Lean reduction (Left to Solve).

What may be new:
- verification to much larger bounds, done twice;
- the norm-form/Iwaniec infinitude result;
- the density bound;
- the observation that BM Problem 7 fails literally;
- the prime-n verification to 10^10.
