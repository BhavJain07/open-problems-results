import sys
from itertools import combinations
gv=int(sys.argv[1],16); n=int(sys.argv[2]); r=gv.bit_length()-1; m=(1<<r)-1; g=gv&m
res=[1]
for i in range(1,n):
    v=res[-1]<<1
    if v>>r: v=(v^g)&m
    res.append(v)
# count codewords by weight via DP over positions with state=syndrome? 2^r states * n -> fine for r<=16
cnt=[{0:1}]  # cnt[w][syn]
from collections import defaultdict
dp=[defaultdict(int) for _ in range(9)]; dp[0][0]=1
for i in range(n):
    for w in range(7,-1,-1):
        for s,c in list(dp[w].items()):
            dp[w+1][s^res[i]]+=c
print(' '.join(f"A_{w}={dp[w].get(0,0)}" for w in range(9)))
