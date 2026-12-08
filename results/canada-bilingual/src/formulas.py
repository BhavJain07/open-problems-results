"""(e) formula check: compare the algebra of aligned EN/FR FormulaText (normalised)."""
import json, re, sys
SP = '[    ]'

def norm(s, lang):
    s = s.split('‖')[0]
    s = s.replace('−', '-').replace('–', '-').replace('—', '-').replace('x', '×').replace('÷', '/').replace('·', '×')
    if lang == 'en':
        s = re.sub(r'\$\s*(\d[\d,]*(?:\.\d+)?)', lambda m: m.group(1).replace(',', ''), s)
        s = re.sub(r'(\d),(\d{3})', r'\1\2', s)
    else:
        s = re.sub(r'(\d)' + SP + r'(?=\d{3}\b)', r'\1', s)
        s = re.sub(r'(\d)' + SP + r'(?=\d{3}\b)', r'\1', s)
        s = re.sub(r'(\d),(\d)', r'\1.\2', s)
        s = re.sub(r'(\d)' + SP + r'*\$', r'\1', s)
    s = re.sub(r'\s+', '', s)
    return s

n = bad = 0
for code in sys.argv[1:]:
    for l in open(code if code.endswith('.jsonl') else f'work/{code}.jsonl', encoding='utf-8'):
        r = json.loads(l)
        if r['tag'] != 'FormulaGroup':
            continue
        n += 1
        a, b = norm(r['en'], 'en'), norm(r['fr'], 'fr')
        if a != b:
            bad += 1
            print('##', code, '/'.join(r['path']), r['kind'])
            print('   EN:', r['en'].split('‖')[0][:200]); print('   FR:', r['fr'].split('‖')[0][:200])
print('formula groups compared', n, 'differing', bad, file=sys.stderr)
