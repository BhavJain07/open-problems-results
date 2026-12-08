"""(d) definition-membership check: definitions present in one language's definition list only."""
import sys, json, os, re
targets = None
out = []
for code in ['I-3.3', 'C-46', 'L-2', 'E-5.6', 'I-2.5', 'E-15', 'SOR-2002-227'] if len(sys.argv) < 2 else sys.argv[1:]:
    for l in open(f'work/{code}.jsonl', encoding='utf-8'):
        r = json.loads(l)
        if r['kind'] != 'whole':
            continue
        st = r['struct']
        for side, other, keys in (('en', 'fr', st['en_only']), ('fr', 'en', st['fr_only'])):
            for k in keys:
                if not k.startswith('def:') or k.startswith('def:#'):
                    continue
                t = k[4:].split('~')[0]
                txt = r[side]
                i = txt.lower().find(t)
                # is the term present as a defined term anywhere in the other version's list?
                otxt = r[other].lower()
                found = ('(' + t + ')') in otxt or (t + ' ') in otxt[:0]
                print(f'## {code} {"/".join(r["path"])} {side.upper()}-only def "{t}" other-version-mentions-term={found or (t in otxt)}')
                print('   ', txt[max(0, i - 5):i + 220].replace('\n', ' '))
