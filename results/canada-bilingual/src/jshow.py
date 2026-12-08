"""python3 -I src/jshow.py CODE path [maxchars] : EN/FR text of a unit (or of its nearest recorded ancestor/descendants) from work/all."""
import sys, json
code, path = sys.argv[1], sys.argv[2]
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 600
recs = [json.loads(l) for l in open(f'work/all/{code}.jsonl', encoding='utf-8')]
hits = [r for r in recs if '/'.join(r['path']) == path]
if not hits:
    hits = [r for r in recs if '/'.join(r['path']).startswith(path + '/')][:4]
if not hits:
    p = path.split('/')
    while p and not hits:
        p = p[:-1]; hits = [r for r in recs if r['path'] == p]
for r in hits:
    print(f"[{code} {'/'.join(r['path'])} {r['kind']}]")
    print('  EN:', r['en'][:mx]); print('  FR:', r['fr'][:mx])
