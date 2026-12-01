import itertools, collections
p=67; qr={x*x%p for x in range(1,p)}
In=[sum(1<<y for y in range(p) if (x-y)%p in qr) for x in range(p)]  # y->x iff x-y in QR
cnt=collections.Counter()
for a,b,c in itertools.combinations(range(1,p),3):
    cnt[bin(In[0]&In[a]&In[b]&In[c]).count('1')]+=1
print(sorted(cnt.items()))
