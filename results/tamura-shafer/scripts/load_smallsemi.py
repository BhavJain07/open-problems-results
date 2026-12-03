"""Decode smallsemi data{n}.gl.gz (n=2..7) into a raw binary file of Cayley tables.

Format (smallsemi gap/small.gi, RecoverMultiplicationTableNC, size<8):
  line 0 is a copyright line; line k (k=1..n^2-1) holds entry k (0-based flat index k
  of the n x n table, row-major) for every semigroup, one character per semigroup;
  value = ord(char) - 48 (0-based element). Entry 0 is always element 0.
Output: tables_n{n}.bin = N records of n*n uint8 (0-based), row-major, table[i*n+j] = i*j.
"""
import gzip, sys
src, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
lines = gzip.open(src, 'rt').read().split('\n')
assert lines[0].startswith('#')
lines = [l for l in lines[1:] if l]
assert len(lines) == n*n - 1, (len(lines), n)
N = len(lines[0]); assert all(len(l) == N for l in lines)
buf = bytearray(N * n * n)
for k, l in enumerate(lines, start=1):
    b = l.encode()
    for s in range(N):
        buf[s*n*n + k] = b[s] - 48
open(out, 'wb').write(buf)
print(n, N)
