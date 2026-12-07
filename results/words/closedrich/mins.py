from load import *
I,N=2600,1000
d=load('big.bin',I,N)
f=open('mins.txt','w')
for n in range(1,N+1):
    col=[d[i][n] for i in range(I)]; m=min(col)
    ms=[i for i in range(I) if col[i]==m]
    f.write("%d %d %s\n"%(n,m," ".join(map(str,ms[:12]))))
