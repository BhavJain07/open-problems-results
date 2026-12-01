# STATUS: NO PROGRESS on the question (PARTIAL infrastructure and negative data)

**Problem.** Dobrynin, arXiv:2611.09416: is there a connected G ≇ C₁₁ with Šoltés fraction R₀(G) > 4/5?

- **Status check (2026-11-30): OPEN.** Checked AFTD (OP-1320 open, no links), lefttosolve2 (nothing), GitHub, Zenodo, arXiv and MathOverflow. Details are in STATUS_CHECK.md.

**Result.** No graph with R₀ > 4/5 was found in about 6 hours on 2 threads. We have:

- **Exhaustive n ≤ 9:** at most 2 Šoltés vertices, so no example there.
- **Hub gadgets over arc-transitive bases** (single orbit of ports, R₀ = d/(d+1) if the ports are Šoltés): the closest are PG(2,4) with Δ_port = +99 (n = 252) and W(5) with Δ_port = +144 (n = 2184). W(4) gives −885. No configuration hits 0.
- **Two-orbit near misses:** W(5) gives (996, −20) and PG(2,4) gives (90, −30). No configuration has a Šoltés orbit larger than 4n/5.
- **Orbital-union lotteries:** run on the PG(2,4) gadget group (all 25,136 invariant graphs with ≤ 8000 edges), the PG(2,5) and W(4) gadget groups, and on the vertex-transitive arc graphs A(W(2)), A(PG(2,3)), A(O₄), A(W(3)). No hit. A vertex-transitive hit would have been a Šoltés graph.
- **Generic Cayley, coset, Haar and circulant bases:** Δ_port ≫ 0, because they are not tree-like enough.
- **Obstructions identified:** symmetric modifications are coarse; Cambie's pendant-tree tuning only fixes the far BFS layer; serial ports cannot both be Šoltés. See WRITEUP §2e.

**Lean** (formal/Formal/Soltes/; standard axioms, no sorry, no native_decide):

- `Basic.lean`: the faithful `Soltes.OpenQuestion` (stated, not proved), plus the distance-certificate lemmas.
- `C11.lean`: `soltesCount (cycleGraph 11) = 11`, a sanity check of the definitions.
- `Formal.lean` was not edited (outside scope). Add the two imports to include them in the library build.

**Cleanup:** the .venv, the downloaded nauty tarball (never built) and the AFTD/lefttosolve2 archives were deleted. No processes are left running.
