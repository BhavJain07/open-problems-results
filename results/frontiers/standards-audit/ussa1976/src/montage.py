"""Make contact sheets of candidate cells for visual confirmation.
Each tile: the cell crop (300 dpi, padded) plus the index and the model value.
Usage: python3 -I montage.py cand.csv pages_dir out_prefix [per_sheet]
"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import csv
import sys
from PIL import Image, ImageDraw

rows = list(csv.DictReader(open(sys.argv[1])))
pages = sys.argv[2]
prefix = sys.argv[3]
per = int(sys.argv[4]) if len(sys.argv) > 4 else 40
TW, TH = 760, 46
cache = {}
for s in range(0, len(rows), per):
    chunk = rows[s:s + per]
    sheet = Image.new('L', (TW * 2, TH * ((len(chunk) + 1) // 2)), 255)
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(chunk):
        pg = int(r['page'])
        if pg not in cache:
            cache.clear()
            cache[pg] = Image.open('%s/p-%03d.png' % (pages, pg)).convert('L')
        im = cache[pg]
        x0, y0, x1, y1 = map(int, r['box'].split(','))
        crop = im.crop((x0 - 30, y0 - 8, x1 + 90, y1 + 8))
        crop = crop.resize((int(crop.width * 0.9), int(crop.height * 0.9)))
        ox = (i % 2) * TW
        oy = (i // 2) * TH
        d.text((ox + 2, oy + 4), '%d' % (s + i), fill=0)
        sheet.paste(crop, (ox + 40, oy + 2))
        d.text((ox + 40 + crop.width + 8, oy + 4), '%s %s %s' % (r['col'], r['alt'], r['model'][:8]), fill=0)
        d.text((ox + 40 + crop.width + 8, oy + 22), 'A=%s B=%s' % (r['readA'], r['readB']), fill=0)
    sheet.save('%s_%02d.png' % (prefix, s // per))
print('sheets', (len(rows) + per - 1) // per)
