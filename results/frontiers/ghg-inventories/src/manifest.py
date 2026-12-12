"""Build manifest of CRT files to audit from the PRIMAP mirror (git-annex pointers).

For each Party choose the most recent CRT submission among:
CRT2026 > BTR2 > CRT2025 > BTR1 > CRT2024 (by submission recency), and within a
folder the highest tool version. Also record CRT2025 (Annex I) for recalculation checks.
Output: work/manifest.json  [{party, sub, iso, year, file, key, size, url}]
"""
import json
import os
import re
import sys

ROOT = './lean-frontiers/ghg-inventories'
BASE = ROOT + '/dl/primap-repo/downloaded_data/UNFCCC'
R2 = 'https://pub-550cb70a20574daa8b2d1f979876bf4b.r2.dev/'
PAT = re.compile(r'^([A-Z]{3})[-_]CRT[-_](\d{4})[-_]V(\d+)\.(\d+)[-_]((?:19|20)\d\d)(?:[-_.].*)?\.xls[xm]$')
PAT2 = re.compile(r'^([A-Z]{3})_CRT_((?:19|20)\d\d)\.xlsx$')
ORDER = ['CRT2026', 'BTR2', 'CRT2025', 'BTR1', 'CRT2024']


def resolve(fp, hops=6):
    """follow a chain of symlinks to the git-annex object path (or None)"""
    for _ in range(hops):
        if not os.path.islink(fp):
            return None
        t = os.readlink(fp)
        if 'annex/objects' in t:
            return t
        fp = os.path.join(os.path.dirname(fp), t)
    return None


def scan(folder):
    """return {version_tuple: {year: (fname, key, size, iso)}}"""
    groups = {}
    for dp, dn, fn in os.walk(folder):
        for f in fn:
            fp = os.path.join(dp, f)
            tgt = resolve(fp)
            if tgt is None:
                continue
            m = PAT.match(f)
            m2 = PAT2.match(f)
            if not m and not m2:
                continue
            key = os.path.basename(tgt)
            ms = re.search(r'-s(\d+)--', key)
            if m:
                ver = (int(m.group(2)), int(m.group(3)), int(m.group(4)))
                y, iso = int(m.group(5)), m.group(1)
            else:  # EU naming: EUA_CRT_1990.xlsx
                ver = (int(folder[-4:]) if folder[-4:].isdigit() else 0, 0, 0)
                y, iso = int(m2.group(2)), m2.group(1)
            g = groups.setdefault(ver, {})
            # several exports of the same version: keep the lexicographically latest name
            if y not in g or f > os.path.basename(g[y][0]):
                g[y] = (os.path.relpath(fp, BASE), key, int(ms.group(1)) if ms else None, iso)
    return groups


def best(folder):
    g = scan(folder)
    if not g:
        return None
    # prefer the version group with most years, then highest version
    ver = max(g, key=lambda v: (v[0], len(g[v]) >= 0.8 * max(len(x) for x in g.values()), v))
    return ver, g[ver]


def main():
    out = []
    summary = []
    for party in sorted(os.listdir(BASE)):
        pd = os.path.join(BASE, party)
        if not os.path.isdir(pd):
            continue
        chosen = None
        for sub in ORDER:
            sd = os.path.join(pd, sub)
            if os.path.isdir(sd):
                b = best(sd)
                if b and len(b[1]) >= 1:
                    chosen = (sub, b)
                    break
        if not chosen:
            continue
        sub, (ver, files) = chosen
        roles = [('latest', sub, ver, files)]
        if sub == 'CRT2026' and os.path.isdir(os.path.join(pd, 'CRT2025')):
            b = best(os.path.join(pd, 'CRT2025'))
            if b:
                roles.append(('previous', 'CRT2025', b[0], b[1]))
        if sub == 'CRT2026' and os.path.isdir(os.path.join(pd, 'BTR1')):
            b = best(os.path.join(pd, 'BTR1'))
            if b:
                my = max(b[1])
                roles.append(('btr', 'BTR1', b[0], {my: b[1][my]}))
        for role, s, v, fl in roles:
            for y, (f, key, size, iso) in sorted(fl.items()):
                out.append(dict(party=party, role=role, sub=s, ver='%d-V%d.%d' % v, iso=iso, year=y,
                                file=f, key=key, size=size, url=R2 + key))
        summary.append((party, sub, '%d-V%d.%d' % ver, len(files), min(files), max(files)))
    json.dump(out, open(ROOT + '/work/manifest.json', 'w'), indent=0)
    for s in summary:
        print(*s)
    print(len(summary), 'parties;', len(out), 'files;',
          round(sum(o['size'] or 0 for o in out) / 1e9, 2), 'GB full size')


if __name__ == '__main__':
    main()
