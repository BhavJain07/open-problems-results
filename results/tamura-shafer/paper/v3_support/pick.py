import sys,struct
idx=sorted(int(x) for x in sys.argv[1:]); want=set(idx); mx=max(idx)
f=sys.stdin.buffer; h=f.read(32); i=0
while i<=mx:
    b=f.read(8)
    if len(b)<8: break
    if i in want: print(i, struct.unpack('<Q',b)[0])
    i+=1
