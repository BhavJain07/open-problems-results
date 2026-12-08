"""Align EN and FR Justice Laws XML by structural labels.

Usage: python3 -I align.py data/eng/X.xml data/fra/X.xml OUT.jsonl CODE

Each output record is one aligned unit:
  {code, path, kind, en, fr, struct}
kind  = 'own'   : text of the unit itself (lead-in + continued text), children excluded,
                  emitted when EN and FR have the same set of child keys
        'whole' : full subtree text, emitted when child keys differ (restructured);
                  child keys recorded in struct
Definitions are keyed by the English defined term (EN: first DefinedTermEn; FR: the
parenthetical DefinedTermEn). Formula definitions are keyed by their variable.
"""
import sys, json, re
import xml.etree.ElementTree as ET

UNIT = {'Section', 'Subsection', 'Paragraph', 'Subparagraph', 'Clause', 'Subclause',
        'Subsubclause', 'Definition', 'FormulaGroup', 'FormulaDefinition',
        'FormulaParagraph'}
SKIP = {'MarginalNote', 'Label', 'HistoricalNote', 'Footnote', 'FootnoteRef'}
FORMULA_INNER = {'Formula', 'FormulaText', 'FormulaConnector', 'FormulaTerm'}


def norm_label(s):
    s = (s or '').strip().strip('“”«» \u00a0')
    s = s.replace(' et ', ' and ').replace(' à ', ' to ')
    return s.strip('()').replace(')(', '.').strip(')')


LANG = {'cur': 'en'}


def _is_repealed_def(d):
    t = d.find('Text')
    return t is not None and t.find('Repealed') is not None


def first_en_term(d):
    """EN: the term being defined (first DefinedTermEn in the lead Text).
    FR: the English equivalent given in parentheses at the end: the first DefinedTermEn
    of the last Text element that contains any."""
    if LANG['cur'] == 'en':
        t = d.find('Text')
        xs = list(t.iter('DefinedTermEn')) if t is not None else []
        x = xs[0] if xs else None
    else:
        x = None
        for t in d.iter('Text'):
            xs = list(t.iter('DefinedTermEn'))
            if xs:
                x = xs[0]
    if x is None:
        return None
    k = re.sub(r'\s+', ' ', ''.join(x.itertext())).replace('\u00ad', '').strip().strip(',').strip().lower()
    return k


def key_of(e, idx):
    tag = e.tag
    if tag == 'Definition':
        k = first_en_term(e)
        return 'def:' + (k or f'#{idx}')
    if tag == 'FormulaGroup':
        return f'F{idx}'
    if tag == 'FormulaDefinition':
        return 'var:' + ''.join(e.findtext('FormulaTerm') or '').strip()
    return norm_label(e.findtext('Label'))


def children_units(e):
    out = {}
    counters = {}
    # direct unit children, descending through non-unit wrappers (Text, ContinuedX, etc.)
    def walk(node):
        for c in node:
            if c.tag in UNIT:
                if c.tag == 'Definition' and _is_repealed_def(c):
                    continue  # repealed definitions carry no text and no cross-language key
                n = counters.get(c.tag, 0)
                counters[c.tag] = n + 1
                k = key_of(c, n)
                kk = k
                j = 2
                while kk in out:
                    kk = f'{k}~{j}'; j += 1
                out[kk] = c
            elif c.tag in SKIP:
                continue
            else:
                walk(c)
    walk(e)
    return out


def own_text(e):
    parts = []
    def walk(node, top):
        if not top:
            if node.tag in UNIT or node.tag in SKIP:
                if node.tail and not top:
                    parts.append(node.tail)
                return
        if node.tag == 'FormulaTerm' and not top:
            parts.append(' ' + (node.text or '') + ' ')
            if node.tail: parts.append(node.tail)
            return
        if node.text:
            parts.append(node.text)
        for c in node:
            walk(c, False)
        if not top and node.tail:
            parts.append(node.tail)
        if node.tag in ('Text', 'FormulaText', 'FormulaConnector', 'ContinuedSectionSubsection',
                        'ContinuedParagraph', 'ContinuedSubparagraph', 'ContinuedClause',
                        'ContinuedDefinition', 'ContinuedFormulaParagraph', 'ContinuedSubclause'):
            parts.append(' ‖ ')  # block separator
    walk(e, True)
    return clean(''.join(parts))


