PARTIAL

Erdős #85 is still open; this is a partial result.

**NEW: f(46) = 7**, equivalently **R(C4, K_{1,39}) = 46** (previously listed as 46–47 in DS1.18 and Boza 2409.12770 v2).
- Proof: a hand argument (LEMMA.md, "Round 2: … n = 46") plus two certificates, both checked by drat-trim:
  - the t=2 case;
  - the t=3 case (279 MB proof, sha256 d3458ebb…).
- Certificates and hashes are in `results/cert46/`.
- This value does not break monotonicity, because f(45) = f(46) = f(47) = 7.

**f(49): still open.**
- Settled: a graph with two or more degree-8 vertices is impossible (round 1, all cases certified).
- Exactly one degree-8 vertex: 126 cases. 52 are certified UNSAT (streamed LRAT via lrat-check, or DRAT via drat-trim). The rest, which have high block-matching sizes and include the core 22222222, are only partly done.
- `scripts/audit49.py` prints the current state.

**f(51), f(53): still open.** No witness was found in the symmetric and polarity-graph searches.

Status check on 2026-12-02: all of these values were still open before this work (STATUS_CHECK.md).

Progress update 2026-12-03 08:40: f(49) s=1 cases certified 100/126 (resumable scheduler `scripts/sched49.sh` + `scripts/adapt2.py`, checkpointed in results/cert49/<m>/adapt/; audit: `scripts/audit49.py` -> results/cert49/AUDIT.txt).
Note on direction: if ALL remaining cases are UNSAT then there is no C4-free 49-vertex graph with delta>=7, i.e. f(49)=7 and R(C4,K_{1,42})=49 (and f(48)=8 > f(49)=7, a small non-monotonicity); a SAT witness would give f(49)=8, R(C4,K_{1,42})=50.
