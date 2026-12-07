import sys
m=sys.argv[2].split('/')
w=open(sys.argv[1]).read().strip()
print("".join(m[int(c)] for c in w))
