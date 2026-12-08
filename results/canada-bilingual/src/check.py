"""Run deterministic checks over aligned units.

python3 -I src/check.py work/CODE.jsonl ...  -> work/candidates.jsonl + summary on stdout

Candidate types
  num   : set of numeric values differs (after removing cross-references and dates)
  date  : set of canonical dates differs ('after D' == 'on or after D+1')
  cmp   : same number, different comparator (>= vs >, <= vs <, ...)
  ref   : EN and FR cite targets that differ in exactly one label component
          (refs that are equal / ancestor / descendant are not flagged)
"""
import sys, json, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import extract, all_values
from refs import related
from fractions import Fraction

IGNORE_VALS = {Fraction(1)}


def fmt(v):
    return str(v) if v.denominator != 1 else str(v.numerator)


def residue(a, b):
    return {x for x in a - b if not any(related(x, y) for y in b)}


def conflict_pairs(ra, rb):
    out = []
    for x in ra:
        px = x.split('/')
        for y in rb:
            py = y.split('/')
            if len(px) == len(py) and sum(1 for u, v in zip(px, py) if u != v) == 1:
                out.append((x, y))
    return out


def main(paths):
    out = open(os.environ.get('CAND_OUT', 'work/candidates.jsonl'), 'w', encoding='utf-8')
    stats = collections.Counter()
    for p in paths:
        code = os.path.basename(p)[:-6]
        lp = json.load(open(p.replace('.jsonl', '.paths.json'), encoding='utf-8'))
        en_paths, fr_paths = set(lp['en']), set(lp['fr'])
        recs = [json.loads(l) for l in open(p, encoding='utf-8')]
        restructured = {'/'.join(r['path']) for r in recs if r['kind'] == 'whole'}
        for r in recs:
            stats['units'] += 1
            stats['units:' + code] += 1
            e = extract(r['en'], 'en', r['path'], r['tags'])
            f = extract(r['fr'], 'fr', r['path'], r['tags'])
            cands = []
            ne, nf = e['nums'] - IGNORE_VALS, f['nums'] - IGNORE_VALS
            if ne != nf:
                # a value is explained if the other language contains it in any (ungated) form
                ne = ne - (all_values(r['fr'], 'fr', r['path'], r['tags']) - f['nums']) if ne - nf else ne
                nf = nf - (all_values(r['en'], 'en', r['path'], r['tags']) - e['nums']) if nf - ne else nf
            if ne != nf:
                cands.append(('num', sorted(map(fmt, ne - nf)), sorted(map(fmt, nf - ne)), {}))
            if e['dates'] != f['dates']:
                cands.append(('date', sorted(e['dates'] - f['dates']), sorted(f['dates'] - e['dates']), {}))
            ra, rb = residue(e['refs'], f['refs']), residue(f['refs'], e['refs'])
            pairs = conflict_pairs(ra, rb)
            if pairs:
                info = []
                benign = True
                for x, y in pairs:
                    i = next(k for k, (u, v) in enumerate(zip(x.split('/'), y.split('/'))) if u != v)
                    parent = '/'.join(x.split('/')[:i])
                    tr = parent in restructured
                    info.append(dict(en=x, fr=y, parent=parent, target_restructured=tr,
                                     en_exists=(x in en_paths), fr_exists=(y in fr_paths),
                                     en_target_in_fr=(x in fr_paths), fr_target_in_en=(y in en_paths)))
                    benign &= tr
                cands.append(('ref', sorted(ra), sorted(rb), dict(pairs=info, benign_restructured=benign)))
            elif ra or rb:
                stats['ref_onesided'] += 1
            elif e['refs'] != f['refs']:
                stats['ref_granularity'] += 1
            for v in set(e['cmp']) & set(f['cmp']):
                if len(e['cmp'][v]) == 1 and len(f['cmp'][v]) == 1 and e['cmp'][v] != f['cmp'][v]:
                    cands.append(('cmp', [fmt(v)] + sorted(e['cmp'][v]), [fmt(v)] + sorted(f['cmp'][v]), {}))
            for t, a, b, extra in cands:
                if t == 'ref' and extra['benign_restructured']:
                    stats['ref_benign_restructured'] += 1
                    continue
                stats['cand:' + t] += 1
                stats[f'cand:{t}:{code}'] += 1
                out.write(json.dumps(dict(code=code, path=r['path'], tags=r['tags'], kind=r['kind'], type=t,
                                          en_only=a, fr_only=b, extra=extra, en=r['en'], fr=r['fr']),
                                     ensure_ascii=False) + '\n')
    for k in sorted(stats):
        print(k, stats[k])


if __name__ == '__main__':
    main(sys.argv[1:])
