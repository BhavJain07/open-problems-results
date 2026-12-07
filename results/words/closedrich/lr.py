from load import *
I,N=2600,1000
d=load('big.bin',I,N)
R=[None]+Rseq(N)[:N]  # R[n]
bad=[]
for n in range(2,N+1):
    for i in range(I-1):
        DR=d[i][n]-d[i][n-1]; DL=d[i][n]-d[i+1][n-1]
        if max(DR,DL)<R[n]: bad.append((n,i,DR,DL,R[n],d[i][n]-min(d[k][n] for k in range(0,I))))
print(len(bad)); print(bad[:30])
