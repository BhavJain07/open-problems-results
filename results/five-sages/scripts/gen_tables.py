# emit C header: for S=5: rows' view indices, groups
import sys
from common import *
S=int(sys.argv[1])
vs=all_views(S); idx={v:i for i,v in enumerate(vs)}
R=rows(S); g=groups(S)
print(f"#define S {S}\n#define NV {len(vs)}\n#define NR {len(R)}\n#define GS {len(next(iter(g.values())))}")
print("static const int RV[NR][S]={"+",".join("{"+",".join(str(idx[view(r,x)]) for x in range(S))+"}" for r in R)+"};")
ri={r:i for i,r in enumerate(R)}
print("static const int GR[NV][GS]={"+",".join("{"+",".join(str(ri[r]) for r in g[v])+"}" for v in vs)+"};")
