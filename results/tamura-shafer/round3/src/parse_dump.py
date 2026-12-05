import sys, re
from collections import Counter
lines=open(sys.argv[1]).read().split('\n'); want=int(sys.argv[2])
blocks=[];cur=[]
for l in lines:
    if l.startswith('NONATOMIC-FRAME'): blocks.append((l,cur)); cur=[]
    elif l.startswith('  '): cur.append(l)
pat=Counter()
for hdr,fr in blocks:
    rows=hdr.split('S:')[1].split(); n=len(rows); S=[[int(c) for c in r] for r in rows]
    z=S[S[0][0]][0]
    N=[x for x in range(n) if all(S[x][y]==z and S[y][x]==z for y in range(n))]
    A=[x for x in range(n) if x not in N]
    S2=sorted(set(S[x][y] for x in range(n) for y in range(n)))
    if len(S2)!=want: continue
    vals=[v for v in S2 if v!=z]; letters='pqrs'
    name={z:'.'}; name.update({v:letters[i] for i,v in enumerate(vals)})
    def cs(mask): return '{'+''.join(name[b] for b in range(n) if mask>>b&1)+'}'
    M=[''.join(name[S[x][y]] for y in A) for x in A]
    print(hdr.split()[1:3],'A=',A,'rows:',' '.join(M))
    for f in fr:
        if 'FRAME' in f:
            Fm=[int(h,16) for h in f.split('{')[1].split('}')[0].split()]
            Fs=' '.join(cs(m) for m in Fm); pat[tuple(sorted(cs(m) for m in Fm))]+=1
            print('    F =',Fs, f.split('}')[1].strip())
        elif 'Sigma' in f:
            reps=re.findall(r'\[([0-9a-f]+) size (\d+)\]', f)
            print('    Sigma:', ' '.join('('+','.join(str(e) for e in range(n) if int(a,16)>>e&1)+')x'+b for a,b in reps))
print(pat)
