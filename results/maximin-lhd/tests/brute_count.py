#!/usr/bin/env python3
"""Brute force over all (n!)^2 designs (rows fixed as 0..n-1): count designs with min sq-L2
distance >= D and compare with `dfs n D --nosym --all`.  usage: brute_count.py n D"""
import sys, itertools, subprocess, os
n, D = int(sys.argv[1]), int(sys.argv[2])
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'dfs')
P = list(itertools.permutations(range(n)))
cnt = 0
for ys in P:
    # prune pairs already too close in (x,y) alone is not valid for >= test; do full check
    for zs in P:
        if all((j-i)**2 + (ys[j]-ys[i])**2 + (zs[j]-zs[i])**2 >= D for i in range(n) for j in range(i+1, n)):
            cnt += 1
out = subprocess.run([S, str(n), str(D), '--nosym', '--all'], capture_output=True, text=True).stdout
dc = out.count('SOLUTION')
print(f"n={n} D={D} brute={cnt} dfs_nosym={dc} {'OK' if cnt == dc else 'MISMATCH'}")
sys.exit(cnt != dc)
