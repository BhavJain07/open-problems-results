// sample edge-maximal graphs in the class {connected G on n vertices : gamma_r(G) >= k}
// start: random tree with gamma_r >= k; saturate by adding non-edges in random order (one pass suffices,
// since gamma_r is monotone non-increasing under edge addition). Output distinct (by invariant hash) maximal
// graphs with rho_{2r} < gamma_r.  usage: sat r k n samples seed
#include "core.h"
static uint64_t S=88172645463325252ULL; static uint64_t xr(){S^=S<<13;S^=S>>7;S^=S<<17;return S;}
static uint64_t inv_hash(graph*g){ // isomorphism invariant: sorted multiset of sorted distance rows + refinement
  uint64_t h[32]; int n=g->n;
  for(int v=0;v<n;v++){ int cnt[33]={0}; for(int u=0;u<n;u++) cnt[g->d[v][u]]++; uint64_t x=1469598103934665603ULL; for(int i=0;i<33;i++){x^=cnt[i]; x*=1099511628211ULL;} h[v]=x; }
  for(int it=0;it<4;it++){ uint64_t nh[32]; for(int v=0;v<n;v++){ uint64_t s=0,p=1; for(int u=0;u<n;u++) if(g->adj[v]>>u&1){ s+=h[u]*0x9E3779B97F4A7C15ULL; p*= (h[u]|1);} nh[v]=(h[v]*31+s)^(p>>7); } memcpy(h,nh,sizeof(uint64_t)*n); }
  for(int i=1;i<n;i++){uint64_t x=h[i];int j=i-1;while(j>=0&&h[j]>x){h[j+1]=h[j];j--;}h[j+1]=x;}
  uint64_t x=n; for(int v=0;v<n;v++){x^=h[v]; x*=0x100000001B3ULL; x^=x>>31;} return x; }
#define HS (1<<22)
static uint64_t seen[HS];
int main(int argc,char**argv){ int r=atoi(argv[1]),k=atoi(argv[2]),n=atoi(argv[3]); long samples=atol(argv[4]); S^=atol(argv[5])*0x9E3779B97F4A7C15ULL;
  long distinct=0, out=0;
  for(long s=0;s<samples;s++){
    graph g; memset(&g,0,sizeof g); g.n=n;
    // random tree: mix of random recursive tree and path-biased attachment
    int mode=xr()%3;
    for(int v=1;v<n;v++){ int u; if(mode==0) u=xr()%v; else if(mode==1) u=v-1-(xr()%(1+(xr()%3))); else u=(xr()%4==0)?xr()%v:v-1; if(u<0)u=0; g.adj[u]|=1u<<v; g.adj[v]|=1u<<u; }
    g_dist(&g); if(gamma_r(&g,r,0)<k) continue;
    int pa[600],pb[600],np=0; for(int a=0;a<n;a++) for(int b=a+1;b<n;b++) if(!(g.adj[a]>>b&1)){pa[np]=a;pb[np]=b;np++;}
    for(int i=np-1;i>0;i--){int j=xr()%(i+1); int t=pa[i];pa[i]=pa[j];pa[j]=t; t=pb[i];pb[i]=pb[j];pb[j]=t;}
    for(int i=0;i<np;i++){ graph h=g; h.adj[pa[i]]|=1u<<pb[i]; h.adj[pb[i]]|=1u<<pa[i]; g_dist(&h); if(gamma_r(&h,r,0)>=k) g=h; }
    uint64_t key=inv_hash(&g); size_t idx=key%HS; int dup=0; while(seen[idx]){ if(seen[idx]==key){dup=1;break;} idx=(idx+1)%HS; }
    if(dup) continue; seen[idx]=key; distinct++;
    int gm=gamma_r(&g,r,0), rho=packing_r(&g,r); if(rho>=gm) continue;
    printf("%d %d %d",n,gm,rho); for(int v=0;v<n;v++) printf(" %x",g.adj[v]); printf("\n"); out++;
  }
  fprintf(stderr,"r=%d k=%d n=%d samples=%ld distinct_maximal=%ld written=%ld\n",r,k,n,samples,distinct,out);
}
