import math,sys
k=int(sys.argv[1])
odd=list(range(1,k,2))
v={x:1/math.tan(math.pi*x/(2*k)) for x in odd}
def C(r): return sum(1/math.tan(math.pi*((r*x)%(2*k))/(2*k)) for x in odd)
S=0; rows=[]
for r in odd:
    c=C(r); S+=2/k*v[r]*c; rows.append((r,c))
print('S',round(S,3))
neg=sum(2/k*v[r]*c for r,c in rows if c<0); pos=sum(2/k*v[r]*c for r,c in rows if c>0)
print('pos',round(pos),'neg',round(neg),'r=1 term',round(2/k*v[1]*rows[0][1]))
print([ (r,round(c*r/k,2)) for r,c in rows[:20]])
