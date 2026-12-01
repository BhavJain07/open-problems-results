# pairs file restricted to a list of groups. usage: corepairs.py "g1 g2 ..." out
import sys
P=open('../work/pairs5.txt').read().split('\n'); NV,NP=map(int,P[0].split())
G=open('../work/groups5.txt').read().split('\n')[1:]
gs=list(map(int,sys.argv[1].split()))
sel=sorted({int(x) for g in gs for x in G[g].split()[1:]})
with open(sys.argv[2],'w') as f:
    f.write(f"{NV} {len(sel)}\n")
    for i in sel: f.write(P[1+i]+"\n")
print(len(sel))
