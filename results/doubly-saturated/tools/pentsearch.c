/* pentsearch: pentagon-blow-up Cayley graphs on G = Z5 x|_r Z_k (metacyclic, element a^i b^j = i*k+j).
   S = {a, a^-1} u { a^{c_j} b^j : j = 1..k-1 }  (exactly one element over each nontrivial coset of <a>),
   inverse-closed. Quotient by <a> is K_k; each coset of <a> induces a 5-cycle.
   usage: pentsearch t k r [maxprint]   (t-1 = k+1 forces degree t-1, i.e. k = t-2)
   Tests product-free, complete, alpha = t-1, edge criticality. */
#include "ds.h"
static int n,k,r,t,T[MAXN][MAXN],inv_[MAXN],inS[MAXN],Sl[MAXN],ns;
static long long cnt_leaf,cnt_max,cnt_alpha,cnt_ds; static int maxprint;
static int pw(int b,int e,int m){int x=1%m; while(e-->0) x=x*b%m; return x;}
static int mul(int x,int y){ int i=x/k,j=x%k,u=y/k,v=y%k; int e=(i+u*pw(r,j,5))%5; return e*k+(j+v)%k; }
static int prodfree(void){ for(int a=0;a<ns;a++) for(int b=0;b<ns;b++) if(inS[T[Sl[a]][Sl[b]]]) return 0; return 1; }
static int complete(void){ static int cov[MAXN]; memset(cov,0,sizeof(int)*n); cov[0]=1;
  for(int a=0;a<ns;a++){ cov[Sl[a]]=1; for(int b=0;b<ns;b++) cov[T[Sl[a]][Sl[b]]]=1; }
  for(int i=0;i<n;i++) if(!cov[i]) return 0; return 1; }
static void leaf(void){
  cnt_leaf++; if(getenv("DBG")) fprintf(stderr,"leaf %lld\n",cnt_leaf);
  if(!prodfree()||!complete()) return; cnt_max++;
  graph g; g.n=n; for(int x=0;x<n;x++){ bs_clear(&g.adj[x]); for(int i=0;i<ns;i++) bs_set(&g.adj[x],T[x][Sl[i]]); }
  bs P=bs_full(n); P=bs_andnot(P,g.adj[0]); bs_reset(&P,0);
  int al=1+mis_of(&g,P,t); if(al!=t-1) return; cnt_alpha++;
  for(int i=0;i<ns;i++) if(!edge_critical(&g,0,Sl[i],t,NULL)) return;
  cnt_ds++;
  if(cnt_ds<=maxprint){ printf("DS t=%d n=%d group=meta(m=5,k=%d,r=%d,s=0) S=",t,n,k,r);
    for(int i=0;i<ns;i++) printf("%d%s",Sl[i],i+1<ns?",":"\n"); printf("   c_j:");
    for(int i=0;i<ns;i++) if(Sl[i]%k) printf(" j=%d:c=%d",Sl[i]%k,Sl[i]/k); printf("\n"); fflush(stdout);}
}
static void rec(int j){
  if(j>k-j){ leaf(); return; }
  for(int c=0;c<5;c++){
    int x=c*k+j, y=inv_[x];
    if(j==k-j && y!=x) continue;
    /* early product check only for new elements vs existing */
    inS[x]=1; Sl[ns++]=x; if(y!=x){ inS[y]=1; Sl[ns++]=y; }
    int ok=1;
    for(int a=0;a<ns&&ok;a++) for(int b=0;b<ns&&ok;b++){
      int sa=Sl[a],sb=Sl[b]; if(sa!=x&&sa!=y&&sb!=x&&sb!=y&&!inS[T[sa][sb]]) continue;
      if(inS[T[sa][sb]]) ok=0; }
    if(ok) rec(j+1);
    if(y!=x){ inS[y]=0; ns--; } inS[x]=0; ns--;
  }
}
int main(int argc,char**argv){
  t=atoi(argv[1]); k=atoi(argv[2]); r=atoi(argv[3]); maxprint=argc>4?atoi(argv[4]):5;
  if(pw(r,k,5)!=1){ fprintf(stderr,"r^k != 1 mod 5\n"); return 2; }
  n=5*k; if(n>MAXN){fprintf(stderr,"n too big\n");return 2;}
  for(int x=0;x<n;x++) for(int y=0;y<n;y++){ T[x][y]=mul(x,y); if(T[x][y]==0) inv_[x]=y; }
  memset(inS,0,sizeof inS); ns=0;
  int a1=1*k, a4=4*k; inS[a1]=inS[a4]=1; Sl[ns++]=a1; Sl[ns++]=a4;
  rec(1);
  printf("t=%d k=%d r=%d leaves=%lld maximal=%lld alpha_ok=%lld ds=%lld\n",t,k,r,cnt_leaf,cnt_max,cnt_alpha,cnt_ds);
  return 0;
}
