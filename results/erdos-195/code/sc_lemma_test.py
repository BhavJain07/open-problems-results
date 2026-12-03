"""Randomised test of the lemmas behind the SC obstruction theorem.
Designation: periodic bit pattern (centre at level k iff bit_k(x) == pat[k % len]).
p_inf = 2-adic integer whose bit k is 1 - pat[k % len] (always the non-centre child).
d(y) = v2(y - p_inf) = first k where bit_k(y) != bit_k(p_inf).
Checks on random SC-legal words: records have d >= max d of earlier elements;
non-records have d >= min(d(max), d(min)) - 1."""
import random, sys
def v2(n): n=abs(n); return (n&-n).bit_length()-1
def run(pat, W, steps, seed):
    rnd = random.Random(seed)
    cen = lambda x,k: ((x>>k)&1) == int(pat[k%len(pat)])
    pbit = lambda k: 1-int(pat[k%len(pat)])
    def d(y):
        k=0
        while k<200 and ((y>>k)&1)==pbit(k): k+=1
        return k
    B=[]; S=set(); checks=0
    for _ in range(steps):
        legal=[x for x in range(-W,W+1) if x not in S and all((not cen(x,v2(x-y))) or (2*x-y in S) for y in B)]
        if not legal: break
        x=rnd.choice(legal)
        if B:
            M,m=max(B),min(B)
            if x>M or x<m:
                assert d(x)>=max(d(y) for y in B),(pat,B,x); checks+=1
            else:
                assert d(x)>=min(d(M),d(m))-1,(pat,B,x); checks+=1
        B.append(x); S.add(x)
    return checks,len(B)
W0=int(sys.argv[1]); ST=int(sys.argv[2]); tot=0; lens=[]
for pat in ['0','01','10','001','011','0110','00101','1101']:
    for seed in range(25):
        c,l=run(pat,W0,ST,seed); tot+=c; lens.append(l)
print("lemma checks passed:",tot,"mean word length",sum(lens)/len(lens),"max",max(lens))
