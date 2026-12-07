import array
def load(fn,I,N):
    a=array.array('i'); a.frombytes(open(fn,'rb').read())
    return [a[i*(N+1):(i+1)*(N+1)] for i in range(I)]
F={-1:1,0:1}
for k in range(1,60): F[k]=F[k-1]+F[k-2]
def Rseq(N):
    seq=[1,1,1,1]; m=0
    while len(seq)<N+5:
        blk=[F[m]]*F[m]+[F[m+2]]*F[m-1]; seq+=blk+blk; m+=1
    return seq  # seq[k] = R_{k+1}
