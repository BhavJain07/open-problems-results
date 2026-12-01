# STATUS: NO PROGRESS (nothing new). Conjecture 1.1 is still open.

- Conj 1.1 is not proved here, and not proved anywhere we could find (STATUS_CHECK.md).
- What we obtained independently is all already claimed in prior work (github.com/samsonmaximus/theta-sum):
  - the upper bound |S(p)| ≤ (2/π²)p(log p+2)²;
  - the heuristic that S(p) = ½ p log p + lower order;
  - verification by computer. Ours covers all p ≤ 428251 (stopped early), theirs 6·10⁶.
- Possibly new, but minor and not novelty-checked: the exact Dedekind-sum identities (WRITEUP §2), in particular S(p) = 8 Σ_{j odd<p} s(j,2p) − 4 Σ_{j odd<p} s(j,p).
- Lean (formal/Formal/Berndt/S.lean, FC commit 7efc6d1b) contains:
  - the statement, as a `Prop`;
  - a proved reduction of the ℚ-floor to ℕ-division;
  - Conj 1.1 for odd primes k < 40, checked by kernel `decide`.
  It has no sorry and no native_decide.
- To fully solve the problem, the remaining work is an *explicit* version of the ½ p log p asymptotic with a threshold of at most about 10⁷. That would need effective short-Kloosterman bounds, or a new idea; see WRITEUP §4 for why naive absolute-value bounds fail.
