# Pallet loading (Cover IIIB): 158 previously uncertified instances closed

**Result.** Of the 683 Cover IIIB instances still listed without an optimality certificate on Lobato's page (http://lobato.it/packing/cover3.php; `CoverIIIB_updated.txt`, last updated 2009-02-11; re-fetched on 2026-12-07 and byte-identical to our 2026-12-06 copy), we prove that **158 have optimum = LB**, the value found by the Recursive Partitioning Algorithm (RPA) of Birgin, Lobato and Morabito. Every one of these instances had gap UB - LB = 1. Each instance comes with:

1. **An optimality proof.** We show that packing LB+1 boxes is impossible. The solver `bin/tilebb_cert` (exact memo, no hashing) emits a refutation trace. An independent checker, `bin/checkproof` (`src/checkproof.c`, about 200 lines), replays the trace and accepts it. The trace is streamed through a FIFO and never written to disk; `src/certify.sh` re-runs it on demand.
   - All 158 instances certify.
   - Total certification time is 490 s, and the slowest instance takes 17 s.
   - The largest trace has 24.1M events.
2. **A witness packing of LB boxes.** These are in `witnesses/L_W_l_w.txt` as lines `x y dx dy`. Each one is re-verified cell by cell by `src/gen_table.py`. All 158 have a verified witness. Most were found by `tilebb` or `tilebb4` at N = LB. The hardest 9 were assembled from guillotine pieces (`src/witness_guillotine.py`).

Of the 158 instances, 156 were never attempted in the 2008–09 CPLEX campaign. The other 2, (101,52,8,5) and (135,68,11,7), were listed as "solving".

## Method and what is trusted
- **Search** (`src/tilebb_v3.c` → `src/tilebb_cert.c`):
  - A first-empty-cell DFS over profile states (rows filled left to right).
  - At each state, the branches are a box in either orientation, or a unit waste cell, at the lowest cell of the minimum profile.
  - The total waste allowed is B = LW − (LB+1)·lw.
- **Pruning** uses three lower bounds on the remaining waste. They are recomputed from scratch by the checker at every pruned node:
  - Row bound: R − K_L(R) per row.
  - Column-run bound: r − K_W(r) per vertical run.
  - Barnes-type character bound: f(x,y) = ζ^x η^y, with ζ and η roots of unity whose sum over every box placement is zero, and |S_f(remaining)| ≤ remaining waste. This is evaluated in long double from the explicit waste-cell list, with a 1e-6 margin.
- **Memo**:
  - A memo hit is accepted only if the checker's own exact table holds an identical profile (or its y-mirror) that was refuted at waste ≤ the current waste.
  - The checker also checks that every closed node explored every applicable child.
- **Checker tests**:
  - It rejects all 60 random single-byte mutations or deletions of a valid trace.
  - It rejects a valid trace replayed with N−1 boxes (more budget).
  - It rejects incomplete traces from SAT runs.
- **Trusted base**: the checker source, plus the validity of the three bounds (standard). The checker is our own code, not DRAT/LRAT. An external SAT and DRAT toolchain build was not permitted in this environment.
- **Solver validation** (`runs/validation.jsonl`, 894 runs at 2M nodes each):
  - Test set: 160 instances with proven optimum (LB = UB) and 287 CPLEX-certified instances, each run at opt (expected SAT) and at opt+1 (expected UNSAT).
  - Outcome: 251 SAT and 225 UNSAT, all agreeing with expectation. 418 runs hit the node limit (UNKNOWN). **0 contradictions.**

## Status of all 683 open instances (`status.tsv`)
- Pass A ran `tilebb` at N = LB+1 with a 10M-node limit: **158 UNSAT** (all now certified), **525 unknown**, **0 SAT**.
- No instance was improved above LB.

