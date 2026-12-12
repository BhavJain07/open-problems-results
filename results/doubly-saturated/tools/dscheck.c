/* dscheck: full check that a graph is doubly saturated R(3,t)-good.
   usage: dscheck t [-vt] < graph.txt  (-vt: graph is vertex-transitive; alpha via vertex 0, criticality of edges at vertex 0 only)     graph.txt: "n m" then m lines "u v" (0-based)
   Prints each property; exit 0 iff all hold. Vertex-transitivity is NOT assumed. */
#include "ds.h"

int main(int argc,char**argv){
  if(argc<2){ fprintf(stderr,"usage: dscheck t < edges\n"); return 2; }
  int t=atoi(argv[1]); int vt=0, noalpha=0; for(int i=2;i<argc;i++){ if(!strcmp(argv[i],"-vt")) vt=1; if(!strcmp(argv[i],"-noalpha")) noalpha=1; }
  graph g; int n,m;
  if(scanf("%d %d",&n,&m)!=2 || n>MAXN){ fprintf(stderr,"bad header\n"); return 2; }
  g.n=n; for(int i=0;i<n;i++) bs_clear(&g.adj[i]);
  for(int i=0;i<m;i++){ int u,v; if(scanf("%d %d",&u,&v)!=2||u==v||u<0||v<0||u>=n||v>=n){fprintf(stderr,"bad edge\n");return 2;}
    bs_set(&g.adj[u],v); bs_set(&g.adj[v],u); }
  int E=0; for(int i=0;i<n;i++) E+=bs_count(&g.adj[i]); E/=2;
  int dmin=n,dmax=0; for(int i=0;i<n;i++){int d=bs_count(&g.adj[i]); if(d<dmin)dmin=d; if(d>dmax)dmax=d;}
  printf("n=%d edges=%d mindeg=%d maxdeg=%d t=%d\n",n,E,dmin,dmax,t);
  int ok=1,a,b;
  if(E==0 || E==n*(n-1)/2){ printf("FAIL: empty or complete\n"); ok=0; }
  if(!triangle_free(&g,&a,&b)){ printf("FAIL: triangle on edge %d %d\n",a,b); ok=0; } else printf("triangle-free: yes\n");
  int al; if(noalpha){ al=t-1; printf("alpha: NOT COMPUTED (-noalpha); criticality still certifies alpha>=t-1\n"); } else if(vt){ bs P=bs_full(n); P=bs_andnot(P,g.adj[0]); bs_reset(&P,0); al=1+mis_of(&g,P,0);} else al = mis_of(&g, bs_full(n), 0);
  if(!noalpha) printf("alpha=%d (nodes %lld)\n",al,mis_nodes);
  if(al!=t-1){ printf("FAIL: alpha != t-1\n"); ok=0; }
  if(!max_tf(&g,&a,&b)){ printf("FAIL: non-edge %d %d has no common neighbour\n",a,b); ok=0; } else printf("adding any non-edge creates a triangle: yes\n");
  int bad=0; int wit[MAXN];
  for(int u=0;u<(vt?1:n);u++) for(int v=u+1;v<n;v++) if(bs_get(&g.adj[u],v)){
    if(!edge_critical(&g,u,v,t,wit)){ if(bad<5) printf("FAIL: deleting edge %d %d creates no independent %d-set\n",u,v,t); bad++; }
  }
  if(bad){ ok=0; printf("non-critical edges: %d\n",bad);} else printf("deleting any edge creates an independent t-set: yes\n");
  if(noalpha) printf("NOTE: alpha<=t-1 must be established separately\n");
  printf(ok? "RESULT: DOUBLY SATURATED R(3,%d)-GOOD\n" : "RESULT: NOT doubly saturated R(3,%d)-good\n", t);
  return ok?0:1;
}
