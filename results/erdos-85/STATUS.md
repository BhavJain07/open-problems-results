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
