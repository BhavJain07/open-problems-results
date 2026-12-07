import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, sys
c=sys.argv[1]
D=np.loadtxt(f"sec{c}.txt"); X=D[:,1:5]
m=X.mean(0); U,S,Vt=np.linalg.svd(X-m,full_matrices=False); print("sv",S/np.sqrt(len(X)))
P=(X-m)@Vt.T
fig,ax=plt.subplots(2,2,figsize=(10,10))
ax[0,0].plot(P[:,0],P[:,1],',');ax[0,0].set_title("pc0 pc1")
ax[0,1].plot(P[:,0],P[:,2],',');ax[0,1].set_title("pc0 pc2")
ax[1,0].plot(P[:-1,0],P[1:,0],',');ax[1,0].set_title("return pc0")
ax[1,1].plot(D[:,5],P[:,0],',');ax[1,1].set_title("rt vs pc0")
plt.savefig(f"sec{c}.png",dpi=70)
