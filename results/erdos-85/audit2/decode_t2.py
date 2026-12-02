import itertools,sys
n=46
var={};k=1
for i in range(n):
    for j in range(i+1,n): var[k]=(i,j);k+=1
pos=[];neg=[];other=[]
for line in open(sys.argv[1]):
    c=[int(t) for t in line.split() if t!='0']
    if len(c)!=1: other.append(c);continue
    l=c[0]; (pos if l>0 else neg).append(var[abs(l)])
print('units +',len(pos),'-',len(neg),'nonunit',len(other))
fixed=set(pos)|set(neg)
pos=set(pos);neg=set(neg);assert not (pos&neg)
# expected structure
U=range(1,8); partner={1:2,2:1,3:4,4:3}
blocks=[list(range(8,13)),list(range(13,18)),list(range(18,23)),list(range(23,28)),list(range(28,34)),list(range(34,40)),list(range(40,46))]
exp={}
for j in range(1,n): exp[(0,j)]= j in U
for u in U:
    for w in range(1,n):
        if w==u: continue
        e=(min(u,w),max(u,w))
        val = (partner.get(u)==w) if w in U else (w in blocks[u-1])
        if e in exp: assert exp[e]==val
        exp[e]=val
got={e:True for e in pos}; got.update({e:False for e in neg})
print('expected fixed',len(exp),'match',got==exp)
print('extra beyond expected', set(got)-set(exp), 'missing', set(exp)-set(got))
