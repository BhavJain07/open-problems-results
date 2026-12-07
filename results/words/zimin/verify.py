# independent naive check that a word avoids Z3=ABACABA (no factor XyX with X=uzu)
import sys
def z2(X): return any(X[:c]==X[-c:] and len(X)>=2*c+1 for c in range(1,len(X)//2+1))
def avoids(w):
    n=len(w)
    for i in range(n):
        for j in range(i+1,n+1):
            s=w[i:j]
            for a in range(3,(len(s)-1)//2+1):
                if s[:a]==s[-a:] and z2(s[:a]): return False
    return True
for line in sys.stdin:
    w=line.strip()
    if w: print(len(w), avoids(w), w)
