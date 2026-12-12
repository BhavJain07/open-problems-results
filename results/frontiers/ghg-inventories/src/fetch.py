"""Fetch the needed worksheets of every manifest file via HTTP range requests and
cache all their non-empty cells (exact stored text) as gzip JSON.

cache/<party>/<sub>/<year>.json.gz = {"meta": {...}, "sheets": {name: [[r,c,kind,text],...]}}
Member integrity is verified by zipfile's CRC-32 check on every member read.
Resumable: existing cache files are skipped.
"""
import gzip
import json
import os
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlsx  # noqa
from httprange import HTTPRangeFile  # noqa

ROOT = './lean-frontiers/ghg-inventories'
YEARLY = ['Summary1', 'Summary2', 'Table1', 'Table1.A(a)s1', 'Table1.A(a)s2', 'Table1.A(a)s3',
          'Table1.A(a)s4', 'Table1.A(b)', 'Table1.A(c)', 'Table2(I)', 'Table3', 'Table4', 'Table5',
          'Table8s1', 'Table8s2']
TREND = ['Table10s1', 'Table10s2', 'Table10s3', 'Table10s4', 'Table10s5', 'Table10s6']
lock = threading.Lock()
stats = {'bytes': 0, 'done': 0, 'fail': 0}


def wanted(entry, maxyear):
    if entry['role'] in ('previous', 'btr'):
        return ['Summary2'] + TREND if entry['year'] == maxyear else None
    return YEARLY + (TREND if entry['year'] == maxyear else [])


def process(entry, sheets):
    out = os.path.join(ROOT, 'cache', entry['party'], entry['sub'], '%d.json.gz' % entry['year'])
    if os.path.exists(out):
        return
    f = HTTPRangeFile(entry['url'], entry['size'])
    # central directory: fetch the tail generously
    f.prefetch(max(0, entry['size'] - (1 << 17)), entry['size'])
    wb = xlsx.Workbook(f)
    infos = {i.filename: i for i in wb.z.infolist()}
    need = ['xl/sharedStrings.xml'] + [wb.sheets[s] for s in sheets if s in wb.sheets]
    for m in need:
        i = infos.get(m)
        if i:
            f.prefetch(i.header_offset, min(entry['size'], i.header_offset + 512 + i.compress_size))
    res = {}
    for s in sheets:
        if s not in wb.sheets:
            continue
        d = wb.read(s)
        res[s] = [[r, c, k, t] for (r, c), (k, t) in sorted(d.items())]
    meta = dict(entry)
    meta['all_sheets'] = list(wb.sheets)
    meta['fetched_bytes'] = f.bytes_fetched
    meta['fetched_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + '.tmp'
    with gzip.open(tmp, 'wt') as g:
        json.dump({'meta': meta, 'sheets': res}, g, separators=(',', ':'))
    os.replace(tmp, out)
    with lock:
        stats['bytes'] += f.bytes_fetched


def run(entry, sheets):
    try:
        process(entry, sheets)
        with lock:
            stats['done'] += 1
    except Exception as e:  # record and continue
        with lock:
            stats['fail'] += 1
            with open(os.path.join(ROOT, 'work', 'fetch_errors.log'), 'a') as lg:
                lg.write('%s %s %s %r\n' % (entry['party'], entry['sub'], entry['year'], e))


def main():
    man = json.load(open(os.path.join(ROOT, 'work', 'manifest.json')))
    only = set(sys.argv[1:])
    maxyear = {}
    for e in man:
        k = (e['party'], e['sub'])
        maxyear[k] = max(maxyear.get(k, 0), e['year'])
    jobs = []
    for e in man:
        if only and e['party'] not in only:
            continue
        s = wanted(e, maxyear[(e['party'], e['sub'])])
        if s:
            jobs.append((e, s))
    t0 = time.time()
    with ThreadPoolExecutor(6) as ex:
        for i, _ in enumerate(ex.map(lambda j: run(*j), jobs)):
            if i % 100 == 0:
                print('%d/%d done=%d fail=%d %.0f MB %.0fs' % (i, len(jobs), stats['done'], stats['fail'],
                                                              stats['bytes'] / 1e6, time.time() - t0), flush=True)
    print('FINISHED', stats, '%.0fs' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