## The L-approach / RPA conjecture
Birgin, Lobato and Morabito (JORS 2010) conjecture that their RPA "always finds optimal packings, as well as the L-approach" of Lins, Lins and Morabito (2003). The data says the following:
- On all 684 instances with LB < UB in the updated file, the published outputs (`dl/out/`) of the L-Algorithm alone, of the recursive five-block heuristic alone, and of the RPA all equal LB.
- Our 158 certificates therefore show that **the L-approach (and the five-block heuristic) is optimal on 158 more instances**. This is where the conjecture had never been checked: each instance was a candidate counterexample, because the heuristic value was 1 below the best upper bound.
- No counterexample was found:
  - Within Cover IIIB, a counterexample to either conjecture would have to be one of the remaining 525 gap-1 instances whose optimum is LB+1.
  - Our searches found no packing of LB+1 boxes in any of them.
  - This is weak evidence only, because the search is node-limited.
- Remaining Cover IIIB instances without a certificate: 683 − 158 = 525 by our count.
  - 27 of them were "solving" in 2009.
  - Lobato's page also marks (162,92,14,9) as solved. We do not count it as open.

## Novelty caveats
- Lobato's list has not changed since 2009, and a web search (2026-12-07) found no newer certification of Cover IIIB instances.
- **Marenco, Discrete Optimization 59 (2026)** reports closing "previously open" pallet instances. It is paywalled, so its instance list could not be diffed against ours. Do this before any publication claim.

## Files
- `closed.tsv`: the 158 instances with optimum, old UB, waste, 2009 status, and witness size.
- `status.tsv`: all 683 instances.
- `runs/cert.jsonl`: checker output per instance.
- `witnesses/`: the witness packings.
- `src/certify.sh L W l w N`: reproduces any certificate.

