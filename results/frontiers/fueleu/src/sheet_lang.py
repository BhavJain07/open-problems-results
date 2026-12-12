"""Stack image number(s) across all language versions into one PNG for visual comparison."""
import sys, os
from PIL import Image, ImageDraw
base, out = sys.argv[1], sys.argv[2]; idxs = [int(x) for x in sys.argv[3].split(',')]
langs = sorted(d[4:] for d in os.listdir(base) if d.startswith('img_') and d != 'img_2776')
rows = []
for L in langs:
    for i in idxs:
        p = f'{base}/img_{L}/img{i:02d}.jpg'
        if os.path.exists(p): rows.append((f'{L}{i}', Image.open(p).convert('RGB')))
W = max(im.width for _, im in rows) + 70; H = sum(im.height + 4 for _, im in rows)
S = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(S); y = 0
for lab, im in rows:
    dr.text((2, y + 4), lab, fill='red'); S.paste(im, (68, y)); y += im.height + 4
S.save(out)
