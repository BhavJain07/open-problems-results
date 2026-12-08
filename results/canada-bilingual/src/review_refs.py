import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import extract
import refs
for line in open('work/candidates.jsonl', encoding='utf-8'):
    r = json.loads(line)
    if r['type'] != sys.argv[1]:
        continue
    print('##', r['code'], '/'.join(r['path']), r['kind'], 'EN-only', r['en_only'], 'FR-only', r['fr_only'])
    for lang, only in (('en', r['en_only']), ('fr', r['fr_only'])):
        extract(r[lang], lang, r['path'], r.get('tags'))
        for t in only[:3]:
            sp = refs.SPANS.get(t)
            print('  ', lang.upper(), t, '::', (sp or '?').replace('\n', ' '))
