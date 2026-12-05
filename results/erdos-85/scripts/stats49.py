#!/usr/bin/env python3
"""READ-ONLY statistics and integrity checks for the n=49 certification records.

Reads results/mvec_reps.txt, results/cert49/<m>/... and results/cert/s3/results.txt and prints
totals used to fill the \\TODO{...} macros of paper/f49_draft.tex.  It writes nothing.

It re-derives each case's status with its own resolver (independent of scripts/audit49.py):
  * adapt trees (adapt2.py format 'STATUS info | cube', children 'parent || child'; and the
    legacy adapt.py format '<nid> STATUS info | cube', children '<nid> | child', where the parent
    of a legacy child is the SPLIT record with that nid whose cube is a subset of the child cube);
    a cube is resolved iff it has a VERIFIED record, or a SPLIT record with coverage=VERIFIED
    whose recorded children are all resolved;
  * CNC (case49.sh): complement.txt has a '... exit=20 ... VERIFIED' line (NOT 'NOTVERIFIED'), and
    every leaf of leaves.txt is VERIFIED in results.txt (kissat+drat-trim) or resolved in adapt/.
It reports the records actually USED by each certificate (a node can have several records after
restarts), and flags integrity problems: unparsable lines, files without a final newline,
SAT/NOTVERIFIED records, SAT_* files, use of the aborted-run records of 22222222.

Time fields: 'solve+check=Ns' (CaDiCaL + streamed lrat-check, wall clock of one job),
'solve=Ns check=Ns' (kissat + drat-trim, aborted run), CNC results.txt '<i> 20 Ns VERIFIED(..) check=Ns'.
Time spent in time-outs before a split is NOT logged by adapt2.py; we print only an estimate.

usage (from open-problems/erdos-85):  tools/venv/bin/python scripts/stats49.py [--per-case]
       tools/venv/bin/python scripts/stats49.py --list-used > used.jsonl
  --list-used prints, INSTEAD of the summary, one JSON object per record used by a certificate
  of a CERTIFIED case: {"m","kind","cube","children","secs"} with kind in VERIFIED (LRAT leaf),
  SPLIT (LRAT coverage of cube by children), CNCLEAF (DRAT leaf of leaves.txt), CNCCOVER
  (DRAT coverage of the empty cube by all leaves; cube=[], children=leaves).  Used by the
  re-verification step of AUDIT49_PLAN.md.
"""
import os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'results', 'cert49')
PER = '--per-case' in sys.argv
LIST = '--list-used' in sys.argv
used_list = []
reps = [l.strip() for l in open(os.path.join(ROOT, 'results', 'mvec_reps.txt')) if l.strip()]

RX_SC = re.compile(r'solve\+check=(\d+)s')
RX_S = re.compile(r'\bsolve=(\d+)s')
RX_C = re.compile(r'\bcheck=(\d+)s')
STATUSES = {'VERIFIED', 'SPLIT', 'SAT', 'NOTVERIFIED', 'RETRY'}
G = Counter()          # global counters
problems = []


def secs(head):
    m = RX_SC.search(head)
    if m: return int(m.group(1)), 'lrat'
    s, c = RX_S.search(head), RX_C.search(head)
    if s and c and 'proof=' in head: return int(s.group(1)) + int(c.group(1)), 'drat'
    if s: return int(s.group(1)), 'timeout'
    return 0, None


def ints(s):
    return [int(t) for t in s.split()]


def ends_nl(f):
    if os.path.getsize(f) == 0: return True
    with open(f, 'rb') as h:
        h.seek(-1, 2); return h.read(1) == b'\n'


