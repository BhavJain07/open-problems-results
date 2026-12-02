# Test the strengthening: every vertex a_0 is an endpoint of some PCHP (start in A at a_0)
import sys, cegar
def find_from(n, col, a0):
    usedA=[False]*n; usedB=[False]*n; path=[]
    def dfs(side, v, lastc, depth):
        if depth == 2*n-1: return True
        if side == 0:
            for j in range(n):
                if not usedB[j] and col[v][j] != lastc:
                    usedB[j]=True; path.append((v,j))
                    if dfs(1,j,col[v][j],depth+1): return True
                    usedB[j]=False; path.pop()
        else:
            for i in range(n):
                if not usedA[i] and col[i][v] != lastc:
                    usedA[i]=True; path.append((i,v))
                    if dfs(0,i,col[i][v],depth+1): return True
                    usedA[i]=False; path.pop()
        return False
    usedA[a0]=True
    if dfs(0,a0,-1,0): return list(path)
    # also allow a0 as the END: path starting in B ending at a0 == reverse of path starting at a0? no:
    return None
n=int(sys.argv[1]); k=int(sys.argv[2]); parts=list(map(int,sys.argv[3].split(',')))
a0=int(sys.argv[4]) if len(sys.argv)>4 else 0
cegar.find_pchp = lambda n_, col: find_from(n_, col, a0)
cegar.run(n,k,parts)
