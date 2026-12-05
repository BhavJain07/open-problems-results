# Audit plan for f(49) = 7, i.e. R(C4, K_{1,42}) = 49

Run this plan only after the run has finished: `scripts/audit49.py` prints `certified 126 / 126`, and no scheduler or solver is still running.
The paper text to be audited is `paper/f49_draft.tex`; its lemma names are used below.
All commands are run from `open-problems/erdos-85/`. `PY=tools/venv/bin/python`.

Cost tags:
- **[light]**: seconds to a few minutes on one core.
- **[medium]**: up to about 2 CPU-hours.
- **[HEAVY]**: many CPU-hours, or GBs of temporary disk.

## The chain being audited

| # | Claim | Evidence | Machine-checked? |
|---|---|---|---|
| 1 | Δ = 8; a degree-8 vertex has a rigid neighbourhood; s is odd (Lemma 49count). | hand proof | no |
| 2 | The block facts (a)–(d) and the slot condition (Lemma 49cons). | hand proof | no |
| 3 | If s ≥ 3, some relabelling satisfies F_A (Lemma 49A: S1, S3, S4, W, S5). | hand proof | no (no positive control exists for the `--s3` variant) |
| 4 | F_A = `gen.py 49 7 --mode rigid --symbreak --s3 --slots` encodes exactly those facts. | generator review | byte-reproducible (sha 6323c9d2…) |
| 5 | The 26 cubes cover F_A. | complement check, kissat + drat-trim | yes (DRAT) |
| 6 | F_A ∧ cube is UNSAT for all 26 cubes. | `results/cert/s3/results.txt` | yes (DRAT, proofs deleted) |
| 7 | If s = 1, G lies in S_m for one of the 126 orbit representatives (Lemma 49B). | hand proof + orbit count | count: yes (step 2) |
| 8 | Every listed g preserves S_m (Lemma 49inv), so lex-leader is sound (Prop. 49sound). | hand proof | mechanical check, step 3b |
| 9 | F_m = `gen49.py --mvec m --sym` encodes exactly S_m + slot clauses + lex constraints. | generator review | hashes reproduce (step 4); no independent generator yet |
| 10 | Every F_m is UNSAT: a direct record, an adaptive tree, or CNC. | `results/cert49/<m>/…` | each record checked by lrat-check or drat-trim *at run time*; proofs not kept |
| 11 | Lower bound: a 7-regular C4-free graph on 48 vertices; R(C4, K_{1,43}) = 51. | `results/aut/G_48_3-0.txt`; Boza table | yes (verify.py) / literature |

## Gaps known before this audit

These are what steps 4–10 are meant to close or document.

- **G1. Proofs are not archived.** LRAT proofs were streamed through a FIFO and never stored, and DRAT proofs were deleted. Each certificate is therefore a log: the cube, the checker's verdict and the time. It can be re-checked only by re-running the solver (step 7, or a full re-run).
- **G2. Hash provenance.** The scheduler rewrites `cnf_sha256.txt` each time it (re)starts a case; it is not written per record. The four CNC cases (22222222, 22222221, 22222211, 22222121) ran their lookahead, coverage and kissat leaves on 2026-12-02 between 09:09 and 11:45. That is before `gen49.py` was first committed (2026-12-02 17:29). `results/cert49/summary.txt` contains only `ALLDONE`, so the CNC hash lines that `case49.sh` would have written were never recorded. Mitigation so far:
  - all 123 existing `cnf_sha256.txt` files are identical at commits df3bf9b5 and 76ba9cb8;
  - `gen49.py` is unchanged in git;
  - on 2026-12-04, regenerating all 123 cases with the current `gen49.py` reproduced every recorded hash.

  Step 5 closes the remaining part of this gap.
- **G3. Provenance of the s ≥ 3 inputs was not recorded.** It is now reconstructed:
  - `results/r49_s3.cnf` is byte-identical to `gen.py 49 7 --mode rigid --symbreak --s3 --slots` (sha 6323c9d2…f51e; gen.py sha 40bcc041…);
  - `results/cubes49_s3.txt` is byte-identical to `cubes.py 7 --s3` (sha ab08a091…; no `--orbit`).

  There is no `hashes.txt` in `results/cert/`.
