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
- **Buckley–MacHale**, "Conjugate deficiency in finite groups", Irish Math. Soc. Bull. 71 (2013). It
  works on r(G) = |G| − k(G) and small values for odd order. It contains nothing on 20.51.
- **formal-conjectures** issue #8030 and PRs #8033 and #8053 (2026) only add the statement. The PR
  text notes the t = 5 witness C7 ⋊ C3 and the fact that k(G) is odd. No solution is claimed.
- **GitHub tracker** "Justus42/open-conjecture-targets" lists the problem as "not started".
- MathOverflow and Google turned up no thread or paper addressing 20.51.

## Conclusion
The problem is **open** as of 2026-11-29. Nothing we found settles it or claims to.
Novelty caveat: the Frobenius-group observation k(C_p ⋊ C_n) = n + (p−1)/n is classical. A
specialist may know a quick answer that has not been written down. The problem's appearance in 2022
suggests that MacHale did not.
