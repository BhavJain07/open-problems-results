"""Deterministic fact extraction from EN / FR legislative text.

extract(text, lang) -> dict with
  refs : set of normalized cross-reference tokens (e.g. '56.1.q.1', 'rel:a', 'sec:79')
  nums : set of numeric values (Fraction) not part of a cross-reference
  cmp  : dict value -> set of comparator classes attached to that number
"""
import re
from fractions import Fraction

SP = '[    ]'

# ---------- cross references ----------
# EN anchored: 56(1)(q.1)(ii)(A) ; FR anchored: 56(1)q.1)(ii)(A)
EN_CIT = re.compile(r'(?<![\w.$/,])(\d+(?:\.\d+)*)((?:\((?:\d+(?:\.\d+)*|[a-zA-Z]{1,4}(?:\.\d+)*)\))+)')
FR_CIT = re.compile(r'(?<![\w.$/,])(\d+(?:\.\d+)*)((?:\(\d+(?:\.\d+)*\))*)((?:[a-z]{1,3}(?:\.\d+)*\))?)((?:\((?:[ivxl]+|[A-Z]{1,4})(?:\.\d+)*\))*)')
EN_REL = re.compile(r'(?<![\w)])\(((?:[a-z]|aa|bb|cc|dd|ee|ff|gg|hh|ii|jj|kk|ll|mm|nn|oo|pp|qq|rr|ss|tt|uu|vv|ww|xx|yy|zz)(?:\.\d+)*|[ivxl]+(?:\.\d+)*|[A-Z]{1,4}(?:\.\d+)*|\d{1,3}(?:\.\d+)*)\)')
FR_REL_LETTER = re.compile(r'(?<![\w(.’\'-])((?:([a-z])\2?)(?:\.\d+)*)\)')
FR_REL_PAREN = re.compile(r'(?<![\w)])\(([ivxl]+(?:\.\d+)*|[A-Z]{1,4}(?:\.\d+)*|\d{1,3}(?:\.\d+)*)\)')
EN_SECKW = re.compile(r'\b(?:sections?|items?)\s+((?:\d+(?:\.\d+)*)(?:(?:\s*,\s*|\s+(?:and|or|to)\s+|,\s+(?:and|or)\s+)\d+(?:\.\d+)*)*)(?!\d|\(|\.\d)')
FR_SECKW = re.compile(r'\barticles?\s+((?:\d+(?:\.\d+)*)(?:(?:\s*,\s*|\s+(?:et|ou|à)\s+)\d+(?:\.\d+)*)*)(?!\d|\(|\.\d)')
ROMAN_SET = set('i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi xvii xviii xix xx'.split())


def parts(s):
    return re.findall(r'\(([^()]*)\)', s)


def _expand(a, b):
    """expand a range between two normalized tokens of the same shape."""
    pa, pb = a.split('/'), b.split('/')
    if len(pa) != len(pb) or pa[:-1] != pb[:-1]:
        return []
    x, y = pa[-1], pb[-1]
    pre = '/'.join(pa[:-1])
    pre = pre + '/' if pre else ''
    if x.isdigit() and y.isdigit() and 0 < int(y) - int(x) < 60:
        return [pre + str(i) for i in range(int(x), int(y) + 1)]
    if len(x) == 1 and len(y) == 1 and x.islower() and y.islower() and x < y:
        return [pre + chr(i) for i in range(ord(x), ord(y) + 1)]
    return []


