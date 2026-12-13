import sys
# Independent evaluator: target computed from the Ed448 order definition.
q = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885
N = q - 2
vals = []
with open(sys.argv[1]) as f:
    for line in f:
        s = line.strip()
        if s:
            if not s.isdigit():
                raise SystemExit("non-integer line")
            vals.append(int(s))
if vals[0] != 1: raise SystemExit("does not start at 1")
known = {1}
dbl = add = 0
for i, v in enumerate(vals[1:], 1):
    if v <= vals[i-1]: raise SystemExit(f"not increasing at {i}")
    if v % 2 == 0 and (v >> 1) in known:
        dbl += 1
    elif any((v - a) in known for a in known):
        add += 1
    else:
        raise SystemExit(f"step {i} not a doubling or sum of earlier elements")
    known.add(v)
print("length", len(vals)-1, "S", dbl, "M", add, "ends at q-2:", vals[-1] == N)
# q primality sanity (Miller-Rabin)
import random
def mr(n):
    d, s = n-1, 0
    while d % 2 == 0: d//=2; s+=1
    for a in [2,3,5,7,11,13,17,19,23,29,31,37]:
        x = pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1: break
        else: return False
    return True
print("q probable prime:", mr(q))
