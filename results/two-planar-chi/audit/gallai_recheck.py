# Independent re-derivation of the Gallai / Kostochka-Yancey case analysis for 8-critical G, n<=14.
import itertools, json, math
def KY(k, h):
    if k == 3: return h            # odd cycles
    return -((-((k+1)*(k-2)*h - k*(k-3))) // (2*(k-1)))
def parts(total, mink=3):
    # multisets of k_i >= 3 summing to total
    if total == 0: yield []; return
    for k in range(mink, total+1):
        for rest in parts(total-k, k): yield [k]+rest
out = []
for a in range(0, 9):
    for ks in parts(8-a):
        # choose h_i >= 2k_i-1 (k=3: odd h>=5)
        ranges = [[h for h in range(2*k-1, 15) if (k != 3 or h % 2 == 1)] for k in ks]
        for hs in itertools.product(*ranges):
            n = a + sum(hs)
            if n > 14: continue
            emin = a*(a-1)//2 + a*sum(hs) + sum(KY(k,h) for k,h in zip(ks,hs)) + sum(hs[i]*hs[j] for i in range(len(hs)) for j in range(i+1,len(hs)))
            emax = 5*n-10
            if ks == []:
                emin = n*(n-1)//2
            out.append(dict(n=n,a=a,ks=ks,hs=list(hs),emin=emin,emax=emax,survives=emin<=emax))
surv = [o for o in out if o['survives']]
print(len(out), 'configs;', len(surv), 'survive')
for o in surv:
    if o['ks']:
        k=o['ks'][0]; h=o['hs'][0]
        base = o['a']*(o['a']-1)//2 + o['a']*h
        print(o, ' e(H) range', KY(k,h), o['emax']-base)
    else: print(o)