def refs_and_strip(text, lang):
    toks = []  # (start, end, token)
    t = text
    if lang == 'en':
        for m in EN_CIT.finditer(t):
            toks.append((m.start(), m.end(), '/'.join([m.group(1)] + parts(m.group(2)))))
    else:
        for m in FR_CIT.finditer(t):
            if not (m.group(2) or m.group(3) or m.group(4)):
                continue
            p = [m.group(1)] + parts(m.group(2))
            if m.group(3):
                p.append(m.group(3)[:-1])
            p += parts(m.group(4))
            toks.append((m.start(), m.end(), '/'.join(p)))
    covered = [(a, b) for a, b, _ in toks]

    def free(a, b):
        return all(b <= x or a >= y for x, y in covered)
    kw = EN_SECKW if lang == 'en' else FR_SECKW
    for m in kw.finditer(t):
        for n in re.finditer(r'\d+(?:\.\d+)*', m.group(1)):
            a, b = m.start(1) + n.start(), m.start(1) + n.end()
            if free(a, b):
                toks.append((a, b, n.group(0)))
                covered.append((a, b))
    if lang == 'en':
        rels = [(m.start(), m.end(), m.group(1)) for m in EN_REL.finditer(t)]
    else:
        rels = [(m.start(), m.end(), m.group(1)) for m in FR_REL_LETTER.finditer(t)]
        rels += [(m.start(), m.end(), m.group(1)) for m in FR_REL_PAREN.finditer(t)]
    for a, b, g in rels:
        if free(a, b):
            toks.append((a, b, 'rel:' + g))
            covered.append((a, b))
    toks.sort()
    out = set(x[2] for x in toks)
    # range expansion
    conn = r'\s+(?:to|à)\s+' if True else ''
    for (a1, b1, k1), (a2, b2, k2) in zip(toks, toks[1:]):
        if re.fullmatch(conn, t[b1:a2]):
            r1, r2 = k1.replace('rel:', ''), k2.replace('rel:', '')
            pre = 'rel:' if k1.startswith('rel:') and k2.startswith('rel:') else ''
            if (k1.startswith('rel:')) == (k2.startswith('rel:')):
                out.update(pre + e for e in _expand(r1, r2))
    # strip
    chars = list(t)
    for a, b, _ in toks:
        for i in range(a, b):
            chars[i] = ' '
    return out, ''.join(chars)


# ---------- numbers ----------
EN_UNITS = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
            'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14,
            'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
EN_TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70,
           'eighty': 80, 'ninety': 90}
EN_FRAC = {'one-half': Fraction(1, 2), 'one half': Fraction(1, 2), 'half': Fraction(1, 2),
           'one-quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4),
           'two-thirds': Fraction(2, 3), 'two thirds': Fraction(2, 3),
           'three-quarters': Fraction(3, 4), 'three quarters': Fraction(3, 4),
           'one-third': Fraction(1, 3), 'one third': Fraction(1, 3)}
FR_UNITS = {'deux': 2, 'trois': 3, 'quatre': 4, 'cinq': 5, 'six': 6, 'sept': 7, 'huit': 8,
            'neuf': 9, 'dix': 10, 'onze': 11, 'douze': 12, 'treize': 13, 'quatorze': 14,
            'quinze': 15, 'seize': 16, 'dix-sept': 17, 'dix-huit': 18, 'dix-neuf': 19}
FR_TENS = {'vingt': 20, 'trente': 30, 'quarante': 40, 'cinquante': 50, 'soixante': 60,
           'soixante-dix': 70, 'quatre-vingt': 80, 'quatre-vingts': 80, 'quatre-vingt-dix': 90}
FR_FRAC = {'moitié': Fraction(1, 2), 'demi': Fraction(1, 2), 'demie': Fraction(1, 2),
           'deux tiers': Fraction(2, 3), 'trois quarts': Fraction(3, 4),
           'un quart': Fraction(1, 4), 'le quart': Fraction(1, 4), 'le tiers de': Fraction(1, 3), 'le tiers du': Fraction(1, 3), 'le tiers des': Fraction(1, 3), 'un tiers de': Fraction(1, 3), 'un tiers du': Fraction(1, 3), 'un tiers des': Fraction(1, 3)}


def _wordnum_re(units, tens, extra):
    u = '|'.join(sorted(units, key=len, reverse=True))
    te = '|'.join(sorted(tens, key=len, reverse=True))
    return re.compile(r'\b(?:(?:' + te + r')(?:[- ](?:et[- ])?(?:un|une|' + u + r'))?|' + u + r')' + extra + r'\b', re.I)


EN_W = _wordnum_re(EN_UNITS, EN_TENS, r'(?:\s+(?:hundred|thousand|million))?')
FR_W = _wordnum_re(FR_UNITS, FR_TENS, r'(?:[\s-]+(?:cents?|mille|millions?))?')


