"""Independent re-reading of the cells behind selected findings from the complete original
workbooks: full download, MD5 check against the git-annex key, and cell lookup through a separate
minimal regex-based parser (it does not use xlsx.py or the cache)."""
import hashlib
import json
import os
import re
import sys
import urllib.request
import zipfile

ROOT = './lean-frontiers/ghg-inventories'
R2 = 'https://pub-550cb70a20574daa8b2d1f979876bf4b.r2.dev/'
TMP = os.path.join(ROOT, 'dl', 'verify')


def sheet_path(z, name):
    wb = z.read('xl/workbook.xml').decode()
    rels = z.read('xl/_rels/workbook.xml.rels').decode()
    m = re.search(r'<sheet [^>]*name="%s"[^>]*r:id="(rId\d+)"' % re.escape(name).replace('\\ ', ' '), wb)
    if not m:
        m = re.search(r'<sheet [^>]*r:id="(rId\d+)"[^>]*name="%s"' % re.escape(name), wb)
    rid = m.group(1)
    t = re.search(r'<Relationship [^>]*Id="%s"[^>]*Target="([^"]+)"' % rid, rels) or \
        re.search(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="%s"' % rid, rels)
    p = t.group(1).lstrip('/')
    return p if p.startswith('xl/') else 'xl/' + p


def shared(z):
    if 'xl/sharedStrings.xml' not in z.namelist():
        return []
    x = z.read('xl/sharedStrings.xml').decode()
    out = []
    for si in re.findall(r'<si>(.*?)</si>', x, re.S):
        out.append(''.join(re.findall(r'<t[^>]*>(.*?)</t>', si, re.S)))
    return out


def cell(z, sheet, ref, ss):
    x = z.read(sheet_path(z, sheet)).decode()
    m = re.search(r'<c r="%s"([^>]*?)(?:/>|>(.*?)</c>)' % ref, x, re.S)
    if not m:
        return None
    attrs, body = m.group(1), m.group(2) or ''
    v = re.search(r'<v>(.*?)</v>', body, re.S)
    if 't="s"' in attrs:
        return ss[int(v.group(1))]
    if 't="inlineStr"' in attrs:
        return ''.join(re.findall(r'<t[^>]*>(.*?)</t>', body, re.S))
    return v.group(1) if v else None


def main():
    sel = json.load(open(sys.argv[1]))
    man = json.load(open(os.path.join(ROOT, 'work', 'manifest.json')))
    bykey = {(e['party'], e['sub'], e['year']): e for e in man if e['role'] == 'latest'}
    os.makedirs(TMP, exist_ok=True)
    report = []
    for f in sel:
        e = bykey[(f['party'], f['sub'], f['year'])]
        path = os.path.join(TMP, e['key'])
        req = urllib.request.Request(e['url'], headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=120) as r, open(path, 'wb') as o:
            o.write(r.read())
        md5 = hashlib.md5(open(path, 'rb').read()).hexdigest()
        key_md5 = re.search(r'--([0-9a-f]{32})', e['key']).group(1)
        z = zipfile.ZipFile(path)
        ss = shared(z)
        refs = [f['cell']] + [t[2] for t in f.get('terms', [])]
        vals, ok = {}, True
        expected = [f['reported']] + [t[1] for t in f.get('terms', [])]
        for rf, ex in zip(refs, expected):
            rf = rf.split(':')[-1]
            sh, c = rf.split('!')
            got = cell(z, sh, c, ss)
            vals[rf] = got
            if (got or '').strip() != (ex or '').strip():
                ok = False
        report.append(dict(party=f['party'], sub=f['sub'], year=f['year'], file=e['file'], key=e['key'],
                           md5=md5, md5_ok=md5 == key_md5, cells=vals, cells_match_cache=ok))
        print(f['party'], f['year'], 'md5_ok', md5 == key_md5, 'cells_match', ok, flush=True)
        os.remove(path)
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'work', 'verify_report.json')
    json.dump(report, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