- **G4. No positive control for the s ≥ 3 normalisation.** `canon_test.py` tests the round-1 normalisation, which includes S2, not the `--s3` variant (W instead of S2).
- **G5. The n = 49 positive controls are unarchived.** WRITEUP.md reports 22/22 passes of `test46_sym.py` in n = 49 mode, but there are no logs.
- **G6. Substring bug in `audit49.py`.** It accepts a CNC coverage line if `'VERIFIED' in comp`, and that also matches `NOTVERIFIED`. The current files are fine, since all four say `exit=20 … VERIFIED`. Fix: `re.search(r'exit=20\b.*(^|\s)VERIFIED\b', line)`. `stats49.py` already does this.
- **G7. Records from an aborted run.** `results/cert49/22222222/adapt/nodes.txt` starts with 19 kissat/DRAT records from that run (README.txt says to ignore them), and `audit49.py` does not exclude them. `stats49.py` checks that no certificate uses them (it reports 0 such uses).
- **G8. Time-outs are not logged.** `adapt2.py` does not log the time spent in the time-out that precedes each split, so CPU totals are lower bounds plus an estimate.
- **G9. Legacy format in one case.** Case 11111110 uses the legacy `adapt.py` children format (`nid | cube`). `audit49.py` accepts it via the "DONE with no FAILED" rule. `stats49.py` instead rebuilds its tree by matching nid and cube containment, and finds it resolved.
- **G10. No formal verification.** lrat-check and drat-trim are unverified C programs. Optionally, step 11 re-checks a sample with a verified checker.

## Checklist

### 0. Preconditions and freeze [light]
```sh
pgrep -fl 'sched49|adapt2|adapt.py|cadical|kissat|lrat-check|drat-trim'   # expect nothing
ls -d results/cert49/*/.lock results/cert49/SAT_FOUND 2>/dev/null           # expect nothing
$PY scripts/audit49.py                                                      # expect exactly: certified 126 / 126
git status --short results/cert49 | head                                    # commit the final records first
git rev-parse HEAD > /tmp/audit49_commit.txt
```

### 1. Manifest of the audited records [light]
```sh
find results/cert49 results/cert results/mvec_reps.txt results/r49_s3.cnf results/cubes49_s3.txt -type f \
  | sort | xargs shasum -a 256 > /tmp/audit49_manifest.txt
shasum -a 256 scripts/{gen.py,gen49.py,cubes.py,lacube.py,adapt.py,adapt2.py,case49.sh,run_cube.sh,complement_check.sh,audit49.py,stats49.py} \
  >> /tmp/audit49_manifest.txt
```
Reference values from 2026-12-04:
- gen.py 40bcc041…
- gen49.py dc462eff…
- cubes.py a4257144…
- adapt2.py a9af355d…
- lacube.py 2aad2acb…
- mvec_reps.txt 83af98f5…

### 2. Re-derive the case list independently [light]
Write your own version if possible. Reference:
```sh
$PY - <<'EOF'
import itertools, os
reps = [l.strip() for l in open('results/mvec_reps.txt') if l.strip()]
G = []
for pp in itertools.permutations(range(4)):
    for fl in itertools.product([0, 1], repeat=4):
        G.append([2 * pp[b // 2] + ((b % 2) ^ fl[b // 2]) for b in range(8)])   # block b -> G[b]
def canon(v):
    best = None
    for g in G:
        w = [0] * 8
        for b in range(8): w[g[b]] = v[b]
        t = ''.join(map(str, w)); best = t if best is None or t > best else best
    return best
orb = {canon(v) for v in itertools.product(range(3), repeat=8)}
print(len(orb), orb == set(reps), len(reps) == len(set(reps)),
      all(os.path.isdir('results/cert49/' + m) for m in reps))   # expect: 126 True True True
EOF
```
Also check by hand that the orbits of {0,1,2}^8 under the order-384 group biject with multisets of 4 unordered pairs from {0,1,2}, giving C(6+3,4) = 126.

### 3. Hand proofs and symmetry-breaking soundness [human]
- (a) Read Lemmas 49count, 49cons, 49A, 49B, 49inv and Proposition 49sound in `paper/f49_draft.tex`. Points to check:
  - Lemma 49A: in step 4, the moves fix B_0 and B_1 pointwise and map B_j[t] to B_j'[t]. In step 5, nothing earlier depends on the internal order of B_1.
  - In Lemma 49A, w ∉ N(0), because the neighbours of a degree-8 vertex have degree 7.
  - In Lemma 49B, the degree-exactly-7 constraint for vertices 1..48 is justified only by s = 1.
  - Lemma 49inv: the stabiliser condition in `gen49.py` is `mv[(g[blocks[b][0]]-9)//5] == mv[b]`. For m_b = 1 the in-block permutations must preserve the edge {B[0],B[1]} only.