def _wordval(s, lang):
    s = s.lower().replace('-', ' ')
    units = EN_UNITS if lang == 'en' else {k.replace('-', ' '): v for k, v in FR_UNITS.items()}
    tens = EN_TENS if lang == 'en' else {k.replace('-', ' '): v for k, v in FR_TENS.items()}
    mult = 1
    for w, m in (('hundred', 100), ('thousand', 1000), ('million', 10**6), ('cents', 100), ('cent', 100), ('mille', 1000), ('millions', 10**6)):
        if s.endswith(' ' + w):
            s = s[: -len(w) - 1].strip(); mult = m; break
    s = s.replace(' et ', ' ')
    ws = s.split()
    best = None
    # greedy: try longest tens key prefix
    for tk in sorted(tens, key=len, reverse=True):
        if s == tk or s.startswith(tk + ' '):
            rest = s[len(tk):].strip()
            if not rest:
                best = tens[tk]
            elif rest in ('un', 'une'):
                best = tens[tk] + 1
            elif rest in units:
                best = tens[tk] + units[rest]
            break
    if best is None and s in units:
        best = units[s]
    if best is None:
        return None
    return best * mult


EN_WV = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
         'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
         'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30,
         'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
EN_MULT = {'hundred': 100, 'thousand': 1000, 'million': 10**6}
EN_ORD = {'fourth': 'four', 'fifth': 'five', 'sixth': 'six', 'seventh': 'seven', 'eighth': 'eight', 'ninth': 'nine',
          'tenth': 'ten', 'eleventh': 'eleven', 'twelfth': 'twelve', 'thirteenth': 'thirteen', 'fourteenth': 'fourteen',
          'fifteenth': 'fifteen', 'sixteenth': 'sixteen', 'seventeenth': 'seventeen', 'eighteenth': 'eighteen',
          'nineteenth': 'nineteen', 'twentieth': 'twenty', 'thirtieth': 'thirty', 'fortieth': 'forty',
          'fiftieth': 'fifty', 'sixtieth': 'sixty', 'seventieth': 'seventy', 'eightieth': 'eighty',
          'ninetieth': 'ninety', 'hundredth': 'hundred', 'thousandth': 'thousand'}
FR_WV = {'zéro': 0, 'un': 1, 'une': 1, 'deux': 2, 'trois': 3, 'quatre': 4, 'cinq': 5, 'six': 6, 'sept': 7, 'huit': 8,
         'neuf': 9, 'dix': 10, 'onze': 11, 'douze': 12, 'treize': 13, 'quatorze': 14, 'quinze': 15, 'seize': 16,
         'vingt': 20, 'vingts': 20, 'trente': 30, 'quarante': 40, 'cinquante': 50, 'soixante': 60}
FR_MULT = {'cent': 100, 'cents': 100, 'mille': 1000, 'million': 10**6, 'millions': 10**6}


def _fr_ord(w):
    if not w.endswith('ième'):
        return None
    b = w[:-4]
    for c in (b, b + 'e', b.replace('cinqu', 'cinq'), b.replace('neuv', 'neuf'), b + 's'):
        if c in FR_WV or c in FR_MULT:
            return c
    return None


