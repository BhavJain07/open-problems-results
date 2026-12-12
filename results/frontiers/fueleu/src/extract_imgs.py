"""Extract base64 inline images from a Cellar XHTML file, in document order."""
import sys, re, base64, os
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
t = open(src, encoding='utf-8').read()
for n, m in enumerate(re.finditer(r'src="data:image/(\w+);base64,([^"]+)"', t)):
    open(os.path.join(outdir, f'img{n:02d}.{m.group(1)}'), 'wb').write(base64.b64decode(m.group(2)))
    print(n, m.group(1), len(m.group(2)))
