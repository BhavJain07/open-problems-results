/* circsearch: exhaustive search of circulant doubly saturated R(3,t)-good graphs.
   usage: circsearch t nmin nmax
   Enumerates every symmetric sum-free connection set C=S u -S of Z_n with |C| <= t-1
   (necessary: triangle-free => alpha >= max degree), keeps the complete ones
   (C u (C+C) u {0} = Z_n, i.e. maximal triangle-free), then tests alpha = t-1 and
   edge-criticality. Prints per-n counts and every hit. */
#include "ds.h"

static int n,t,half;
static long long cnt_sf, cnt_complete, cnt_alpha, cnt_ds;
static int inC[MAXN];      /* multiplicity count of membership in C (0/1) */
static int Sdist[64], ns;

static int sumfree_add_ok(int d){
  /* would adding +-d to C keep it sum-free? C' = C u {d,-d}. Need no a+b=c in C'. */
  int e[2]={d,(n-d)%n}; int ne=(2*d==n)?1:2;
  /* temporarily add */
  for(int i=0;i<ne;i++) inC[e[i]]++;
  int ok=1;
  for(int i=0;i<ne && ok;i++){
    int x=e[i];
    for(int a=1;a<n && ok;a++) if(inC[a]){
      /* sums involving x: x+a in C ? ; and differences: c - x = a? covered by symmetric */
      if(inC[(x+a)%n]) ok=0;
    }
  }
  for(int i=0;i<ne;i++) inC[e[i]]--;
  return ok;
}
static int complete(void){
  static int cov[MAXN]; memset(cov,0,sizeof(int)*n);
  cov[0]=1;
  for(int a=1;a<n;a++) if(inC[a]){ cov[a]=1; for(int b=1;b<n;b++) if(inC[b]) cov[(a+b)%n]=1; }
  for(int i=0;i<n;i++) if(!cov[i]) return 0;
  return 1;
}
static void test(void){
  cnt_complete++;
  graph g; g.n=n;
  for(int u=0;u<n;u++){ bs_clear(&g.adj[u]); for(int a=1;a<n;a++) if(inC[a]) bs_set(&g.adj[u],(u+a)%n); }
  bs P=bs_full(n); P=bs_andnot(P,g.adj[0]); bs_reset(&P,0);
  int al = 1+mis_of(&g,P,t-1);     /* stops once >= t-1 found; then we need to ensure not >= t */
  if(al < t-1) return;              /* alpha < t-1: R(3,t-1)-good, not what we want */
  al = 1+mis_of(&g,P,t);            /* exact up to t */
  if(al != t-1) return;
  cnt_alpha++;
  for(int i=0;i<ns;i++){ if(!edge_critical(&g,0,Sdist[i],t,NULL)) return; }
  cnt_ds++;
  printf("DS t=%d n=%d deg=%d D=",t,n,bs_count(&g.adj[0]));
  for(int i=0;i<ns;i++) printf("%d%s",Sdist[i],i+1<ns?",":"\n");
  fflush(stdout);
}
static void rec(int next,int deg){
  cnt_sf++;
  if(ns>0 && complete()) test();
  for(int d=next; d<=half; d++){
    int dd=(2*d==n)?1:2;
    if(deg+dd>t-1) continue;
    if(!sumfree_add_ok(d)) continue;
    inC[d]++; if(2*d!=n) inC[n-d]++;
    Sdist[ns++]=d;
    rec(d+1,deg+dd);
    ns--; inC[d]--; if(2*d!=n) inC[n-d]--;
  }
}
int main(int argc,char**argv){
  if(argc<4){ fprintf(stderr,"usage: circsearch t nmin nmax\n"); return 2; }
  t=atoi(argv[1]); int n0=atoi(argv[2]), n1=atoi(argv[3]);
  for(n=n0;n<=n1;n++){
    if(n>MAXN) break;
    half=n/2; memset(inC,0,sizeof inC); ns=0;
    cnt_sf=cnt_complete=cnt_alpha=cnt_ds=0;
    rec(1,0);
    printf("n=%d t=%d sumfree_sets=%lld maximal=%lld alpha_ok=%lld ds=%lld\n",n,t,cnt_sf,cnt_complete,cnt_alpha,cnt_ds);
    fflush(stdout);
  }
  return 0;
}
