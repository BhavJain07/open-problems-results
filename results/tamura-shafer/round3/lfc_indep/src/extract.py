# extract records whose result (in a tscert output file) is in the given set
import sys
fn, outfn, kinds, dst = sys.argv[1], sys.argv[2], set(sys.argv[3].split(',')), sys.argv[4]
want = set()
for line in open(outfn):
    p = line.split()
    if len(p) > 1 and p[1] in kinds: want.add(int(p[0]))
data = open(fn, 'rb').read(); pos = rec = 0; out = bytearray()
while pos < len(data):
    n = data[pos]; L = 1 + n*n
    if rec in want: out += data[pos:pos+L]
    pos += L; rec += 1
open(dst, 'wb').write(out); print(len(want), 'records ->', dst)
