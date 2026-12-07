import sys
def fib(N):
    a,b="0","01"
    while len(b)<N: a,b=b,b+a
    return b[:N]
def closed(u):
    if len(u)<=1: return True
    for b in range(len(u)-1,0,-1):
        if u[:b]==u[-b:]:
            # border b: occurs exactly twice?
            return u.find(u[:b],1)==len(u)-b
    return False
def Cl(w):
    return sum(1 for f in {w[i:j] for i in range(len(w)) for j in range(i+1,len(w)+1)} if closed(f))+1
f=fib(400)
if __name__=="__main__":
    I,N=int(sys.argv[1]),int(sys.argv[2])
    for n in range(N+1):
        print(n," ".join(str(Cl(f[i:i+n])) for i in range(I)))
