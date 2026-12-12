import sys, re, html
src, dst = sys.argv[1], sys.argv[2]
raw = open(src, 'rb').read().decode('utf-8', 'replace')
raw = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', raw)
raw = re.sub(r'(?i)<br\s*/?>', '\n', raw)
raw = re.sub(r'(?i)</(p|div|tr|li|h[1-6]|table|section)>', '\n', raw)
raw = re.sub(r'(?i)</t[dh]>', ' | ', raw)
raw = re.sub(r'<[^>]+>', ' ', raw)
raw = html.unescape(raw)
raw = re.sub(r'[ \t\r\f\v]+', ' ', raw)
raw = re.sub(r'\n\s*\n+', '\n', raw)
open(dst, 'w').write(raw.strip() + '\n')
print(len(raw))