def load_adapt(m):
    d = os.path.join(R, m, 'adapt')
    recs = []            # (status, nid, cube_set, cube_list, seconds, kind, head, aborted)
    nf = os.path.join(d, 'nodes.txt')
    aborted = set()
    af = os.path.join(d, 'nodes_aborted_run1.txt')
    if os.path.exists(af):
        aborted = set(l.rstrip('\n') for l in open(af) if l.strip())
    if os.path.exists(nf):
        if not ends_nl(nf): problems.append('%s: nodes.txt has no final newline (truncated last record?)' % m)
        for ln, l in enumerate(open(nf)):
            l = l.rstrip('\n')
            if not l.strip(): continue
            if l.startswith('DONE'): recs.append(('DONE', None, None, None, 0, None, l, False)); continue
            if l.count('|') != 1:
                problems.append('%s nodes.txt:%d: %d "|" separators' % (m, ln + 1, l.count('|'))); continue
            head, cube = l.split('|')
            tok = head.split()
            nid = None
            if tok and tok[0].isdigit(): nid = int(tok[0]); tok = tok[1:]
            if not tok or tok[0] not in STATUSES:
                problems.append('%s nodes.txt:%d: unknown status' % (m, ln + 1)); continue
            try: c = ints(cube)
            except ValueError:
                problems.append('%s nodes.txt:%d: bad cube' % (m, ln + 1)); continue
            s, kind = secs(head)
            recs.append((tok[0], nid, frozenset(c), c, s, kind, head, l in aborted))
    kids_new, kids_old = {}, {}
    cf = os.path.join(d, 'children.txt')
    if os.path.exists(cf):
        if not ends_nl(cf): problems.append('%s: children.txt has no final newline' % m)
        for ln, l in enumerate(open(cf)):
            l = l.rstrip('\n')
            if not l.strip(): continue
            try:
                if '||' in l:
                    if l.count('||') != 1: raise ValueError
                    p, c = l.split('||'); kids_new.setdefault(frozenset(ints(p)), []).append(ints(c))
                else:
                    p, c = l.split('|'); kids_old.setdefault(int(p), []).append(ints(c))
            except ValueError:
                problems.append('%s children.txt:%d: unparsable' % (m, ln + 1))
    return recs, kids_new, kids_old


class Case:
    def __init__(self, m):
        self.m = m
        self.recs, kn, ko = load_adapt(m)
        self.ver = {}    # cube -> list of records
        self.spl = {}
        for r in self.recs:
            if r[0] == 'VERIFIED': self.ver.setdefault(r[2], []).append(r)
            elif r[0] == 'SPLIT' and 'coverage=VERIFIED' in r[6]: self.spl.setdefault(r[2], []).append(r)
        self.kids = {k: list(v) for k, v in kn.items()}
        # legacy children: parent = SPLIT record with that nid whose cube is a subset of the child
        for nid, chs in ko.items():
            cands = [r for r in self.recs if r[0] == 'SPLIT' and r[1] == nid]
            for c in chs:
                cs = frozenset(c)
                ps = [r for r in cands if r[2] <= cs and r[2] != cs]
                if not ps:
                    problems.append('%s: legacy child of nid %d has no parent SPLIT record' % (m, nid)); continue
                best = max(ps, key=lambda r: len(r[2]))   # most specific matching parent
                self.kids.setdefault(best[2], []).append(c)
        self.memo = {}

    def resolve(self, cube):
        """iterative; returns True/False and fills self.memo"""
        start = frozenset(cube)
        stack = [(start, False)]
        onstack = set()
        while stack:
            k, expanded = stack.pop()
            if k in self.memo: continue
            if k in self.ver: self.memo[k] = True; continue
            if k not in self.spl or k not in self.kids: self.memo[k] = False; continue
            ch = [frozenset(c) for c in self.kids[k]]
            if not expanded:
                if k in onstack: self.memo[k] = False; continue   # cycle guard
                onstack.add(k); stack.append((k, True))
                for c in ch:
                    if c not in self.memo: stack.append((c, False))
            else:
                self.memo[k] = all(self.memo.get(c, False) for c in ch)
        return self.memo[start]

    def used(self, roots):
        """records used by the certificate of the given root cubes (assumes resolved)"""
        uv, us, seen = [], [], set()
        st = [frozenset(r) for r in roots]
        depth = {k: 0 for k in st}; maxd = 0
        while st:
            k = st.pop()
            if k in seen: continue
            seen.add(k); maxd = max(maxd, depth[k])
            if k in self.ver: uv.append(min(self.ver[k], key=lambda r: r[7])); continue
            us.append(min(self.spl[k], key=lambda r: r[7]))
            for c in self.kids[k]:
                fc = frozenset(c); depth.setdefault(fc, depth[k] + 1); st.append(fc)
        return uv, us, maxd


