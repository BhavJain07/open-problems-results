from load import *
I,N=2600,1000
d=load('big.bin',I,N)
M=[min(d[i][n] for i in range(I)) for n in range(N+1)]
for n in [10,20,50,100,200,500,987,1000]:
    print(n, max(d[i][n]-M[n] for i in range(I)), len(set(d[i][n] for i in range(I))))
n=21
print([d[i][n]-M[n] for i in range(80)])
