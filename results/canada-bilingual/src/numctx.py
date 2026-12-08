"""Show numeric candidates with context windows: python3 -I src/numctx.py [filter-substring] [max]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import extract
flt = sys.argv[1] if len(sys.argv) > 1 else ''
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
fmt = lambda v: str(v) if v.denominator != 1 else str(v.numerator)
n = 0
for l in open('work/candidates.jsonl', encoding='utf-8'):
    r = json.loads(l)
    if r['type'] != 'num' or flt not in json.dumps([r['code'], r['en_only'], r['fr_only']], ensure_ascii=False):
        continue
    n += 1
    if n > mx: break
    print('##', r['code'], '/'.join(r['path']), r['kind'], 'EN', r['en_only'], 'FR', r['fr_only'])
    for lang, key in (('en', 'en_only'), ('fr', 'fr_only')):
        ex = extract(r[lang], lang, r['path'], r['tags'])
        for val in r[key][:3]:
            for v, a, b, k in ex['numlist']:
                if fmt(v) == val:
                    print('   ', lang.upper(), val, '::', ex['stripped'][max(0, a - 90):b + 50].replace('\n', ' '))
                    break
