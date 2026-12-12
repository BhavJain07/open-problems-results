"""Minimal exact-value XLSX reader (stdlib only).

Numbers are returned as the decimal *string* stored in the sheet XML, so that
callers can convert them to fractions.Fraction exactly (no float rounding).
Works on a path or on any seekable file-like object (e.g. HTTP range reader).
"""
import re
import zipfile
import xml.etree.ElementTree as ET

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'pr': 'http://schemas.openxmlformats.org/package/2006/relationships'}
_M = '{%s}' % NS['m']
_CELL = re.compile(r'([A-Z]+)(\d+)')


def col2num(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n


def num2col(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


class Workbook:
    def __init__(self, f):
        self.z = zipfile.ZipFile(f)
        names = set(self.z.namelist())
        wb = ET.fromstring(self.z.read('xl/workbook.xml'))
        rels = ET.fromstring(self.z.read('xl/_rels/workbook.xml.rels'))
        rmap = {r.get('Id'): r.get('Target') for r in rels.findall('pr:Relationship', NS)}
        self.sheets = {}
        for s in wb.find('m:sheets', NS).findall('m:sheet', NS):
            rid = s.get('{%s}id' % NS['r'])
            t = rmap[rid]
            t = t.lstrip('/')
            if not t.startswith('xl/'):
                t = 'xl/' + t
            self.sheets[s.get('name')] = t
        self._ss = None
        self._has_ss = 'xl/sharedStrings.xml' in names

    @property
    def shared(self):
        if self._ss is None:
            self._ss = []
            if self._has_ss:
                for _, el in ET.iterparse(self.z.open('xl/sharedStrings.xml')):
                    if el.tag == _M + 'si':
                        self._ss.append(''.join(t.text or '' for t in el.iter(_M + 't')))
                        el.clear()
        return self._ss

    def read(self, name):
        """Return dict (row, col) -> (kind, text); kind in {'n','s','b','e'}."""
        out = {}
        for _, el in ET.iterparse(self.z.open(self.sheets[name])):
            if el.tag != _M + 'c':
                continue
            ref = el.get('r')
            t = el.get('t', 'n')
            v = el.find(_M + 'v')
            if t == 'inlineStr':
                is_ = el.find(_M + 'is')
                txt = ''.join(x.text or '' for x in is_.iter(_M + 't')) if is_ is not None else ''
                kind = 's'
            elif v is None or v.text is None:
                el.clear()
                continue
            elif t == 's':
                txt = self.shared[int(v.text)]
                kind = 's'
            elif t == 'str':
                txt = v.text
                kind = 's'
            elif t == 'b':
                txt, kind = v.text, 'b'
            elif t == 'e':
                txt, kind = v.text, 'e'
            else:
                txt, kind = v.text, 'n'
            m = _CELL.match(ref)
            out[(int(m.group(2)), col2num(m.group(1)))] = (kind, txt)
            el.clear()
        return out