def whole_text(e):
    parts = []
    def walk(node):
        if node.tag in SKIP:
            if node.tail: parts.append(node.tail)
            return
        if node.tag == 'Label':
            return
        if node.text: parts.append(node.text)
        if node.tag in UNIT:
            lab = node.findtext('Label')
            if lab: parts.append(' \u27e6' + lab.strip().strip('()').replace(')(', '.').strip(')') + '\u27e7 ')
        for c in node:
            walk(c)
        if node.tag in ('Text', 'FormulaText'):
            parts.append(' ‖ ')
        if node.tail: parts.append(node.tail)
    for c in e:
        if c.tag in SKIP: continue
        walk(c)
    return clean(''.join(parts))


def clean(s):
    s = s.replace('\u2002', ' ').replace('\u200d', '').replace('\u200b', '').replace('\u00ad', '')
    s = re.sub(r'[ \t\n\r]+', ' ', s)
    return s.strip()


def sections(root):
    body = root.find('Body')
    out = {}
    if body is None:
        return out
    for s in body.iter('Section'):
        k = norm_label(s.findtext('Label'))
        kk = k; j = 2
        while kk in out:
            kk = f'{k}~{j}'; j += 1
        out[kk] = s
    return out


def align(en, fr, path, code, out, stats, tags=None):
    tags = (tags or []) + [en.tag]
    LANG['cur'] = 'en'; ce = children_units(en)
    LANG['cur'] = 'fr'; cf = children_units(fr)
    if set(ce) == set(cf):
        te, tf = own_text(en), own_text(fr)
        if te or tf:
            out.append(dict(code=code, path=path, tags=tags, kind='own', tag=en.tag, en=te, fr=tf))
        for k in ce:
            align(ce[k], cf[k], path + [k], code, out, stats, tags)
    else:
        stats['restructured'] += 1
        out.append(dict(code=code, path=path, tags=tags, kind='whole', tag=en.tag,
                        en=whole_text(en), fr=whole_text(fr),
                        struct=dict(en_only=sorted(set(ce) - set(cf)), fr_only=sorted(set(cf) - set(ce)))))


def main():
    fe, ff, outp, code = sys.argv[1:5]
    re_ = ET.parse(fe).getroot(); rf = ET.parse(ff).getroot()
    se, sf = sections(re_), sections(rf)
    out = []
    stats = dict(restructured=0, en_sections=len(se), fr_sections=len(sf),
                 unmatched_en=sorted(set(se) - set(sf)), unmatched_fr=sorted(set(sf) - set(se)))
    for k in se:
        if k in sf:
            align(se[k], sf[k], [k], code, out, stats)
    with open(outp, 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    def labelpaths(secs, lang):
        LANG['cur'] = lang
        acc = set()
        def rec(e, p):
            acc.add('/'.join(p))
            for k, c in children_units(e).items():
                rec(c, p + [k])
        for k, sec in secs.items():
            rec(sec, [k])
        return sorted(acc)
    json.dump(dict(en=labelpaths(se, 'en'), fr=labelpaths(sf, 'fr')),
              open(outp.replace('.jsonl', '.paths.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    stats['units'] = len(out)
    stats['whole_units'] = sum(1 for r in out if r['kind'] == 'whole')
    print(json.dumps(dict(code=code, **{k: (v if not isinstance(v, list) else v[:20]) for k, v in stats.items()}), ensure_ascii=False))


if __name__ == '__main__':
    main()
