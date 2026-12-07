from load import *
I,N=2600,1000
d=load('big.bin',I,N)
M=[min(d[i][n] for i in range(I)) for n in range(N+1)]
R=[M[n]-M[n-1] for n in range(1,N+1)]
seq=Rseq(N)
bad=[k for k in range(N) if seq[k]!=R[k]]
print("conj 5.2 mismatches for n<=%d:"%N, bad[:5])
# where are minima attained (first i)
print([ (n,min(i for i in range(I) if d[i][n]==M[n])) for n in range(1,60)])