- (b) Compare the encodings with the code:
  - `gen49.py` `lex_le`: the clauses are `e∧X→Y`, `e∧X∧Y→e'` and `e∧¬X∧¬Y→e'`. The auxiliary-variable keys `('lx', len(cl)[, i])` are unique, because `len(cl)` strictly increases between creations.
  - `gen.py` `lex_geq` and the S1/S3/S4/S5 blocks, and the `--s3` fixes.
  - The C4 clauses: three cyclic orders per 4-set.
- (b′) **Mechanical check of Lemma 49inv** [light-medium, about 3 s per case, about 7 min in total]. For every listed g it checks that g fixes 0 and maps every pair with a prescribed value to a pair with the same prescribed value; that the number of permutations is the stabiliser size minus 1 plus the in-block count; and that the variable order is the documented one:
  ```sh
  $PY scripts/check_group49.py $(cat results/mvec_reps.txt) | tail -3   # expect: ALL OK
  ```
  (Tested on 00000000, 21212121, 22222222 and 11111110 on 2026-12-04: ALL OK.)
- (c) Confirm that the counting argument also explains why the s ≥ 3 CNF uses only deg ≥ 7, with no upper bound. That is sound because it only weakens the formula.

### 4. Re-hash every formula [medium: about 3 s × 126 on one core; about 0.3 GB of temporary disk at a time]
```sh
for m in $(cat results/mvec_reps.txt); do
  $PY scripts/gen49.py --mvec $m --sym -o /tmp/F.cnf 2>/dev/null
  h=$(shasum -a 256 /tmp/F.cnf | cut -c1-64)
  [ "$h" = "$(cat results/cert49/$m/cnf_sha256.txt)" ] && echo OK $m || echo MISMATCH $m
done | grep -c '^OK'                                                  # expect 126
rm -f /tmp/F.cnf
$PY scripts/gen.py 49 7 --mode rigid --symbreak --s3 --slots -o /tmp/s3.cnf && cmp /tmp/s3.cnf results/r49_s3.cnf && echo s3-cnf-OK
$PY scripts/cubes.py 7 --s3 2>/dev/null | cmp - results/cubes49_s3.txt && echo s3-cubes-OK
```
On 2026-12-04, 123/123 existing hashes and both s ≥ 3 files reproduced.
Recommended: add `results/cert/hashes.txt` with these hashes and the two commands, as for cert46.

### 5. Re-check the coverage of the CNC cases and of s ≥ 3 against fresh formulas [light-medium: kissat + drat-trim, seconds each]
This closes G2 for the coverage part. The leaves are covered in step 7, which includes CNC leaves and all four CNC coverage statements.
```sh
: > /tmp/cover_recheck.txt
for m in 22222222 22222221 22222211 22222121; do
  $PY scripts/gen49.py --mvec $m --sym -o /tmp/F_$m.cnf 2>/dev/null
  [ "$(shasum -a 256 /tmp/F_$m.cnf | cut -c1-64)" = "$(cat results/cert49/$m/cnf_sha256.txt)" ] || echo "HASH MISMATCH $m"
  bash scripts/complement_check.sh /tmp/F_$m.cnf results/cert49/$m/leaves.txt /tmp/cover_recheck.txt
  rm -f /tmp/F_$m.cnf
done
bash scripts/complement_check.sh results/r49_s3.cnf results/cubes49_s3.txt /tmp/cover_recheck.txt
cat /tmp/cover_recheck.txt     # expect 5 lines, each 'exit=20 ... VERIFIED' (not NOTVERIFIED)
```

