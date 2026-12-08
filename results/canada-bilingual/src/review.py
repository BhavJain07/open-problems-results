"""Print candidates of one type with context windows for manual review."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import extract
import refs
typ = sys.argv[1]
codes = set(sys.argv[2:])
for line in open('work/candidates.jsonl', encoding='utf-8'):
    r = json.loads(line)
    if r['type'] != typ or (codes and r['code'] not in codes):
        continue
    print('##', r['code'], '/'.join(r['path']), r['kind'], 'EN-only', r['en_only'][:6], 'FR-only', r['fr_only'][:6])
    if typ == 'ref':
        for p in r['extra']['pairs']:
            print('   pair', p['en'], '<>', p['fr'], 'EN-target-exists', p['en_exists'], 'FR-target-exists', p['fr_exists'])
            for lang, t in (('en', p['en']), ('fr', p['fr'])):
                extract(r[lang], lang, r['path'], r['tags'])
                print('     ', lang.upper(), '::', refs.SPANS.get(t, '?'))
    else:
        print('   EN:', r['en'][:700]); print('   FR:', r['fr'][:700])