def _word_runs(t, lang):
    """yield (value, start, end, nwords) for maximal runs of number words."""
    if lang == 'en':
        vocab = set(EN_WV) | set(EN_MULT) | set(EN_ORD)
        conn = {'and'}
    else:
        vocab = set(FR_WV) | set(FR_MULT)
        conn = {'et'}
    toks = [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[A-Za-zÀ-ÿ]+", t)]
    i = 0
    while i < len(toks):
        w = toks[i][0].lower()
        ow = _fr_ord(w) if lang == 'fr' else EN_ORD.get(w)
        if w not in vocab and not ow:
            i += 1; continue
        j = i; words = []
        while j < len(toks):
            w = toks[j][0].lower()
            ow = _fr_ord(w) if lang == 'fr' else EN_ORD.get(w)
            gap = t[toks[j - 1][2]:toks[j][1]] if j > i else ''
            if j > i and not re.fullmatch(r'[\s-]+', gap):
                break
            if w in conn and j > i and j + 1 < len(toks) and toks[j + 1][0].lower() in vocab and words and (
                    (lang == 'en' and words[-1] in EN_MULT) or
                    (lang == 'fr' and words[-1] in ('vingt', 'trente', 'quarante', 'cinquante', 'soixante')
                     and toks[j + 1][0].lower() in ('un', 'une', 'onze'))):
                j += 1; continue
            if w in vocab or ow:
                words.append(ow or w)
                j += 1
                if ow:
                    break
            else:
                break
        if not words:
            i += 1; continue
        WV, MU = (EN_WV, EN_MULT) if lang == 'en' else (FR_WV, FR_MULT)
        total = cur = 0
        for k, w in enumerate(words):
            if w in MU:
                m = MU[w]
                if m == 100:
                    cur = (cur or 1) * 100
                else:
                    total += (cur or 1) * m; cur = 0
            elif lang == 'fr' and w in ('vingt', 'vingts') and k > 0 and words[k - 1] == 'quatre':
                cur = cur - 4 + 80
            else:
                cur += WV[w]
        yield total + cur, toks[i][1], toks[j - 1][2], len(words)
        i = j


GATE = {'on': True}
UNIT_AFTER = {
    'en': re.compile(r'(?:[\s-]+(?:clear|consecutive|calendar|business|full|working|additional|more|further))?[\s-]+(?:days?|months?|years?|weeks?|hours?|minutes?|cents?|dollars|per\s+cent|percent|kilometres?|metres?|litres?|kilograms?|grams?|employees|members|times|hundredths?|thousandths?)\b', re.I),
    'fr': re.compile(r'[\s-]+(?:(?:jours?|mois|ans|années?|semaines?|heures?|minutes?|cents|dollars|%|kilomètres?|mètres?|litres?|kilogrammes?|grammes?|employés|membres|fois|centièmes?|millièmes?)\b|%)', re.I)}


def numbers(text, lang):
    """return list of (value, start, end, kind)."""
    out = []
    t = text
    taken = []

    def add(v, a, b, kind):
        taken.append((a, b))
        out.append((v, a, b, kind))

    def free(a, b):
        return all(b <= x or a >= y for x, y in taken)
    if lang == 'fr':
        t = re.sub(r'pour cent', '%       ', t)  # same length
    # fractions written with digits
    for m in re.finditer(r'(?<![\w.,/])(\d{1,3})/(\d{1,3})(?![\w/]|[.,]\d)', t):
        if int(m.group(2)) != 0:
            add(Fraction(int(m.group(1)), int(m.group(2))), m.start(), m.end(), 'frac')
    if lang == 'en':
        rx = r'(?<![\w.,])(?<![A-Z]-)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?:st|nd|rd|th)?(?![\w]|\.\d|,\d{3})'
        conv = lambda g: Fraction(g.replace(',', ''))
    else:
        rx = r'(?<![\w.,])(?<![A-Z]-)(\d{1,3}(?:' + SP + r'\d{3})+|\d+)(?:[,.](\d+))?(?:e|er|re|ième)?(?![\w]|[,.]\d|' + SP + r'\d{3}\b)'
        conv = lambda g: Fraction(re.sub(SP, '', g))
    for m in re.finditer(rx, t):
        if free(m.start(), m.end()):
            v = conv(m.group(1)) + (Fraction('0.' + m.group(2)) if m.group(2) else 0)
            mm = re.match(r'\s+(million|millions|billion|milliard|milliards)\b', t[m.end():])
            end = m.end()
            if mm:
                v *= 10**6 if mm.group(1).startswith('million') else 10**9
                end += mm.end()
            add(v, m.start(), end, 'n')
    FR_ = EN_FRAC if lang == 'en' else FR_FRAC
    for k, v in sorted(FR_.items(), key=lambda x: -len(x[0])):
        for m in re.finditer(r'\b' + re.escape(k) + r'\b', t, re.I):
            if free(m.start(), m.end()):
                add(v, m.start(), m.end(), 'wfrac')
    for v, a, b, n in _word_runs(t, lang):
        if not free(a, b):
            continue
        w = t[a:b].lower()
        if lang == 'fr':
            if w in ('neuf', 'neuve') and not re.match(r'\s+(?:jours|mois|ans|années|semaines|heures|%)', t[b:]):
                continue
            if w == 'deux' and re.search(r'\b(?:les|ces|des|aux)\s+$', t[max(0, a - 6):a], re.I) and \
                    not re.match(r'\s+(?:jours|mois|ans|années|semaines|heures|%|fois)', t[b:]):
                continue
        if w in ('deuxième', 'troisième', 'second', 'third'):
            continue
        # keep spelled-out numbers only when they quantify a unit (time, money, measure)
        if GATE['on'] and not UNIT_AFTER[lang].match(t[b:b + 40]):
            continue
        add(Fraction(v), a, b, 'w')
    return out


# comparator immediately preceding a number (base phrases; negation handled separately)
EN_CMP = [
    (r'(?:at least|a minimum of|minimum of|or more than|equal to or greater than|equal to or more than|equal or exceed|equals or exceeds|is equal to or exceeds)', 'ge'),
    (r'(?:at most|up to|a maximum of|maximum of|within|equal to or less than|or less than|is equal to or less than)', 'le'),
    (r'(?:more than|greater than|exceeds?|exceeding|exceeded|in excess of|over|after|longer than)', 'gt'),
    (r'(?:less than|fewer than|under|before|shorter than|younger than)', 'lt'),
]
FR_CMP = [
    (r'(?:au moins|au minimum|minimum de|égale? ou supérieure? à|égaux ou supérieurs à)', 'ge'),
    (r'(?:au plus|au maximum|maximum de|jusqu’à|dans les|égale? ou inférieure? à|égaux ou inférieurs à)', 'le'),
    (r'(?:plus de|supérieure?s? à|excède|excèdent|excédant|dépasse|dépassent|dépassant|après)', 'gt'),
    (r'(?:moins de|inférieure?s? à|avant)', 'lt'),
]
EN_CMP_POST = [(r'^\s*(?:\w+\s+){0,2}or (?:more|older|over|greater|longer)', 'ge'),
               (r'^\s*(?:\w+\s+){0,2}or (?:less|fewer|younger|under)', 'le')]
FR_CMP_POST = [(r'^\s*(?:\S+\s+){0,2}ou plus', 'ge'), (r'^\s*(?:\S+\s+){0,2}(?:ou moins|et moins)', 'le')]
FLIP = {'gt': 'le', 'lt': 'ge', 'ge': 'lt', 'le': 'gt'}
NEG = {'en': re.compile(r'\b(?:not|no|never)\b(?:\s+(?:to|be|been|being|exceed))?\s*$', re.I),
       'fr': re.compile(r'(?:\bne\b|\bn’|\bnon\b)(?:\s*\S+){0,3}\s*$', re.I)}


def comparators(text, nums, lang):
    pre = EN_CMP if lang == 'en' else FR_CMP
    post = EN_CMP_POST if lang == 'en' else FR_CMP_POST
    res = {}
    for v, a, b, kind in nums:
        left = re.sub(r'(?:\$|à|de|d’|of|the|a|an|\s)*$', '', text[max(0, a - 60):a])
        right = text[b:b + 40]
        c = None
        for rx, cls in pre:
            m = re.search(r'\b' + rx + r'$', left, re.I)
            if m:
                c = cls
                temporal = re.match(r'(?:after|before|avant|après)$', m.group(0).strip(), re.I)
                if cls in ('gt', 'lt') and not temporal and NEG[lang].search(left[:m.start()]):
                    c = FLIP[cls]
                break
        for rx, cls in post:
            if re.search(rx, right, re.I):
                c = cls; break
        if c:
            res.setdefault(v, set()).add(c)
    return res


def extract(text, lang):
    refs, stripped = refs_and_strip(text, lang)
    ns = numbers(stripped, lang)
    vals = set(v for v, *_ in ns)
    return dict(refs=refs, nums=vals, numlist=ns, cmp=comparators(stripped, ns, lang), stripped=stripped)


# ---------- dates ----------
import datetime as _dt
EN_MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july',
                                              'august', 'september', 'october', 'november', 'december'])}