### 6. Integrity of the records [light]
```sh
$PY scripts/audit49.py                                    # certified 126 / 126
$PY scripts/stats49.py --per-case > /tmp/stats49.txt
grep -E '^s=1|integrity|aborted' /tmp/stats49.txt         # 126/126, 'integrity problems: 0'
ls results/cert49/*/adapt/SAT_* results/cert49/*/SAT_* 2>/dev/null                    # nothing
grep -l -E 'NOTVERIFIED|FAILED|(^| )SAT ' results/cert49/*/adapt/nodes.txt            # nothing
grep -H . results/cert49/*/complement.txt                                             # 4 x 'exit=20 ... VERIFIED'
for f in results/cert49/*/adapt/nodes.txt results/cert49/*/adapt/children.txt; do
  [ -z "$(tail -c1 "$f")" ] || echo "no final newline (truncated?): $f"; done          # nothing
awk -F'|' 'NF!=2 && !/^DONE/ {print FILENAME": "FNR}' results/cert49/*/adapt/nodes.txt | head   # nothing
grep -c -v '||' results/cert49/*/adapt/children.txt | grep -v ':0$'                  # only 11111110 (legacy format)
for m in 22222222 22222221 22222211 22222121; do d=results/cert49/$m
  echo $m leaves=$(grep -vc '^c' $d/leaves.txt) results=$(wc -l < $d/results.txt) \
     dup=$(awk '{print $1}' $d/results.txt | sort -n | uniq -d | wc -l) \
     nonVER=$(awk '$2!=20 || $4 !~ /^VERIFIED/' $d/results.txt | wc -l); done          # dup=0 nonVER=0
```
Also check by hand:
- (i) `leaves.txt` is older than the first `results.txt` record and was never regenerated. The mtimes on 2026-12-04 were leaves 09:09–09:12 and results 09:56–11:45 on 2026-12-02. The results index line i+1 of `leaves.txt`.
- (ii) `audit49.py` and `stats49.py` list the same certified set.
- (iii) Fix G6 in `audit49.py`, or confirm by the `grep` above that it does not matter.

### 7. Spot re-verification from scratch [HEAVY]
`stats49.py --list-used` lists every record used by a certificate (on 2026-12-04, at 121/126: 37,991 LRAT leaves, 615 LRAT coverage records, 1,604 DRAT CNC leaves and 3 CNC coverage records). `recheck49.py` then does the following for each selected record:
- regenerates F_m and compares it with `cnf_sha256.txt`;
- rebuilds the exact formula (F_m + cube units, plus the negated children for coverage records);
- solves it with CaDiCaL, writing the LRAT proof to disk, and checks it with lrat-check, not streamed;
- with `--second`, also solves it with kissat and checks with drat-trim.

The default selection is every coverage record (cheap, about 0.1 h), 300 random leaves (seed 20261204) and the 20 slowest leaves.
```sh
$PY scripts/stats49.py --list-used > /tmp/used.jsonl
$PY scripts/recheck49.py /tmp/used.jsonl /tmp/recheck --all-coverage --sample 300 --top 20 --dry-run   # inspect selection
$PY scripts/recheck49.py /tmp/used.jsonl /tmp/recheck --all-coverage --sample 300 --top 20 --second
awk -F'\t' '$7!="VERIFIED" || (NF>8 && $9!="VERIFIED")' /tmp/recheck/recheck.tsv                     # expect nothing
```
Cost:
- The 20 slowest leaves alone take about 2 × 20 × 600 s.
- The 300 random leaves take about 2 × 300 × 13 s on average.
- Expect 6–10 CPU-hours in total, sequentially.
- LRAT files of slow nodes can be several GB, so keep at least 50 GB free; each proof is deleted after checking.
- To parallelise, split `/tmp/used.jsonl` into chunks and use one output directory per chunk.

For a full re-verification, use `--sample 1000000 --top 0 --all-coverage`. That takes about 150–250 CPU-hours (the logged solve+check time of the used records is 141.7 h for LRAT plus 5.5 h for DRAT, at 121/126).

Pick a fresh `--seed` that the authors did not choose, e.g. derived from a future public random beacon value.

### 8. Re-run the s ≥ 3 case completely [medium-HEAVY: about 1.6 h of kissat + drat-trim; DRAT proofs up to about 400 MB each, sequential]
```sh
mkdir -p /tmp/s3re && N=$(grep -vc '^c' results/cubes49_s3.txt)
for i in $(seq 0 $((N-1))); do bash scripts/run_cube.sh results/r49_s3.cnf results/cubes49_s3.txt $i 3600 /tmp/s3re 1; done
awk '$2==20 && $4 ~ /^VERIFIED/' /tmp/s3re/results.txt | wc -l      # expect 26
```

