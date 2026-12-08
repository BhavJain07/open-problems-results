import json, sys, os, re, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts
mode = sys.argv[1]  # 'far' = differences > 1 day or one-sided; 'near' = only +-1 day pairs
def windows(text, lang):
    rx = facts.EN_DATE if lang == 'en' else facts.FR_DATE
    return [text[max(0, m.start() - 70):m.end() + 25] for m in rx.finditer(text)]
for l in open('work/candidates.jsonl', encoding='utf-8'):
    r = json.loads(l)
    if r['type'] != 'date':
        continue
    P = lambda x: dt.date.fromisoformat(x if len(x) == 10 else x + "-01"); E = [P(x) for x in r["en_only"]]; F = [P(x) for x in r["fr_only"]]
    near = E and F and all(any(abs((e - f).days) <= 1 for f in F) for e in E) and all(any(abs((e - f).days) <= 1 for e in E) for f in F)
    if (mode == 'near') != bool(near):
        continue
    print('##', r['code'], '/'.join(r['path']), 'EN', r['en_only'], 'FR', r['fr_only'])
    for lang, key in (('en', 'en_only'), ('fr', 'fr_only')):
        for w in windows(r[lang], lang)[:4]:
            print('   ', lang.upper(), '::', w)