## Table of newly closed instances (optimum = LB; LB+1 refuted)
| L | W | l | w | optimum | old UB | waste at opt | CPLEX 2009 | witness boxes | cert s |
|---|---|---|---|---|---|---|---|---|---|
| 73 | 72 | 7 | 6 | 124 | 125 | 48 | notrun | 124 | 3.1 |
| 75 | 74 | 11 | 4 | 125 | 126 | 50 | notrun | 125 | 0.5 |
| 79 | 66 | 7 | 6 | 123 | 124 | 48 | notrun | 123 | 0.9 |
| 79 | 69 | 9 | 5 | 120 | 121 | 51 | notrun | 120 | 0.2 |
| 80 | 72 | 7 | 6 | 136 | 137 | 48 | notrun | 136 | 4.0 |
| 80 | 80 | 13 | 4 | 122 | 123 | 56 | notrun | 122 | 0.1 |
| 86 | 43 | 6 | 5 | 122 | 123 | 38 | notrun | 122 | 3.9 |
| 86 | 53 | 7 | 5 | 129 | 130 | 43 | notrun | 129 | 0.5 |
| 86 | 62 | 11 | 4 | 120 | 121 | 52 | notrun | 120 | 0.1 |
| 86 | 64 | 11 | 4 | 124 | 125 | 48 | notrun | 124 | 0.1 |
| 86 | 66 | 7 | 6 | 134 | 135 | 48 | notrun | 134 | 1.1 |
| 87 | 52 | 11 | 3 | 136 | 137 | 36 | notrun | 136 | 0.1 |
| 87 | 72 | 7 | 6 | 148 | 149 | 48 | notrun | 148 | 4.8 |
| 88 | 88 | 15 | 4 | 128 | 129 | 64 | notrun | 128 | 0.1 |
| 89 | 80 | 8 | 7 | 126 | 127 | 64 | notrun | 126 | 6.2 |
| 92 | 48 | 7 | 5 | 125 | 126 | 41 | notrun | 125 | 0.1 |
| 92 | 81 | 12 | 5 | 123 | 124 | 72 | notrun | 123 | 0.8 |
| 93 | 66 | 7 | 6 | 145 | 146 | 48 | notrun | 145 | 1.5 |
| 93 | 70 | 13 | 4 | 124 | 125 | 62 | notrun | 124 | 0.4 |
| 93 | 80 | 13 | 4 | 142 | 143 | 56 | notrun | 142 | 0.2 |
| 94 | 52 | 8 | 5 | 121 | 122 | 48 | notrun | 121 | 0.2 |
| 95 | 51 | 8 | 5 | 120 | 121 | 45 | notrun | 120 | 0.1 |
| 95 | 58 | 7 | 6 | 130 | 131 | 50 | notrun | 130 | 4.0 |
| 95 | 59 | 8 | 5 | 139 | 140 | 45 | notrun | 139 | 0.2 |
| 95 | 81 | 9 | 7 | 121 | 122 | 72 | notrun | 121 | 1.2 |
| 96 | 62 | 11 | 4 | 134 | 135 | 56 | notrun | 134 | 0.8 |
| 96 | 69 | 9 | 5 | 146 | 147 | 54 | notrun | 146 | 2.7 |
| 96 | 80 | 8 | 7 | 136 | 137 | 64 | notrun | 136 | 8.1 |
| 96 | 84 | 11 | 6 | 121 | 122 | 78 | notrun | 121 | 0.5 |
| 96 | 86 | 11 | 6 | 124 | 125 | 72 | notrun | 124 | 0.1 |
| 96 | 95 | 11 | 6 | 137 | 138 | 78 | notrun | 137 | 5.0 |
| 97 | 57 | 8 | 5 | 137 | 138 | 49 | notrun | 137 | 2.9 |
| 97 | 80 | 9 | 7 | 122 | 123 | 74 | notrun | 122 | 2.4 |
| 97 | 83 | 12 | 5 | 133 | 134 | 71 | notrun | 133 | 5.7 |
| 97 | 96 | 11 | 6 | 140 | 141 | 72 | notrun | 140 | 0.1 |
| 98 | 88 | 10 | 7 | 122 | 123 | 84 | notrun | 122 | 2.4 |
| 99 | 88 | 12 | 5 | 144 | 145 | 72 | notrun | 144 | 1.8 |
| 101 | 52 | 8 | 5 | 130 | 131 | 52 | solving | 130 | 2.3 |
| 108 | 80 | 9 | 7 | 136 | 137 | 72 | notrun | 136 | 0.7 |
| 108 | 87 | 9 | 7 | 148 | 149 | 72 | notrun | 148 | 2.0 |
| 108 | 94 | 13 | 6 | 129 | 130 | 90 | notrun | 129 | 1.2 |
| 108 | 95 | 12 | 7 | 121 | 122 | 96 | notrun | 121 | 1.0 |
| 108 | 96 | 14 | 5 | 147 | 148 | 78 | notrun | 147 | 0.2 |
| 109 | 108 | 12 | 7 | 139 | 140 | 96 | notrun | 139 | 7.2 |
| 110 | 79 | 10 | 7 | 123 | 124 | 80 | notrun | 123 | 0.8 |
| 110 | 86 | 10 | 7 | 134 | 135 | 80 | notrun | 134 | 1.7 |
| 110 | 89 | 11 | 7 | 126 | 127 | 88 | notrun | 126 | 1.3 |
| 110 | 93 | 10 | 7 | 145 | 146 | 80 | notrun | 145 | 3.4 |
| 110 | 96 | 11 | 7 | 136 | 137 | 88 | notrun | 136 | 2.5 |
| 110 | 103 | 11 | 7 | 146 | 147 | 88 | notrun | 146 | 4.2 |
| 112 | 62 | 11 | 5 | 125 | 126 | 69 | notrun | 125 | 7.8 |
| 112 | 75 | 13 | 5 | 128 | 129 | 80 | notrun | 128 | 1.5 |
| 112 | 77 | 14 | 5 | 122 | 123 | 84 | notrun | 122 | 11.0 |
| 112 | 103 | 11 | 8 | 130 | 131 | 96 | notrun | 130 | 0.2 |
| 114 | 78 | 9 | 7 | 140 | 141 | 72 | notrun | 140 | 0.7 |
| 114 | 112 | 11 | 8 | 144 | 145 | 96 | notrun | 144 | 0.4 |
| 116 | 108 | 12 | 7 | 148 | 149 | 96 | notrun | 148 | 9.7 |
| 117 | 69 | 13 | 5 | 123 | 124 | 78 | notrun | 123 | 2.1 |
| 117 | 74 | 13 | 5 | 132 | 133 | 78 | notrun | 132 | 4.5 |
| 117 | 92 | 12 | 7 | 127 | 128 | 96 | notrun | 127 | 0.2 |
| 118 | 84 | 11 | 6 | 149 | 150 | 78 | notrun | 149 | 1.2 |
| 120 | 82 | 13 | 6 | 125 | 126 | 90 | notrun | 125 | 0.4 |
| 120 | 95 | 13 | 6 | 145 | 146 | 90 | notrun | 145 | 1.5 |
| 121 | 66 | 12 | 5 | 132 | 133 | 66 | notrun | 132 | 0.2 |
| 121 | 69 | 12 | 5 | 138 | 139 | 69 | notrun | 138 | 0.6 |
| 121 | 80 | 14 | 5 | 137 | 138 | 90 | notrun | 137 | 7.2 |
| 121 | 105 | 18 | 5 | 140 | 141 | 105 | notrun | 140 | 0.5 |
| 123 | 64 | 12 | 5 | 130 | 131 | 72 | notrun | 130 | 0.2 |
| 123 | 79 | 11 | 7 | 125 | 126 | 92 | notrun | 125 | 5.3 |
| 124 | 79 | 11 | 7 | 126 | 127 | 94 | notrun | 126 | 12.3 |
| 125 | 111 | 11 | 9 | 139 | 140 | 114 | notrun | 139 | 6.6 |
| 126 | 100 | 11 | 8 | 142 | 143 | 104 | notrun | 142 | 17.2 |
| 127 | 73 | 9 | 7 | 146 | 147 | 73 | notrun | 146 | 3.0 |
| 128 | 84 | 11 | 8 | 121 | 122 | 104 | notrun | 121 | 1.1 |
| 128 | 95 | 11 | 8 | 137 | 138 | 104 | notrun | 137 | 3.7 |
| 128 | 100 | 13 | 8 | 122 | 123 | 112 | notrun | 122 | 0.1 |
| 128 | 110 | 19 | 5 | 147 | 148 | 115 | notrun | 147 | 2.5 |
| 128 | 113 | 13 | 8 | 138 | 139 | 112 | notrun | 138 | 0.2 |
| 129 | 84 | 11 | 8 | 122 | 123 | 100 | notrun | 122 | 0.5 |
| 131 | 95 | 12 | 7 | 147 | 148 | 97 | notrun | 147 | 5.7 |
| 132 | 99 | 17 | 6 | 127 | 128 | 114 | notrun | 127 | 0.2 |
| 132 | 116 | 17 | 6 | 149 | 150 | 114 | notrun | 149 | 0.7 |
| 134 | 94 | 11 | 8 | 142 | 143 | 100 | notrun | 142 | 0.4 |
| 135 | 68 | 11 | 7 | 118 | 119 | 94 | solving | 118 | 2.7 |
| 135 | 81 | 13 | 6 | 139 | 140 | 93 | notrun | 139 | 7.1 |
| 135 | 91 | 11 | 9 | 123 | 124 | 108 | notrun | 123 | 0.1 |
| 135 | 102 | 11 | 9 | 138 | 139 | 108 | notrun | 138 | 0.1 |
| 135 | 105 | 11 | 9 | 142 | 143 | 117 | notrun | 142 | 4.2 |
| 136 | 79 | 11 | 8 | 121 | 122 | 96 | notrun | 121 | 0.1 |
| 136 | 90 | 11 | 8 | 138 | 139 | 96 | notrun | 138 | 0.1 |
| 136 | 95 | 13 | 8 | 123 | 124 | 128 | notrun | 123 | 2.4 |
| 136 | 108 | 13 | 8 | 140 | 141 | 128 | notrun | 140 | 8.4 |
| 137 | 76 | 11 | 7 | 134 | 135 | 94 | notrun | 134 | 7.8 |
| 138 | 76 | 11 | 7 | 135 | 136 | 93 | notrun | 135 | 8.9 |
| 141 | 82 | 11 | 7 | 149 | 150 | 89 | notrun | 149 | 1.8 |
| 144 | 73 | 12 | 7 | 124 | 125 | 96 | notrun | 124 | 0.4 |
| 144 | 80 | 12 | 7 | 136 | 137 | 96 | notrun | 136 | 0.6 |
| 144 | 87 | 12 | 7 | 148 | 149 | 96 | notrun | 148 | 1.1 |
| 144 | 95 | 16 | 7 | 121 | 122 | 128 | notrun | 121 | 0.9 |
| 144 | 102 | 16 | 7 | 130 | 131 | 128 | notrun | 130 | 1.4 |
| 144 | 109 | 16 | 7 | 139 | 140 | 128 | notrun | 139 | 2.1 |
| 144 | 116 | 16 | 7 | 148 | 149 | 128 | notrun | 148 | 3.5 |
| 145 | 76 | 11 | 7 | 142 | 143 | 86 | notrun | 142 | 0.3 |
| 146 | 92 | 13 | 8 | 128 | 129 | 120 | notrun | 128 | 1.5 |
| 146 | 102 | 13 | 8 | 142 | 143 | 124 | notrun | 142 | 2.8 |
| 148 | 75 | 11 | 7 | 143 | 144 | 89 | notrun | 143 | 0.6 |
| 149 | 131 | 13 | 10 | 149 | 150 | 149 | notrun | 149 | 5.3 |
| 150 | 84 | 11 | 8 | 142 | 143 | 104 | notrun | 142 | 1.7 |
| 150 | 98 | 17 | 6 | 143 | 144 | 114 | notrun | 143 | 0.2 |
| 150 | 112 | 13 | 10 | 128 | 129 | 160 | notrun | 128 | 10.4 |
| 151 | 83 | 12 | 7 | 148 | 149 | 101 | notrun | 148 | 12.4 |
| 151 | 84 | 11 | 8 | 143 | 144 | 100 | notrun | 143 | 0.5 |
| 151 | 129 | 19 | 8 | 127 | 128 | 175 | notrun | 127 | 11.6 |
| 152 | 89 | 13 | 8 | 129 | 130 | 112 | notrun | 129 | 0.1 |
| 152 | 101 | 13 | 9 | 130 | 131 | 142 | notrun | 130 | 5.5 |
| 152 | 102 | 13 | 8 | 148 | 149 | 112 | notrun | 148 | 0.1 |
| 153 | 101 | 13 | 9 | 131 | 132 | 126 | notrun | 131 | 0.1 |
| 153 | 111 | 13 | 9 | 144 | 145 | 135 | notrun | 144 | 3.4 |
| 153 | 114 | 13 | 9 | 148 | 149 | 126 | notrun | 148 | 0.1 |
| 153 | 133 | 14 | 11 | 131 | 132 | 175 | notrun | 131 | 6.2 |
| 154 | 98 | 13 | 8 | 144 | 145 | 116 | notrun | 144 | 0.2 |
| 156 | 106 | 13 | 10 | 126 | 127 | 156 | notrun | 126 | 2.8 |
| 156 | 116 | 13 | 10 | 138 | 139 | 156 | notrun | 138 | 6.5 |
| 157 | 97 | 13 | 9 | 129 | 130 | 136 | notrun | 129 | 3.9 |
| 160 | 95 | 13 | 8 | 145 | 146 | 120 | notrun | 145 | 0.6 |
| 160 | 109 | 13 | 10 | 133 | 134 | 150 | notrun | 133 | 0.8 |
| 160 | 122 | 13 | 10 | 149 | 150 | 150 | notrun | 149 | 2.3 |
| 164 | 144 | 15 | 11 | 142 | 143 | 186 | notrun | 142 | 4.5 |
| 165 | 84 | 13 | 8 | 132 | 133 | 132 | notrun | 132 | 5.0 |
| 165 | 89 | 13 | 8 | 140 | 141 | 125 | notrun | 140 | 2.1 |
| 167 | 105 | 14 | 9 | 138 | 139 | 147 | notrun | 138 | 6.4 |
| 168 | 100 | 17 | 7 | 140 | 141 | 140 | notrun | 140 | 7.5 |
| 168 | 111 | 19 | 7 | 139 | 140 | 161 | notrun | 139 | 10.3 |
| 171 | 101 | 14 | 9 | 136 | 137 | 135 | notrun | 136 | 0.1 |
| 175 | 93 | 13 | 9 | 138 | 139 | 129 | notrun | 138 | 0.2 |
| 176 | 99 | 15 | 8 | 144 | 145 | 144 | notrun | 144 | 1.0 |
| 176 | 105 | 13 | 10 | 141 | 142 | 150 | notrun | 141 | 1.6 |
| 176 | 113 | 16 | 9 | 137 | 138 | 160 | notrun | 137 | 0.4 |
| 176 | 122 | 16 | 9 | 148 | 149 | 160 | notrun | 148 | 0.7 |
| 177 | 92 | 14 | 9 | 128 | 129 | 156 | notrun | 128 | 10.9 |
| 180 | 96 | 18 | 7 | 136 | 137 | 144 | notrun | 136 | 2.9 |
| 180 | 103 | 18 | 7 | 146 | 147 | 144 | notrun | 146 | 5.8 |
| 180 | 106 | 23 | 6 | 137 | 138 | 174 | notrun | 137 | 7.7 |
| 185 | 113 | 16 | 9 | 144 | 145 | 169 | notrun | 144 | 9.8 |
| 188 | 111 | 21 | 8 | 123 | 124 | 204 | notrun | 123 | 16.5 |
| 188 | 119 | 21 | 8 | 132 | 133 | 196 | notrun | 132 | 7.2 |
| 189 | 109 | 16 | 9 | 142 | 143 | 153 | notrun | 142 | 0.1 |
| 190 | 102 | 13 | 10 | 148 | 149 | 140 | notrun | 148 | 0.1 |
| 195 | 105 | 13 | 11 | 142 | 143 | 169 | notrun | 142 | 12.5 |
| 198 | 107 | 13 | 11 | 147 | 148 | 165 | notrun | 147 | 5.7 |
| 198 | 111 | 15 | 11 | 132 | 133 | 198 | notrun | 132 | 5.3 |
| 200 | 122 | 21 | 8 | 144 | 145 | 208 | notrun | 144 | 7.6 |
| 207 | 109 | 23 | 7 | 139 | 140 | 184 | notrun | 139 | 4.6 |
| 207 | 116 | 23 | 7 | 148 | 149 | 184 | notrun | 148 | 7.5 |
| 208 | 114 | 21 | 8 | 140 | 141 | 192 | notrun | 140 | 0.7 |
| 224 | 114 | 16 | 11 | 144 | 145 | 192 | notrun | 144 | 0.3 |
| 234 | 127 | 18 | 11 | 149 | 150 | 216 | notrun | 149 | 0.4 |
| 242 | 128 | 19 | 11 | 147 | 148 | 253 | notrun | 147 | 6.6 |
