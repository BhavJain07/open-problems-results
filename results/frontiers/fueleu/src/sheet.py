"""Stack images vertically with index labels into one PNG (contact sheet)."""
import sys, glob, os
from PIL import Image, ImageDraw
d, out, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
ims = [(i, Image.open(os.path.join(d, f'img{i:02d}.jpg')).convert('RGB')) for i in range(lo, hi)]
W = max(im.width for _, im in ims) + 60; H = sum(im.height + 8 for _, im in ims)
S = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(S); y = 0
for i, im in ims:
    dr.text((2, y + 4), str(i), fill='red'); S.paste(im, (55, y)); y += im.height + 8
    dr.line([(0, y - 4), (W, y - 4)], fill=(200, 200, 200))
S.save(out)