def cnc(m):
    d = os.path.join(R, m)
    leaves = [ints(l)[:-1] for l in open(d + '/leaves.txt') if l.strip() and not l.startswith('c')]
    comp = [l for l in open(d + '/complement.txt')] if os.path.exists(d + '/complement.txt') else []
    comp_ok = any(re.search(r'exit=20\b', l) and re.search(r'(^|\s)VERIFIED\b', l) for l in comp)
    res = {}
    if os.path.exists(d + '/results.txt'):
        for l in open(d + '/results.txt'):
            t = l.split()
            if len(t) >= 4 and t[1] == '20' and t[3].startswith('VERIFIED'):
                s = int(t[2].rstrip('s')); c = RX_C.search(l)
                res[int(t[0])] = s + (int(c.group(1)) if c else 0)
            elif len(t) >= 2 and t[1] == '10':
                problems.append('%s: CNC leaf %s reported SAT' % (m, t[0]))
    return leaves, comp_ok, res


tot = Counter()
by_type = Counter()
status = {}
rows = []
for m in reps:
    d = os.path.join(R, m)
    if not os.path.isdir(d): status[m] = 'TODO'; continue
    if any(f.startswith('SAT') for f in os.listdir(d)) or (os.path.isdir(d + '/adapt') and any(f.startswith('SAT') for f in os.listdir(d + '/adapt'))):
        problems.append('%s: SAT_* file present' % m)
    C = Case(m)
    for r in C.recs:
        if r[0] in ('SAT', 'NOTVERIFIED'): problems.append('%s: %s record' % (m, r[0]))
        if r[0] in ('VERIFIED', 'SPLIT'):
            tot['rec_' + r[0]] += 1
            tot['rec_secs'] += r[4]
            if r[0] == 'VERIFIED': tot['rec_ver_' + str(r[5])] += 1
        if r[0] == 'SPLIT':
            mm = re.search(r'SPLIT (\d+) children', r[6]); tot['rec_children'] += int(mm.group(1)) if mm else 0
        if r[0] == 'RETRY': tot['rec_RETRY'] += 1
        if r[0] == 'SPLIT' and 'coverage=VERIFIED' not in r[6]: tot['rec_SPLIT_badcov'] += 1
    if os.path.exists(d + '/leaves.txt'):
        leaves, comp_ok, res = cnc(m)
        left = [i for i in range(len(leaves)) if i not in res and not C.resolve(leaves[i])]
        ok = comp_ok and not left
        typ = 'cnc'
        tot['cnc_leaves'] += len(leaves); tot['cnc_leaves_drat'] += len(res); tot['cnc_secs'] += sum(res.values())
        roots = [leaves[i] for i in range(len(leaves)) if i not in res and C.resolve(leaves[i])]
        if ok and LIST:
            used_list.append({'m': m, 'kind': 'CNCCOVER', 'cube': [], 'children': leaves, 'secs': None})
            for i in sorted(res): used_list.append({'m': m, 'kind': 'CNCLEAF', 'cube': leaves[i], 'children': [], 'secs': res[i], 'leaf_index': i})
        info = 'leaves=%d drat=%d left=%d complement=%s' % (len(leaves), len(res), len(left), comp_ok)
    else:
        ok = C.resolve([]); typ = 'adapt' if any(r[0] == 'SPLIT' for r in C.recs) else 'direct-lrat'
        roots = [[]]; info = ''
    # partial adapt case: nothing is 'used' yet; CNC: only the already-resolved leaves
    uv, us, maxd = C.used(roots) if (ok or typ == 'cnc') else ([], [], 0)
    ab = sum(1 for r in uv + us if r[7])
    if ab: problems.append('%s: certificate uses %d records of the aborted run (nodes_aborted_run1.txt)' % (m, ab))
    st = ('CERTIFIED ' if ok else 'PARTIAL ') + typ
    status[m] = st
    if ok: by_type[typ] += 1
    key = 'cert' if ok else 'part'
    tot[key + '_used_ver'] += len(uv); tot[key + '_used_split'] += len(us)
    tot[key + '_used_secs'] += sum(r[4] for r in uv + us)
    tot[key + '_used_ver_lrat'] += sum(1 for r in uv if r[5] == 'lrat')
    tot[key + '_used_ver_drat'] += sum(1 for r in uv if r[5] == 'drat')
    tot['maxdepth'] = max(tot['maxdepth'], maxd)
    rows.append((m, st, len(uv), len(us), maxd, sum(r[4] for r in uv + us), info))
    if ok and LIST:
        for r in uv: used_list.append({'m': m, 'kind': 'VERIFIED', 'cube': r[3], 'children': [], 'secs': r[4]})
        for r in us: used_list.append({'m': m, 'kind': 'SPLIT', 'cube': r[3], 'children': C.kids[r[2]], 'secs': r[4]})

