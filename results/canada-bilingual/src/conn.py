"""(c) Logical connective of enumerations: EN 'and'/'or' vs FR 'à la fois'/'selon le cas', 'et'/'ou'.

For every aligned provision whose enumerated children (paragraphs, subparagraphs, ...) match in
both languages, determine the connective joining the children:
  EN : the conjunction ending the penultimate child ('; and' / '; or' / ', and' / ', or')
  FR : lead-in markers ('à la fois', 'les conditions suivantes sont réunies' -> AND;
       'selon le cas', 'l'un des', 'l'une des' -> OR), children starting 'soit' (OR) or
       'd'une part'/'d'autre part' (AND), or the conjunction ending the penultimate child.
Flags provisions where EN and FR determinations conflict.

python3 -I src/conn.py CODE...
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xml.etree.ElementTree as ET
import align as A

ENUM = {'Paragraph', 'Subparagraph', 'Clause', 'Subclause', 'Subsubclause'}
FR_AND = re.compile(r'à la fois|les conditions suivantes sont (?:réunies|remplies)|sont réunies les conditions|remplit les conditions suivantes|répond aux conditions suivantes|cumulativement|les (?:deux )?conditions suivantes', re.I)
FR_OR = re.compile(r'selon le cas\s*:\s*$|l’une des (?:conditions|situations|personnes|mesures)|l’un des (?:cas|faits|éléments)|l’un ou l’autre|soit\s*:\s*$|une des conditions suivantes|l’une ou l’autre', re.I)


def ending(t, lang):
    t = re.sub(r'[\s‖]+$', '', t)
    m = re.search(r'[;,:]?\s*\b(and|or|and/or|et|ou)\s*$', t)
    if not m:
        return None
    w = m.group(1)
    return {'and': 'AND', 'et': 'AND', 'or': 'OR', 'ou': 'OR', 'and/or': 'ANDOR'}[w]


EN_ANYOF = re.compile(r'\b(?:any of|either of|one of|any one of|one or more of|either)(?: the following)?(?: \w+)?\s*:?\s*$', re.I)
EN_NONLOGIC = re.compile(r'\b(?:total of|sum of|lesser of|greater of|least of|greatest of|rules apply|following apply|aggregate of|amount by which|product of|difference between)\b', re.I)


def fr_mode(lead, kids_txt):
    lead = lead.rstrip()
    m_and = bool(FR_AND.search(lead[-160:]))
    m_or = bool(FR_OR.search(lead[-160:]))
    starts = [k.lstrip()[:12].lower() for k in kids_txt]
    if starts and all(s.startswith('soit') for s in starts):
        m_or = True
    if starts and starts[0].startswith('d’une part'):
        m_and = True
    if len(kids_txt) >= 2:
        e = ending(kids_txt[-2], 'fr')
        if e == 'AND': m_and = True
        if e == 'OR': m_or = True
    if m_and and not m_or: return 'AND'
    if m_or and not m_and: return 'OR'
    return None


def groups(e):
    """split direct enumerated children into runs separated by Continued* text; return
    list of (lead_text, [child elements])."""
    out = []; lead = ''; cur = []
    for c in e:
        if c.tag in ENUM:
            cur.append(c)
        elif c.tag == 'Text' or c.tag.startswith('Continued'):
            if cur:
                out.append((lead, cur)); cur = []
            lead = ' '.join(c.itertext())
    if cur:
        out.append((lead, cur))
    return out


def walk(en, fr, path, code, out, stats):
    A.LANG['cur'] = 'en'; ce = A.children_units(en)
    A.LANG['cur'] = 'fr'; cf = A.children_units(fr)
    if set(ce) != set(cf):
        return
    ge, gf = groups(en), groups(fr)
    if len(ge) == len(gf):
        for gi, ((le, ke), (lf, kf)) in enumerate(zip(ge, gf)):
            if len(ke) < 2 or [A.norm_label(x.findtext('Label')) for x in ke] != [A.norm_label(x.findtext('Label')) for x in kf]:
                continue
            stats['enumerations'] += 1
            en_txt = [A.whole_text(x) for x in ke]
            fr_txt = [A.whole_text(x) for x in kf]
            em = ending(en_txt[-2], 'en')
            if em == 'AND' and EN_ANYOF.search(le[-120:]):
                em = 'OR'
            if EN_NONLOGIC.search(le[-160:]):
                continue
            fm = fr_mode(lf, fr_txt)
            if em and fm:
                stats['both_determined'] += 1
                if em != fm and em != 'ANDOR':
                    out.append(dict(code=code, path=path, group=gi, en_mode=em, fr_mode=fm,
                                    en_lead=le[-200:], fr_lead=lf[-200:],
                                    en_penult=en_txt[-2][-160:], fr_penult=fr_txt[-2][-160:],
                                    en_kids=[t[:110] for t in en_txt], fr_kids=[t[:110] for t in fr_txt]))
    for k in ce:
        walk(ce[k], cf[k], path + [k], code, out, stats)


def main(codes):
    import collections
    stats = collections.Counter(); out = []
    for code in codes:
        re_ = ET.parse(f'data/eng/{code}.xml').getroot(); rf = ET.parse(f'data/fra/{code}.xml').getroot()
        se, sf = A.sections(re_), A.sections(rf)
        for k in se:
            if k in sf:
                walk(se[k], sf[k], [k], code, out, stats)
    with open('work/conn_candidates.jsonl', 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(dict(stats), 'conflicts', len(out))


if __name__ == '__main__':
    main(sys.argv[1:])
