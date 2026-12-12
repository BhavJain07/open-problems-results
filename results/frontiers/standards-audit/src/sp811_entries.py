"""Assemble SP 811 Appendix B.8/B.9 entries from extracted lines.
Usage: python3 -I sp811_entries.py lines.json entries.json"""
import sys, re, json
L = json.load(open(sys.argv[1]))
# merge lines with nearly equal tops on same page
merged = []
for r in L:
    if merged and merged[-1]['page'] == r['page'] and abs(r['top'] - merged[-1]['top']) <= 4:
        merged[-1]['text'] = merged[-1]['text'].rstrip() + '  ' + r['text'].strip()
        merged[-1]['boldnum'] |= r['boldnum']
    else:
        merged.append(dict(r))
EXP = re.compile(r'([0-9][0-9 .]*?)\s*E\s*([+−-])\s*(\d\d)\s*$')
entries, buf = [], []
for r in merged:
    if r['section'] is None: continue
    t = r['text'].strip()
    if not t or re.fullmatch(r'\d+', t) or t.startswith('Guide for the Use') or t.startswith('To convert from'):
        continue
    if re.match(r'B\.[89]\s', t) or t.startswith('Caution') or t.startswith('of those few') or t.startswith('Factors in boldface'):
        buf = []; continue
    buf.append(r)
    m = EXP.search(t)
    if m:
        full = ' '.join(b['text'].strip() for b in buf)
        mant = m.group(1).replace(' ', '')
        ex = int(m.group(3)) * (-1 if m.group(2) in '−-' else 1)
        body = full[:full.rfind(m.group(0).strip()[:3])] if False else EXP.sub('', full).rstrip()
        body = body.replace(')]. meter', ')] .... meter').replace('(lb / in^{2}) kilogram', '(lb / in^{2}) .... kilogram')
        parts = [p.strip() for p in re.split(r'\.{2,}', body) if p.strip()]
        entries.append(dict(section=r['section'], page=buf[0]['page'], pdfline=buf[0]['top'],
                            text=full, parts=parts, mant=mant, exp=ex,
                            bold=any(b['boldnum'] for b in buf)))
        buf = []
    elif len(buf) > 6:
        # likely a heading/prose block; reset but keep a trace
        buf = buf[-3:]
json.dump(entries, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(entries), sum(e['bold'] for e in entries))
