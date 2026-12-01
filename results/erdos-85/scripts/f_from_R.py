# Derive Erdos f(m) = min{k : m >= R(C4,K_{1,m-k})} from the known R(C4,K_{1,n}) table
# (Boza arXiv:2409.12770v2 table + DS1.18 Table IVa). Intervals (lo,hi) for unknown values.
R={2:4,3:6,4:7,5:8,6:9,7:11,8:12,9:13,10:14,11:16,12:17,13:18,14:19,15:20,16:21,17:22,18:23,19:24,20:25,
21:27,22:28,23:29,24:30,25:31,26:32,27:33,28:35,29:36,30:37,31:38,32:39,33:40,34:41,35:42,36:43,37:44,38:45,
39:(46,47),40:47,41:49,42:(49,50),43:51,44:(51,52),45:53,46:(53,54),47:55,48:56,49:57,50:58,51:(59,60),52:(60,61),
53:(61,62),54:(62,63),55:64,56:(64,65),57:66,58:67,59:68,60:69,61:70,62:71,63:72}
R[1]=2  # R(C4,K_{1,1})=2? (K2 edge in complement) - any 2 vertices: edge->no; nonedge->K11 in complement. ok
def iv(n):
    v=R[n]; return v if isinstance(v,tuple) else (v,v)
# predicate P(m,k): "m >= R(C4,K_{1,m-k})" == "no C4-free graph on m vertices with min degree >= k"
def P(m,k):
    n=m-k
    if n<=0: return None if n<1 else None
    lo,hi=iv(n)
    if m>=hi: return True
    if m<lo: return False
    return None
for m in range(5,64):
    known=[];res=None
    lo_f=None;cands=[]
    for k in range(1,m):
        if m-k not in R: continue
        p=P(m,k); cands.append((k,p))
    # f(m)= min k with P true; P monotone in k (bigger k -> easier to be true)
    first_true=min([k for k,p in cands if p is True],default=None)
    unknown=[k for k,p in cands if p is None and (first_true is None or k<first_true)]
    print(m, 'f in', sorted(set(unknown+[first_true])) )