FR_MONTHS = {m: i + 1 for i, m in enumerate(['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet',
                                              'août', 'septembre', 'octobre', 'novembre', 'décembre'])}
EN_DATE = re.compile(r'\b(' + '|'.join(m.capitalize() for m in EN_MONTHS) + r')\s+(\d{1,2}),\s+(\d{4})')
FR_DATE = re.compile(r'\b(1er|\d{1,2})' + SP + r'+(' + '|'.join(FR_MONTHS) + r')' + SP + r'+(\d{4})')
EN_DPRE = [(r'(?:on or after|after or on|beginning on|commencing on|starting on|from)\s*$', 0),
           (r'(?:after)\s*$', 1), (r'(?:on or before|not later than|no later than|until|up to|ending on)\s*$', 0),
           (r'(?:before|prior to)\s*$', -1)]
FR_DPRE = [(r'(?:à compter du|à partir du|depuis le|dès le)\s*$', 0),
           (r'(?:après le|après|suivant le|qui suit le|postérieure?s? au)\s*$', 1),
           (r'(?:au plus tard le|jusqu’au|jusqu\'au)\s*$', 0),
           (r'(?:avant le|antérieure?s? au)\s*$', -1)]


def dates_and_strip(text, lang):
    """return (set of canonical date points, text with dates blanked).
    'after D' and 'on or after D+1' map to the same canonical day; likewise for 'before'."""
    rx, pre, months = (EN_DATE, EN_DPRE, EN_MONTHS) if lang == 'en' else (FR_DATE, FR_DPRE, FR_MONTHS)
    out = set(); chars = list(text)
    for m in rx.finditer(text):
        try:
            if lang == 'en':
                d = _dt.date(int(m.group(3)), months[m.group(1).lower()], int(m.group(2)))
            else:
                d = _dt.date(int(m.group(3)), months[m.group(2).lower()], 1 if m.group(1) == '1er' else int(m.group(1)))
        except ValueError:
            continue
        left = text[max(0, m.start() - 30):m.start()]
        shift = 0
        for r, s in pre:
            if re.search(r, left, re.I):
                shift = s; break
        out.add((d + _dt.timedelta(days=shift)).isoformat())
        for i in range(m.start(), m.end()):
            chars[i] = ' '
    # month-year forms: 'after June 2006' == 'on or after July 1, 2006'; 'before July 2006' == 'on or before June 30, 2006'
    text2 = ''.join(chars)
    mrx = (r'\b(after|before|from|until|in)?\s*(' + '|'.join(m.capitalize() for m in EN_MONTHS) + r')\s+(\d{4})\b') if lang == 'en' else \
          (r'(?:\b(après|avant|dès|depuis|jusqu’à|en)\s+)?\b(' + '|'.join(FR_MONTHS) + r')' + SP + r'+(\d{4})\b')
    for m in re.finditer(mrx, text2, 0 if lang == 'en' else re.I):
        mo = months[m.group(2).lower()]; y = int(m.group(3))
        first = _dt.date(y, mo, 1)
        nxt = _dt.date(y + (mo == 12), mo % 12 + 1, 1)
        w = (m.group(1) or '').lower()
        if w in ('after', 'après'):
            out.add(nxt.isoformat())
        elif w in ('before', 'avant'):
            out.add((first - _dt.timedelta(days=1)).isoformat())
        else:
            out.add(f'{y:04d}-{mo:02d}')
        for i in range(m.start(), m.end()):
            chars[i] = ' '
    return out, ''.join(chars)


_PLUR = {'en': re.compile(r'\b(?:two|2) or more\b|\bone or more\b', re.I),
         'fr': re.compile(r'\b(?:deux|2) ou plusieurs\b|\bun ou plusieurs\b|\bune ou plusieurs\b', re.I)}


def extract(text, lang, path=None, tags=None):  # noqa: F811  (overrides the simple version above)
    from refs import extract_refs
    text = _PLUR[lang].sub(' ', text)
    dates, text = dates_and_strip(text, lang)
    refs, stripped = extract_refs(text, lang, path or [], tags or [])
    ns = numbers(stripped, lang)
    vals = set(v for v, *_ in ns)
    return dict(refs=refs, nums=vals, dates=dates, numlist=ns, cmp=comparators(stripped, ns, lang), stripped=stripped)


def all_values(text, lang, path=None, tags=None):
    """ungated numeric values (spelled-out numbers kept even without a unit)."""
    GATE['on'] = False
    try:
        return extract(text, lang, path, tags)['nums']
    finally:
        GATE['on'] = True
