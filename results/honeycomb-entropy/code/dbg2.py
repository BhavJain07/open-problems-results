from itebd2 import *
from xgate import apply_layer
one=np.ones((4,4,1,1))
print("estimator ones:",estimate(one,one))
for H in [8,10,12]:
    v=np.ones(4**H); w=apply_layer(apply_layer(v,H,0),H,1)
    print(H,"ring per cell",(w.sum()/v.sum())**(2/H))
