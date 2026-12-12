"""Dump the cell formulas of a BIFF8 .xls file (xlrd only exposes cached values).
Usage: python -I xls_formulas.py FILE.xls"""
import sys, struct
import xlrd
from xlrd import compdoc, formula

path = sys.argv[1]
bk = xlrd.open_workbook(path, formatting_info=False, on_demand=False)
data = open(path, 'rb').read()
cd = compdoc.CompDoc(data, logfile=open('/dev/null', 'w'))
mem, base, size = cd.locate_named_stream('Workbook')
pos = base
end = base + size
sheet = -1
out = []
while pos + 4 <= end:
    rc, ln = struct.unpack('<HH', mem[pos:pos+4])
    body = mem[pos+4:pos+4+ln]
    pos += 4 + ln
    if rc == 0x0809:  # BOF
        sheet += 1
    if rc == 0x0006:  # FORMULA
        row, col, xf = struct.unpack('<HHH', body[:6])
        cce = struct.unpack('<H', body[20:22])[0]
        rgce = body[22:22+cce]
        try:
            bk.formula_map = getattr(bk, 'formula_map', None)
            txt = formula.decompile_formula(bk, rgce, cce, fmlatype=formula.FMLA_TYPE_CELL,
                                            browx=row, bcolx=col, r1c1=0)
        except Exception as e:
            txt = 'ERR %r %s' % (e, rgce.hex())
        out.append((sheet, row, col, txt))
for s, r, c, t in out:
    print('sheet%d %s = %s' % (s - 1, xlrd.cellname(r, c), t))
