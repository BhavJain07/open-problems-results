import sys
L=int(sys.argv[1]); vals=set()
for line in open(sys.argv[2]):
    if line.startswith('v'): vals.update(int(x) for x in line.split()[1:])
w="".join(str([c for c in range(3) if (i*3+c+1) in vals][0]) for i in range(L))
print(w)
