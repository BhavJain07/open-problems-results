import itertools
p=67; QR={x*x%p for x in range(1,p)}
D=set(map(int,open('logs/dfs_Z67.log').read().split('D=')[1].split('\n')[0].strip(',').split(',')))
print("found D == QR67:", D==QR, len(D))
beats=lambda y,x:(x-y)%p in QR
bad=0
for X in itertools.combinations(range(1,p),3):
    S=(0,)+X
    if not any(all(beats(y,x) for x in S) for y in range(p) if y not in S): bad+=1
print("undominated 4-sets containing 0 in QR67:", bad)