### 9. Positive controls [medium]
- (a) Lex-leader descent for n = 49. This closes G5; archive the output under `results/cert49/controls/`.
  ```sh
  for m in 22222222 21212121 20201010; do
    $PY scripts/gen49.py --mvec $m --weaken -o /tmp/w_$m.cnf 2>/dev/null
    $PY scripts/gen49.py --mvec $m --weaken --sym --dump-group /tmp/g_$m.txt -o /tmp/ws_$m.cnf 2>/dev/null
    $PY scripts/test46_sym.py /tmp/w_$m.cnf /tmp/ws_$m.cnf /tmp/g_$m.txt 20 49 9   # expect 'k/20 solutions passed', no FAIL
  done
  ```
- (b) Round-1 normalisation: `$PY scripts/canon_test.py 5 0 20 --weaken` and `$PY scripts/canon_test.py 7 0 10 --weaken`; check the usage in the script header first. This covers S1–S5 with S2. It does **not** cover the `--s3` variant (G4).
- (c) **TODO, to write**: `canon_s3_test.py`. It would:
  - take random solutions of `gen.py 49 7 --mode rigid --slots --weaken` in which some H-vertex has all 7 slots filled (force this with assumptions);
  - apply steps 1–5 of Lemma 49A in Python;
  - check that the result satisfies `gen.py 49 7 --mode rigid --symbreak --s3 --slots --weaken`.

  This is the s ≥ 3 analogue of (a).
- (d) Sanity check: without symmetry breaking, `gen49.py --mvec 22222222` (no `--sym`) should time out, for example at 1 h. This shows the certificate depends on the symmetry breaking, so the hand proof in step 3 carries weight.

### 10. Independent generator [human, medium]
Write `gen49_indep.py` from the paper text alone, without looking at `gen49.py`, using the same variable numbering (x(i,j) for i<j in lexicographic order are variables 1..1176). Then compare with `gen49.py`:
- the set of clauses over adjacency variables only (C4, units, slot clauses) must be **equal as sets**;
- the cardinality and lex parts should be checked semantically. For a few random total adjacency assignments, check that F_m ∧ assignment is satisfiable iff the independent definition holds; use the weakened instances, or random graphs from S_m found by SAT on the relaxation.

This mirrors the `gen_general.py` audit done for n = 46.

### 11. Tools [light; the verified checker is optional and HEAVY]
```sh
tools/cadical/build/cadical --version          # 3.1.0
tools/kissat/build/kissat --version            # 4.0.4
git -C tools/drat-trim log -1 --format='%H %ad' # 2e3b2dc… (2024-11-25)
shasum -a 256 tools/cadical/build/cadical tools/kissat/build/kissat tools/drat-trim/{drat-trim,lrat-check}
```
Optionally rebuild all three from upstream sources and use those binaries in step 7 (`--cadical`, `--lratcheck`, `--kissat`, `--drattrim`). Optionally, re-check 20–50 LRAT proofs from step 7 with the formally verified checker `cake_lpr`, which accepts LRAT; keep the proofs by editing `recheck49.py` to skip the `os.remove`.

### 12. Lower bound and table [light]
```sh
$PY scripts/verify.py results/aut/G_48_3-0.txt   # OK C4-free, n=48, edges=168, min degree=7 (checked 2026-12-04)
$PY scripts/f_from_R.py                          # set R[39]=46 (Theorem 1.1) and R[42]=49 first; check f(n) for n<=53
```
Check against Boza (arXiv:2409.12770v2) and DS1.18:
- R(C4,K_{1,41}) = 49, so f(48) = 8;
- R(C4,K_{1,42}) was in {49,50};
- R(C4,K_{1,43}) = 51.

Also check the claim "f is non-decreasing for n ≤ 48" in `f49_draft.tex`, or drop it.

### 13. Fill in the paper
Run `$PY scripts/stats49.py --per-case` and replace every `\TODO{…}` in `paper/f49_draft.tex` with the final numbers: the table, |L_m| range and formula sizes, the re-verification outcome from step 7, and the controls from step 9. Then apply the suggested edits E1–E10 listed at the top of `f49_draft.tex`.
Keep the §"What is machine-checked" paragraph about G1 and G2 even after the audit, since the proofs remain unarchived.
