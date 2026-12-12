#!/usr/bin/env python3
"""Read a Holt-Royle alltransNN.tar stream on stdin; emit graph6 lines of the members
alltransNN_k=KK.gz with KK <= kmax, then stop reading (members are in increasing k)."""
import sys, tarfile, gzip, re
NL = bytes([10])
kmax = int(sys.argv[1])
out = sys.stdout.buffer
with tarfile.open(fileobj=sys.stdin.buffer, mode='r|') as tf:
    for m in tf:
        mm = re.search(r'_k=(\d+)\.gz$', m.name)
        if not mm: continue
        k = int(mm.group(1))
        if k > kmax:
            sys.stderr.write(f"stop at {m.name}\n"); break
        data = gzip.decompress(tf.extractfile(m).read())
        sys.stderr.write(f"{m.name}: {data.count(NL)} graphs\n")
        out.write(data)
out.flush()
