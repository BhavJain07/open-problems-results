"""Cross-reference extraction with resolution of relative references.

A reference is canonicalised to a tuple of labels from the section down, e.g.
  EN 'subparagraph 147(2)(k)(vi)'  ->  ('147','2','k','vi')
  FR 'sous-alinéa (2)k)(iv)' inside s.147(10)(a) -> ('147','2','k','iv')
Relative references are resolved against the structural path of the unit.
"""
import re

LEVEL = {'Section': 0, 'Subsection': 1, 'Paragraph': 2, 'Subparagraph': 3, 'Clause': 4,
         'Subclause': 5, 'Subsubclause': 6}
ROMAN = re.compile(r'^[ivxl]+$')
CROMAN = re.compile(r'^[IVXL]+$')
NUM = r'\d+(?:\.\d+)*'
PNUM = r'\d{1,3}(?:\.\d+)*'
LOW = r'(?:[a-z]{1,2})(?:\.\d+)*'
ROM = r'[ivxl]+(?:\.\d+)*'
CAP = r'(?:[A-Z]|[IVX]{2,4})(?:\.\d+)*'

# EN: section number glued to a parenthesised chain, or a bare chain
EN_CHAIN = re.compile(r'(?<![\w.)/$,])(' + NUM + r')?((?:\((?:' + PNUM + '|' + LOW + '|' + CAP + r')\))+)')
# FR: 147(2)k)(iv)(A) ; (2)k)(iv) ; k)(iv) ; (iv)(A)
FR_CHAIN = re.compile(r'(?<![\w.)/$,’\'-])(' + NUM + r')?((?:\(' + PNUM + r'\))*)((?:[a-z]{1,2}(?:\.\d+)*\))?)((?:\((?:' + ROM + '|' + CAP + r')\))*)')
EN_KW = re.compile(r'\b(subsubclauses?|subclauses?|clauses?|subparagraphs?|paragraphs?|subsections?|sections?|items?)\b[^.;:]{0,60}$', re.I)
FR_KW = re.compile(r'\b(sous-divisions?|subdivisions?|divisions?|sous-alinéas?|alinéas?|paragraphes?|articles?)\b[^.;:]{0,60}$', re.I)
KWLEVEL = {'section': 0, 'item': 0, 'subsection': 1, 'paragraph': 2, 'subparagraph': 3, 'clause': 4,
           'subclause': 5, 'subsubclause': 6,
           'article': 0, 'paragraphe': 1, 'alinéa': 2, 'sous-alinéa': 3, 'division': 4,
           'subdivision': 5, 'sous-division': 6}
EN_SECKW = re.compile(r'\b(?:[Ss]ections?|[Ii]tems?)\s+((?:' + NUM + r')(?:(?:\s*,\s*|\s+(?:and|or|to)\s+|,\s+(?:and|or)\s+)' + NUM + r')*)(?!\d|\(|\.\d)')
FR_SECKW = re.compile(r'\b[Aa]rticles?\s+((?:' + NUM + r')(?:(?:\s*,\s*|\s+(?:et|ou|à)\s+)' + NUM + r')*)(?!\d|\(|\.\d)')


def _kwlevel(text, pos, lang):
    m = (EN_KW if lang == 'en' else FR_KW).search(text[max(0, pos - 90):pos])
    if not m:
        return None
    w = m.group(1).lower()
    w = w[:-1] if w.endswith('s') and w[:-1] in KWLEVEL else w
    return KWLEVEL.get(w)


def _levels(elems, start_level, hint):
    """assign structural levels to chain elements by shape."""
    out = []
    prev = start_level
    for i, e in enumerate(elems):
        base = e.split('.')[0]
        if re.fullmatch(r'\d+', base):
            lv = 1
        elif base.islower():
            if i == 0 and prev < 1 and hint is not None and hint >= 2:
                lv = 3 if (hint == 3 and ROMAN.match(base)) else 2
            elif prev >= 2 and ROMAN.match(base):
                lv = 3
            elif i == 0 and prev < 1 and hint is None:
                lv = 3 if (ROMAN.match(base) and len(base) > 1) else 2
            else:
                lv = 2
        else:
            if prev >= 4 and CROMAN.match(base):
                lv = 5
            elif i == 0 and hint == 5 and CROMAN.match(base):
                lv = 5
            else:
                lv = 4
        out.append(lv)
        prev = lv
    return out


