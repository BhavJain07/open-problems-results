# Grow a group subset until UNSAT/timeout using kissat models as counterexamples.
import sys, subprocess, itertools, os, random
from common import *
start=list(map(int,sys.argv[1].split())) if len(sys.argv)>1 and sys.argv[1] else []
tlim=int(sys.argv[2]) if len(sys.argv)>2 else 600
log=open('../work/cegar.log','a')
vs=all_views(5); G=groups(5)
P=open('../work/pairs5.txt').read().split('\n')
Gp=open('../work/groups5.txt').read().split('\n')[1:]
A=set(start)
while True:
    subprocess.run([sys.executable,'corepairs.py'," ".join(map(str,sorted(A))),'../work/cg.txt'],stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable,'pairs2cnf.py','../work/cg.txt','3','../work/cg.cnf','--prec'],stdout=subprocess.DEVNULL)
    r=subprocess.run(['timeout',str(tlim),'../tools/kissat','-q','../work/cg.cnf'],capture_output=True,text=True).stdout
    if 's SATISFIABLE' not in r:
        print('STOP',len(A),'UNSAT' if 'UNSAT' in r else 'TIMEOUT',sorted(A),file=log,flush=True); break
    lits=[int(x) for l in r.split('\n') if l.startswith('v') for x in l.split()[1:]]
    tv={l for l in lits if l>0}
    proto={v:[c for c in range(3) if i*3+c+1 in tv][0] for i,v in enumerate(vs)}
    viol=[]
    for gi,v in enumerate(vs):
        ms=[multiset(proto,r_) for r_ in G[v]]
        nb=len(ms)-len(set(ms))
        if nb: viol.append((nb,gi))
    if not viol:
        print('SOLUTION',proto,file=log,flush=True); break
    viol.sort(reverse=True)
    g=viol[0][1]; A.add(g)
    print(len(A),'viol groups',len(viol),'added',g,file=log,flush=True)
