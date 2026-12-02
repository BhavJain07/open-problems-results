PARTIAL — NEW certified range n ≤ 25 (vertex form; audited CONFIRMED 2026-11-30; n=24,25 use Bazgan–Li–Woźniak Thm 4 for P12)

**PARTIAL.** New certified finite range: the vertex form holds for **all n ≤ 25**. For n ≤ 23 this
uses SAT only. For n = 24 and 25 (m = 12) it uses SAT for 550 of the 551 trees and one cited theorem
for the path P12.

- **m = 12 (2026-11-30):** 550 of 551 trees on 12 vertices are fully certified. Every tree except
  P12 has check_avoid OK, cake_lpr VERIFIED UNSAT and drat-trim VERIFIED, with zero failures (see
  `runs/cert_m12.jsonl`; 556 rows, 6 duplicates from a restart).
  - P12 (tree 0): CEGAR did not converge, reaching 5.72M clauses after 4 h. A proof would not fit on
    this machine's disk. P12 is covered instead by Bazgan–Li–Woźniak, J. Graph Theory 34 (2000),
    Thm 4: at least n/2 vertices of degree ≥ k imply a path of length ≥ k. Take n = 24, k = 12.
  - Cost: about 3.2 CPU-h of CEGAR, 6 CPU-h of proof generation and 3 CPU-h of proof checking.
    LRAT totalled 12.4 GB, all transient.
  - T1 and T3 encoding tests pass at m = 12 (`runs/validate_m12.log`). The tree list matches
    networkx at k = 12.
- **m = 13 (n = 26, 27): STOPPED, partial, does not extend the claim (2026-12-01).**
  - Of the 1301 trees on 13 vertices, **71 are fully dual-verified**: trees **1227–1290, 1292–1294
    and 1297–1300**. All rows in `runs/cert_m13.jsonl` are OK, with zero failures. Every row records
    K = 5000 and cegar sha256 `85e4b833…`. Reference clause files are in `runs/m13/t<i>.avoid.gz`.
  - **Not certified:** the other 1229 non-path trees, 0–1226, 1291, 1295 and 1296. The path
    **P13 is tree 5**, not tree 0. It is covered by Bazgan–Li–Woźniak Thm 4 with n = 26, k = 13,
    which gives a path with ≥ 13 edges, i.e. ≥ 14 vertices, which contains P13 (12 edges).
  - **Why stopped:** m = 13 is infeasible in about 12 h on this machine.
    - Even the easiest, star-like m = 13 trees need up to 479k avoidance clauses (tree 1227),
      about 5× comparable m = 12 trees. The hard m = 12 trees already needed 1.3–1.5M clauses,
      and P12 failed to converge at 5.7M.
    - The shared machine ran at load 47–136 on 11 cores. It also rebooted once, and swap growth
      from other workloads pushed free disk to 1.9 GB.
  - **New tooling.** The streaming pipeline (`src/pipeline_s.sh`, `src/certify_s.sh`) sends proofs
    through FIFOs into cake_lpr and drat-trim, so there is no proof or CNF file on disk. It was
    checked to reproduce the m = 12 hashes byte for byte.
    - `src/diskwatch.sh` pauses our workers when free disk falls below 4.3 GB.
    - Provenance and binary hashes are in `runs/m13_build.txt`. That includes a check that
      cegar.cpp rebuilt from source gives byte-identical clause files.
    - T3 passes at m = 13 (`runs/validate_m13.log`). The tree list matches networkx (1301).
  - **Incident:** the first version of the watchdog matched another job that uses this project's
    venv Python, and paused it for about 8 minutes (18:43–18:51). The pattern is now anchored to
    our own executables.
- **Prior frontier:** n ≤ 19 (Rafik, Zenodo 21348157). n ≤ 21 by Marshall (GitHub
  LeeMarshall1113/ai-math-results, Oct 2026, LRAT + cake_lpr, partly via cited theorems) and by a
  claim from J. Land (forum comment, Jul 2026, no artefacts). Nothing beyond n = 21 was found on the
  site, forum, GitHub, Zenodo or arXiv (2026-11-29).
- **Certificates:** 434 per-tree CNFs (m = 3–11) plus 550 (m = 12). Each has avoidance clauses
  checked by an independent checker, an UNSAT proof from CaDiCaL as LRAT verified by cake_lpr, and a
  second proof from kissat as DRAT verified by drat-trim. Hashes are in `runs/cert_m*.jsonl` and
  `runs/drat_m*.jsonl`. At m = 12 both proof paths are in `cert_m12.jsonl`.
- **Lean:** `formal/Formal/Erdos/E580.lean` contains the statement, the step from n = 2m to 2m+1,
  and the cases n ≤ 3. It uses standard axioms only. The SAT part is not formalised.
- **Trust base:** the pen-and-paper Lemmas 2–4 in WRITEUP.md, the base encoding (validated by
  tests), check_avoid.py, cake_lpr, and the tree list (cross-checked with networkx). For n = 24 and
  25 only, it also includes BLW Theorem 4 applied to P12.
- **Open follow-ups:** a SAT-only P12 certificate, which needs a path-specific reduction. m = 13
  needs either a stronger reduction for path-like trees or a dedicated, unloaded machine (likely
  days of CPU time).
- **Not public. Needs an adversarial audit** before any outward step.
