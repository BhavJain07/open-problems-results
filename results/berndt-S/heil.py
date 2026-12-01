# enumerate ECF steps for S(h,k), record states
import sys
from collections import Counter
def steps(h,k):
    # value = acc + sign*S(h,k); returns list of (sign_contrib, state(h,k), matrix first row)
    out=[]; sign=1
    # track (k0,h0) = M (k,h)
    M=[[1,0],[0,1]]  # (k0,h0)^T = M (k,h)^T  in terms of current pair (big=k, small=h)
    while True:
        if k==1: return out
        q,r=divmod(h,2*k)
        # h = 2qk + r ; if r>k: h = 2(q+1)k - (2k-r)
        if r>k: q+=1; r=2*k-r; eps=-1; sign=-sign
        else: eps=1
        # (h, k) -> pair: h = 2q k + eps r.  current call is S(h,k) with h possibly > k
        # express: old (k_prev?) bookkeeping below
        if (r&1) and (k&1): return out
        out.append((sign,(k,r)))
        sign=-sign; h,k=k,r
for k in [int(a) for a in sys.argv[1:]]:
    tot=0; C=Counter()
    for h in range(2,k,2):
        for s,(x,y) in steps(h,k):
            tot+=s; C[(x,y)]+=s
    print(k,tot)
    print(sorted(C.items())[:60])
