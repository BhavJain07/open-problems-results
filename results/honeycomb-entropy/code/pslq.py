# Integer-relation search for S0 against standard constants (only meaningful to ~12 digits)
import mpmath as mp, sys, itertools
mp.mp.dps=30
S=mp.mpf(sys.argv[1]); tol=mp.mpf(sys.argv[2])
phi=(1+mp.sqrt(5))/2
C={'ln2':mp.log(2),'ln3':mp.log(3),'lnphi':mp.log(phi),'pi':mp.pi,'G':mp.catalan,
   'ln(1+r2)':mp.log(1+mp.sqrt(2)),'pi*r3':mp.pi*mp.sqrt(3),'Cl2(pi/3)':mp.clsin(2,mp.pi/3),
   'ln5':mp.log(5),'ln7':mp.log(7),'zeta3':mp.zeta(3)}
print("identify:",mp.identify(S,list(C.keys())[:0] or None,tol=tol))
hits=0
names=list(C)
for k in (1,2):
    for sub in itertools.combinations(names,k):
        for scaled in (S,):
            vec=[scaled,mp.mpf(1)]+[C[n] for n in sub] if k==1 else [scaled]+[C[n] for n in sub]
            for vv in ([scaled]+[C[n] for n in sub], [scaled,mp.mpf(1)]+[C[n] for n in sub], [scaled]+[C[n]/mp.pi for n in sub]):
                r=mp.pslq(vv,tol=tol,maxcoeff=200,maxsteps=10**5)
                if r and r[0]!=0:
                    hits+=1; print(sub,r)
print("relations found:",hits)
