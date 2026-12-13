"""Independent edge-criticality / K_{t}-e containment re-check (own code; uses audit g6_notcol as colourer).
usage: crit.py k in.g6 notcol_bin   (graphs in in.g6 are assumed not (k)-colourable)
prints: #critical, #critical containing K_{k+1}-e, list of critical not containing it"""
import sys, subprocess, itertools
def dec(s):
    n=ord(s[0])-63; bits=[]
    for ch in s[1:]:
        v=ord(ch)-63; bits+= [(v>>(5-i))&1 for i in range(6)]
    E=[];p=0
    for j in range(1,n):
        for i in range(j):
            if bits[p]: E.append((i,j))
            p+=1
    return n,E
def enc(n,E):
    S=set(E); bits=[]
    for j in range(1,n):
        for i in range(j): bits.append(1 if (i,j) in S else 0)
    while len(bits)%6: bits.append(0)
    return chr(n+63)+''.join(chr(63+int(''.join(map(str,bits[i:i+6])),2)) for i in range(0,len(bits),6))
k=int(sys.argv[1]); gs=[l.strip() for l in open(sys.argv[2]) if l.strip()]
lines=[];owner={}
for gi,s in enumerate(gs):
    n,E=dec(s); assert enc(n,E)==s
    for e in E:
        t=enc(n,[f for f in E if f!=e]); lines.append(t); owner.setdefault(t,set()).add(gi)
out=subprocess.run([sys.argv[3],str(k)],input='\n'.join(lines)+'\n',capture_output=True,text=True).stdout.split()
noncrit=set()
for t in out: noncrit|=owner[t]
crit=[i for i in range(len(gs)) if i not in noncrit]
def has_Kminus(n,E,t):
    S=set(E)|{(b,a) for a,b in E}
    for V in itertools.combinations(range(n),t):
        miss=sum(1 for a,b in itertools.combinations(V,2) if (a,b) not in S)
        if miss<=1: return True
    return False
cont=[i for i in crit if has_Kminus(*dec(gs[i]),k+1)]
print("graphs",len(gs),"critical",len(crit),"contain K_%d-e"%(k+1),len(cont))
for i in crit:
    if i not in cont: print("  remaining",gs[i],"edges",len(dec(gs[i])[1]))