def _path_prefix(path, tags, level):
    pre, lvs = [], []
    for k, t in zip(path, tags):
        lv = LEVEL.get(t)
        if lv is None:  # definitions / formula pieces: opaque, kept in order
            pre.append(k); lvs.append(1.5)
            continue
        if lv >= level:
            break
        pre.append(k); lvs.append(lv)
    return pre, lvs


SPANS = {}
SEP = re.compile(r'\s*(?:,\s*)?(?:(?:or|and|to|nor|ou|et|à|ni)\s+)?$')


def extract_refs(text, lang, path, tags):
    toks = []
    covered = []
    rx = EN_CHAIN if lang == 'en' else FR_CHAIN
    for m in rx.finditer(text):
        if lang == 'en':
            sec, chain = m.group(1), re.findall(r'\(([^()]*)\)', m.group(2))
            if not chain:
                continue
            raw = chain
        else:
            sec = m.group(1)
            raw = re.findall(r'\(([^()]*)\)', m.group(2))
            if m.group(3):
                raw.append(m.group(3)[:-1])
            raw += re.findall(r'\(([^()]*)\)', m.group(4))
            if not raw:
                continue
            # FR paren lowercase is always roman (subparagraph); letters are written 'a)'
        hint = _kwlevel(text, m.start(), lang)
        if lang == 'fr':
            # shapes are unambiguous in French
            lv = []
            for e in raw:
                b = e.split('.')[0]
                if re.fullmatch(r'\d+', b):
                    lv.append(1)
                elif b.islower():
                    lv.append(2 if (m.group(3) and e == m.group(3)[:-1]) else 3)
                else:
                    lv.append(5 if (lv and lv[-1] >= 4 and CROMAN.match(b)) or (not lv and hint == 5) else 4)
        else:
            lv = _levels(raw, 0 if sec else -1, hint)
        if sec:
            canon, clv = [sec] + raw, [0] + lv
        else:
            prev = toks[-1] if toks else None
            if prev and prev[4] is not None and SEP.fullmatch(text[prev[1]:m.start()]) and m.start() - prev[1] < 12:
                pc, pl = prev[3], prev[4]
                k = next((i for i, x in enumerate(pl) if x >= lv[0]), len(pl))
                canon, clv = pc[:k] + raw, pl[:k] + lv
            else:
                pre, plv = _path_prefix(path, tags, lv[0])
                canon, clv = pre + raw, plv + lv
        toks.append((m.start(), m.end(), '/'.join(canon), canon, clv))
        covered.append((m.start(), m.end()))

    def free(a, b):
        return all(b <= x or a >= y for x, y in covered)
    for m in (EN_SECKW if lang == 'en' else FR_SECKW).finditer(text):
        for n in re.finditer(NUM, m.group(1)):
            a, b = m.start(1) + n.start(), m.start(1) + n.end()
            if free(a, b):
                toks.append((a, b, n.group(0), [n.group(0)], None))
                covered.append((a, b))
    toks.sort(key=lambda x: x[0])
    out = set(t[2] for t in toks)
    SPANS.clear()
    for t in toks:
        SPANS.setdefault(t[2], text[max(0, t[0] - 70):t[1] + 30])
    for (a1, b1, k1, *_), (a2, b2, k2, *_) in zip(toks, toks[1:]):
        if re.fullmatch(r'\s+(?:to|à)\s+', text[b1:a2]):
            out.update(_expand(k1, k2))
    chars = list(text)
    for a, b, *_ in toks:
        for i in range(a, b):
            chars[i] = ' '
    return out, ''.join(chars)


def _expand(a, b):
    pa, pb = a.split('/'), b.split('/')
    if len(pa) != len(pb) or pa[:-1] != pb[:-1]:
        return []
    x, y = pa[-1], pb[-1]
    pre = '/'.join(pa[:-1])
    pre = pre + '/' if pre else ''
    if x.isdigit() and y.isdigit() and 0 < int(y) - int(x) < 60:
        return [pre + str(i) for i in range(int(x), int(y) + 1)]
    if len(x) == 1 and len(y) == 1 and x.islower() and y.islower() and x < y and not (ROMAN.match(x) and ROMAN.match(y)):
        return [pre + chr(i) for i in range(ord(x), ord(y) + 1)]
    R = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv']
    if x in R and y in R and R.index(x) < R.index(y):
        return [pre + r for r in R[R.index(x):R.index(y) + 1]]
    if len(x) == 1 and len(y) == 1 and x.isupper() and y.isupper() and x < y:
        return [pre + chr(i) for i in range(ord(x), ord(y) + 1)]
    return []


def related(x, y):
    """equal, ancestor or descendant"""
    return x == y or y.startswith(x + '/') or x.startswith(y + '/')
