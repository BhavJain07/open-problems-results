import numpy as np,sys
row=int(sys.argv[2]); L=open(sys.argv[1]).read().split('\n')[row]
a=np.array(L.split(),float);k=int(a[0]);p=a[1:5];D=a[6:22].reshape(4,4)
w,V=np.linalg.eig(D); o=np.argsort(-abs(w)); w=w[o];V=V[:,o]
cols=[];i=0
while i<4:
    if abs(w[i].imag)>1e-12: cols+= [V[:,i].real,V[:,i].imag]; i+=2
    else: cols.append(V[:,i].real); i+=1
E=np.array(cols).T; E/=np.abs(E).max(0)
print("eig",w,file=sys.stderr)
Ei=np.linalg.inv(E)
print(sys.argv[3],k); print(*p); 
for r in Ei: print(*r)
print(*E[:,0])
