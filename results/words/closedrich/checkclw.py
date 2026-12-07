from linrep import *
from load import load
rep=parse('../Walnut/Result/clw.mpl')
d=load('big.bin',2600,1000)
bad=0
import random
pts=[(j,n) for j in range(60) for n in range(60)]+[(random.randrange(2600),random.randrange(1000)) for _ in range(300)]
for j,n in pts:
    if 1+evalrep(rep,(j,n))!=d[j][n]: bad+=1
print("mismatches",bad,"of",len(pts))
