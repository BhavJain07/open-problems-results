# CNF: ternary word of length L avoiding Zimin Z3=ABACABA (no factor X y X, X=u z u, |y|,|z|,|u|>=1)
import sys
L=int(sys.argv[1]); K=int(sys.argv[2]) if len(sys.argv)>2 else 3
sym = (sys.argv[3] if len(sys.argv)>3 else "norm")
nv=0; cl=[]
def new():
    global nv; nv+=1; return nv
x=[[new() for c in range(K)] for i in range(L)]
for i in range(L):
    cl.append([x[i][c] for c in range(K)])
    for c in range(K):
        for d in range(c+1,K): cl.append([-x[i][c],-x[i][d]])
eqv={}
def eq(i,j):
    if (i,j) in eqv: return eqv[(i,j)]
    e=new(); eqv[(i,j)]=e
    for c in range(K):
        cl.append([-x[i][c],-x[j][c],e])     # equal letters -> e
        cl.append([-e,-x[i][c],x[j][c]])     # e -> equal
        cl.append([-e,x[i][c],-x[j][c]])
    return e
E={}
def getE(i,j,l):
    return E.get((i,j,l))
# build E lazily up to needed lengths: need E[i][j][l] for l up to min(j-i-1? , L-j)
for i in range(L):
    for j in range(i+1,L):
        prev=None
        for l in range(1,min(L-j,(L-1)//2)+1):
            e=eq(i+l-1,j+l-1)
            if l==1: E[(i,j,1)]=e; prev=e; continue
            v=new(); E[(i,j,l)]=v
            cl.append([-prev,-e,v]); cl.append([-v,prev]); cl.append([-v,e])
            prev=v
Z2={}
for i in range(L):
    for a in range(3,L-i+1):
        v=new(); Z2[(i,a)]=v
        ors=[]
        for c in range(1,(a-1)//2+1):
            ec=E[(i,i+a-c,c)]
            cl.append([-ec,v]); ors.append(ec)
        cl.append([-v]+ors)
nforb=0
for i in range(L):
    for a in range(3,L):
        for j in range(i+a+1,L-a+1):
            cl.append([-Z2[(i,a)],-E[(i,j,a)]]); nforb+=1
# symmetry: first letter 0; first non-0 letter is 1 (letter 2 cannot appear before letter 1)
if sym=="norm":
    cl.append([x[0][0]])
if sym=="norm" and K==3:
    # seen1[i]: letter 1 appears in w[0..i]
    s=None
    for i in range(L):
        t=new()
        cl.append([-x[i][1],t])
        if s: cl.append([-s,t]); cl.append([-x[i][2],s])
        else: cl.append([-x[i][2]])
        cl.append([-t,x[i][1]]+([s] if s else []))
        s=t
sys.stdout.write("p cnf %d %d\n"%(nv,len(cl)))
sys.stdout.write("".join(" ".join(map(str,c))+" 0\n" for c in cl))
