# parse Walnut .mpl linear representations, evaluate, minimize over Q
import re, sys
from fractions import Fraction
def parse(fn):
    s=open(fn).read()
    objs={}
    for name,body in re.findall(r'^(\w+) := (?:Vector\[(?:row|column)\]|Matrix)\((.*?)\);',s,re.S|re.M):
        nums=body.replace('\n','')
        if nums.startswith('[['):
            rows=re.findall(r'\[([^\[\]]*)\]',nums)
            objs[name]=[list(map(int,r.split(','))) for r in rows]
        else:
            objs[name]=list(map(int,nums.strip('[]').split(',')))
    v=objs['v']; w=objs['w']
    Ms={tuple(map(int,k.split('_')[-2:])):objs[k] for k in objs if k.startswith('M_')}
    return v,Ms,w
def zeck(x,L):
    fibs=[1,2]
    while len(fibs)<L: fibs.append(fibs[-1]+fibs[-2])
    d=[]
    for f in reversed(fibs[:L]):
        if f<=x: d.append(1); x-=f
        else: d.append(0)
    assert x==0
    return d
def vecmat(v,M):
    n=len(M[0]); r=[0]*n
    for i,a in enumerate(v):
        if a:
            row=M[i]
            for j in range(n):
                if row[j]: r[j]+=a*row[j]
    return r
def evalrep(rep,args,L=20):
    v,Ms,w=rep
    ds=[zeck(a,L) for a in args]
    x=v
    for t in range(L): x=vecmat(x,Ms[tuple(d[t] for d in ds)])
    return sum(a*b for a,b in zip(x,w))
