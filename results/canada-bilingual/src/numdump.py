"""Dump numeric candidates with context. arg: two|one"""
import json, sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import extract, UNIT_AFTER, GATE
fmt = lambda v: str(v) if v.denominator != 1 else str(v.numerator)
mode = sys.argv[1]
n = 0
for l in open('work/candidates.jsonl', encoding='utf-8'):
    r = json.loads(l)
    if r['type'] != 'num':
        continue
    two = bool(r['en_only'] and r['fr_only'])
    if (mode == 'two') != two:
        continue
    n += 1
    print('##', r['code'], '/'.join(r['path']), 'EN', r['en_only'], 'FR', r['fr_only'])
    for lang, key in (('en', 'en_only'), ('fr', 'fr_only')):
        GATE['on'] = False
        ex = extract(r[lang], lang, r['path'], r['tags'])
        GATE['on'] = True
        for val in r[key][:3]:
            for v, a, b, k in ex['numlist']:
                if fmt(v) == val:
                    print('   ', lang.upper(), val, '::', ex['stripped'][max(0, a - 90):b + 45])
                    break
print('TOTAL', n)
