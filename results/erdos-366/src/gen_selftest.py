# Generates test numbers with known powerfulness (by construction) near 10^20..10^30 for powerful_td.
import random, sys
from sympy import nextprime, factorint
random.seed(1)
out=[]; truth=[]
def add(x,t): out.append(x); truth.append(t)
for _ in range(3000):
    E=random.randint(18,30)
    kind=random.randint(0,5)
    if kind==0:   # u^2 v^3 with random u,v (always powerful)
        v=random.randint(1,10**random.randint(0,E//3)); u=int((10**E/v**3)**0.5)+random.randint(0,99); add(u*u*v**3,1)
    elif kind==1: # p^2 q^3 with large primes > x^(1/6) -- hardest case for the cofactor logic
        q=nextprime(random.randint(10**(E//6),10**(E//5))); p=nextprime(int((10**E/q**3)**0.5)); add(p*p*q**3,1)
    elif kind==2: # powerful times a large prime -> not powerful
        p=nextprime(random.randint(10**3,10**8)); v=random.randint(1,1000); u=int((10**E/(p*v**3))**0.5)+1; add(u*u*v**3*p,0)
    elif kind==3: # p^2 q^2 r with large p,q (r prime) -> not powerful
        r=nextprime(random.randint(2,10**6)); p=nextprime(random.randint(10**5,10**7)); q=nextprime(int((10**E/(r*p*p))**0.5)); add(p*p*q*q*r,0)
    elif kind==4: # random number, truth from sympy
        x=random.randint(10**(E-1),10**E) if E<=24 else random.randint(10**17,10**20); f=factorint(x); add(x,int(min(f.values())>=2))
    else:         # p^2 q^2 s^2 with mid primes (Omega=6), p^5-type, and p^2 q^3 r^2
        a=nextprime(random.randint(10**3,10**4)); b=nextprime(random.randint(10**3,10**4)); c=nextprime(random.randint(10**3,10**5)); add(a*a*b**3*c*c,1)
sys.stdout.write("\n".join(map(str,out))+"\n")
open(sys.argv[1],'w').write("\n".join(map(str,truth))+"\n")
