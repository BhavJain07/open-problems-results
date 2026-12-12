/* cayleysearch: exhaustive search for doubly saturated R(3,t)-good Cayley graphs.
   usage: cayleysearch t nmin nmax < groups.txt     (format of groups.py)
   For each group: enumerate inverse-closed S (unions of {g,g^-1}) with |S| <= t-1,
   product-free (no a*b in S for a,b in S), complete (S u SS u {e} = G), then check
   alpha = t-1 (vertex-transitive: 1 + alpha of non-neighbourhood of e) and that each
   edge {e,s}, s in S, is critical. Cay(G,S): x ~ y iff x^-1 y in S. */
#include "ds.h"
static int n,t; static int T[MAXN][MAXN], inv_[MAXN];
static int cls[MAXN][2], csz[MAXN], ncls;
static int inS[MAXN], Sl[MAXN], ns;
static long long cnt_nodes,cnt_max,cnt_alpha,cnt_ds; static char gname[256];

static int addok(int c){
  for(int q=0;q<csz[c];q++) inS[cls[c][q]]=1;
  int ok=1;
  for(int q=0;q<csz[c]&&ok;q++){ int x=cls[c][q];
    for(int a=1;a<n&&ok;a++) if(inS[a]){ if(inS[T[x][a]]||inS[T[a][x]]) ok=0; } }
  for(int q=0;q<csz[c];q++) inS[cls[c][q]]=0;
  return ok;
}
static int complete(void){
  static int cov[MAXN]; memset(cov,0,sizeof(int)*n); cov[0]=1;
  for(int i=0;i<ns;i++){ int a=Sl[i]; cov[a]=1; for(int j=0;j<ns;j++) cov[T[a][Sl[j]]]=1; }
  for(int i=0;i<n;i++) if(!cov[i]) return 0; return 1;
}
static void test(void){
  cnt_max++;
  graph g; g.n=n;
  for(int x=0;x<n;x++){ bs_clear(&g.adj[x]); for(int i=0;i<ns;i++) bs_set(&g.adj[x],T[x][Sl[i]]); }
  bs P=bs_full(n); P=bs_andnot(P,g.adj[0]); bs_reset(&P,0);
  int al=1+mis_of(&g,P,t-1); if(al<t-1) return;
  al=1+mis_of(&g,P,t); if(al!=t-1) return;
  cnt_alpha++;
  for(int i=0;i<ns;i++) if(!edge_critical(&g,0,Sl[i],t,NULL)) return;
  cnt_ds++;
  printf("DS t=%d n=%d group=%s S=",t,n,gname);
  for(int i=0;i<ns;i++) printf("%d%s",Sl[i],i+1<ns?",":"\n"); fflush(stdout);
}
static void rec(int next,int deg){
  cnt_nodes++;
  if(ns>0 && complete()) test();
  for(int c=next;c<ncls;c++){
    if(deg+csz[c]>t-1) continue;
    if(!addok(c)) continue;
    for(int q=0;q<csz[c];q++){ inS[cls[c][q]]=1; Sl[ns++]=cls[c][q]; }
    rec(c+1,deg+csz[c]);
    for(int q=0;q<csz[c];q++){ inS[cls[c][q]]=0; ns--; }
  }
}
int main(int argc,char**argv){
  t=atoi(argv[1]); int n0=atoi(argv[2]),n1=atoi(argv[3]);
  char tag[8];
  while(scanf("%7s %255s %d",tag,gname,&n)==3){
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(scanf("%d",&T[i][j])!=1) return 3;
    if(n<n0||n>n1||n>MAXN) continue;
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(T[i][j]==0) inv_[i]=j;
    ncls=0; int used[MAXN]={0};
    for(int g=1;g<n;g++) if(!used[g]){ used[g]=used[inv_[g]]=1; cls[ncls][0]=g; csz[ncls]=1;
      if(inv_[g]!=g){ cls[ncls][1]=inv_[g]; csz[ncls]=2; } ncls++; }
    memset(inS,0,sizeof inS); ns=0; cnt_nodes=cnt_max=cnt_alpha=cnt_ds=0;
    rec(0,0);
    printf("group %s n=%d nodes=%lld maximal=%lld alpha_ok=%lld ds=%lld\n",gname,n,cnt_nodes,cnt_max,cnt_alpha,cnt_ds);
    fflush(stdout);
  }
  return 0;
}
