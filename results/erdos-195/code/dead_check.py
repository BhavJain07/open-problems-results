"""Check: under Ho's 2-adic completion on Z (tail ordered by m<|n iff bit at first
difference of m is 1), no word (-1, b) with |b| <= R is strongly safe, i.e. C((-1,b))
contains a monotone 4AP.  Only APs meeting the word need checking; we test the
specific witness (-1, b, 2b+1, 3b+2) and confirm c<|d in the tail."""
import sys
def tri(m,n):
    x=m^n; k=(x&-x).bit_length()-1
    return (m>>k)&1==1
R=int(sys.argv[1]); bad=0
for b in range(-R,R+1):
    if b==-1: continue
    c,d=2*b+1,3*b+2
    assert c not in (-1,b) and d not in (-1,b)
    if not tri(c,d): bad+=1
print('b checked',2*R,'counterexamples to witness',bad)
