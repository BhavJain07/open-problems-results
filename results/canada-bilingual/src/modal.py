"""(c) Modal (may/shall) and negation pattern rules over aligned units.

python3 -I src/modal.py CODE...  -> work/modal_candidates.jsonl
"""
import sys, json, re, collections

EN_MAY = re.compile(r'\bmay\b(?!\s+(?:not|be\b|reasonably|have\b|exist|apply|require|include|consist|differ|arise|become))', re.I)
EN_CASEMAY = re.compile(r'as the case may be|as may be|may be prescribed|that may be|which may be', re.I)
EN_SHALL = re.compile(r'\b(?:shall|must)\b(?!\s+(?:not|be deemed|be considered|be read|be taken|be construed|be included|be determined|be computed|be))', re.I)
EN_MAYNOT = re.compile(r'\b(?:may not|shall not|must not|no\s+\w+\s+(?:may|shall))\b', re.I)
FR_PEUT = re.compile(r'\b(?:peut|peuvent|pourra|pourront|loisible|est autorisée?|sont autorisée?s)\b', re.I)
FR_DOIT = re.compile(r'\b(?:doit|doivent|devra|devront|est tenue?|sont tenue?s|oblig\w+)\b', re.I)
FR_NEPEUT = re.compile(r'\b(?:ne\s+(?:\S+\s+)?peu(?:t|vent)|n’est pas autoris|ne\s+(?:\S+\s+)?doi(?:t|vent)\s+pas|il est interdit|interdit)', re.I)

EN_NEG = re.compile(r'\b(?:not|no|never|neither|nor|none|nothing|cannot|nil)\b|n’t', re.I)
FR_NEG = re.compile(r'\b(?:ne|n’|aucune?|ni|jamais|nul|nulle|rien|non)\b', re.I)


def clean_en(t):
    return EN_CASEMAY.sub(' ', t)


def main(codes):
    out = open('work/modal_candidates.jsonl', 'w', encoding='utf-8')
    st = collections.Counter()
    for code in codes:
        for l in open(f'work/{code}.jsonl', encoding='utf-8'):
            r = json.loads(l)
            en, fr = clean_en(r['en']), r['fr']
            if '[Repealed' in en:
                continue
            st['units'] += 1
            e_may, e_shall, e_maynot = bool(EN_MAY.search(en)), bool(EN_SHALL.search(en)), bool(EN_MAYNOT.search(en))
            f_peut, f_doit, f_nepeut = bool(FR_PEUT.search(fr)), bool(FR_DOIT.search(fr)), bool(FR_NEPEUT.search(fr))
            kind = None
            if e_may and not e_shall and not e_maynot and f_doit and not f_peut and not f_nepeut:
                kind = 'EN may / FR doit'
            elif e_shall and not e_may and not e_maynot and f_peut and not f_doit and not f_nepeut:
                kind = 'EN shall / FR peut'
            elif e_maynot and not f_nepeut and not FR_NEG.search(fr):
                kind = 'EN may-not / FR no prohibition'
            if kind:
                st[kind] += 1
                out.write(json.dumps(dict(code=code, path=r['path'], kind=kind, en=r['en'], fr=r['fr']), ensure_ascii=False) + '\n')
            en_neg = len(EN_NEG.findall(en)); fr_neg = len(FR_NEG.findall(fr))
            if (en_neg == 0) != (fr_neg == 0) and r['kind'] == 'own' and len(en) < 600:
                st['negation-presence mismatch'] += 1
                out.write(json.dumps(dict(code=code, path=r['path'], kind='negation', en=r['en'], fr=r['fr'],
                                          en_neg=en_neg, fr_neg=fr_neg), ensure_ascii=False) + '\n')
    print(dict(st))


if __name__ == '__main__':
    main(sys.argv[1:])