# s >= 3
s3 = os.path.join(ROOT, 'results', 'cert', 's3', 'results.txt')
s3v, s3s, s3idx = 0, 0, set()
for l in open(s3):
    t = l.split()
    if len(t) >= 4 and t[1] == '20' and t[3].startswith('VERIFIED'):
        s3v += 1; s3idx.add(int(t[0])); s3s += int(t[2].rstrip('s')) + int(RX_C.search(l).group(1))
s3comp = [l.strip() for l in open(os.path.join(ROOT, 'results', 'cert', 'complement.txt')) if 'r49_s3' in l]

if LIST:
    import json
    for d in used_list: print(json.dumps(d))
    sys.exit(0)
H = lambda s: '%.1f h' % (s / 3600.0)
cert = [m for m in reps if status[m].startswith('CERTIFIED')]
print('== n=49 certification statistics (read-only; stats49.py)')
print('s=1 cases: %d representatives; certified %d / %d  (by type: %s)' % (len(reps), len(cert), len(reps), dict(by_type)))
print('not certified: %s' % ', '.join('%s[%s]' % (m, status[m]) for m in reps if not status[m].startswith('CERTIFIED')))
print('-- all records in adapt/nodes.txt (all cases, incl. partial, restarts, aborted run)')
print('   VERIFIED records %d (LRAT-streamed %d, kissat/DRAT %d), SPLIT records %d (coverage not VERIFIED: %d), RETRY %d'
      % (tot['rec_VERIFIED'], tot['rec_ver_lrat'], tot['rec_ver_drat'], tot['rec_SPLIT'], tot['rec_SPLIT_badcov'], tot['rec_RETRY']))
print('   children created by splits: %d' % tot['rec_children'])
print('   logged solve+check wall time over VERIFIED+SPLIT records: %d s = %s' % (tot['rec_secs'], H(tot['rec_secs'])))
print('-- records USED by the certificates of the %d certified cases' % len(cert))
print('   refuted leaf nodes %d (LRAT %d, DRAT %d); split nodes with verified coverage %d; max tree depth %d'
      % (tot['cert_used_ver'], tot['cert_used_ver_lrat'], tot['cert_used_ver_drat'], tot['cert_used_split'], tot['maxdepth']))
print('   logged solve+check time of used adapt records: %d s = %s' % (tot['cert_used_secs'], H(tot['cert_used_secs'])))
print('-- CNC (case49.sh, kissat + drat-trim): leaves %d, DRAT-verified leaves %d, their solve+check time %d s = %s'
      % (tot['cnc_leaves'], tot['cnc_leaves_drat'], tot['cnc_secs'], H(tot['cnc_secs'])))
print('-- partial cases so far: used-so-far refuted nodes %d, split nodes %d, time %s'
      % (tot['part_used_ver'], tot['part_used_split'], H(tot['part_used_secs'])))
est = tot['rec_SPLIT'] * 300
print('-- NOT logged: time-outs preceding each split (>= tl=300 s per SPLIT in adapt2 runs; legacy tl=900): rough lower bound %d s = %s'
      % (est, H(est)))
print('-- s>=3 case: %d/26 cubes DRAT-verified (indices %s), solve+check %d s; coverage: %s'
      % (s3v, 'all 0..25' if s3idx == set(range(26)) else sorted(s3idx), s3s, s3comp))
print('-- grand total logged solve+check (all adapt records + CNC leaves + s>=3): %s'
      % H(tot['rec_secs'] + tot['cnc_secs'] + s3s))
print('-- integrity problems: %d' % len(problems))
for p in problems[:40]: print('   ' + p)
if PER:
    print('\n%-9s %-22s %8s %7s %5s %10s  %s' % ('case', 'status', 'used_ver', 'splits', 'depth', 'secs', 'cnc'))
    for r in rows: print('%-9s %-22s %8d %7d %5d %10d  %s' % r)
