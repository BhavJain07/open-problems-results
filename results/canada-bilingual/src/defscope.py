"""(d) exhaustive vs inclusive definitions: EN 'means' vs 'includes' compared with FR markers."""
import json, re, sys
INCL_FR = re.compile(r'\b(?:sont compris|est compris|sont comprises|est comprise|notamment|y compris|sont assimilée?s|est assimilée?|assimilée?s?|font partie|englobe|comprend|comprennent|sont inclus|est inclus|vise également|s’entend notamment|en outre)\b', re.I)
codes = sys.argv[1:] or ['I-3.3', 'C-46', 'L-2', 'E-5.6', 'I-2.5', 'E-15', 'SOR-2002-227']
n = 0
for code in codes:
    for l in open(f'work/{code}.jsonl', encoding='utf-8'):
        r = json.loads(l)
        if r['tag'] != 'Definition':
            continue
        n += 1
        en = r['en']; fr = r['fr']
        # EN: the verb right after the defined term (within first 160 chars)
        head = en[:200]
        m = re.search(r'\b(means|includes|does not include|has the meaning|has the same meaning)\b', head)
        if not m:
            continue
        verb = m.group(1)
        fhead = fr[:260]
        fr_incl = bool(INCL_FR.search(fhead))
        fr_means = bool(re.search(r'S’entend|s’entend|Désigne|désigne', fhead))
        if verb == 'includes' and not fr_incl:
            print('## INCL-vs-EXH', code, '/'.join(r['path']))
        elif verb == 'means' and not re.search(r'includ', en) and re.search(r'^\S.{0,80}?\b(?:Sont compris|Est compris|Sont comprises|Est comprise|Y sont|Sont notamment|Est notamment|Sont assimil|Est assimil)', fr):
            print('## EXH-vs-INCL', code, '/'.join(r['path']))
        else:
            continue
        print('   EN:', en[:260]); print('   FR:', fr[:300])
print('definitions checked', n, file=sys.stderr)
