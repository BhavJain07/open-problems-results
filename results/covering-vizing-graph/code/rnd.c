#include "core.h"
#include <time.h>
static uint64_t S=88172645463325252ULL; static uint64_t xr(){S^=S<<13;S^=S>>7;S^=S<<17;return S;}
static void rgraph(graph*g,int n,int extra){ memset(g,0,sizeof *g); g->n=n;
  for(int v=1;v<n;v++){int u=xr()%v; g->adj[u]|=1u<<v; g->adj[v]|=1u<<u;}
  for(int e=0;e<extra;e++){int a=xr()%n,b=xr()%n; if(a!=b){g->adj[a]|=1u<<b; g->adj[b]|=1u<<a;}}
  // random relabel unnecessary
  g_dist(g);}
int main(int argc,char**argv){
  int r=atoi(argv[1]); long iters=atol(argv[2]); S^=atol(argv[3])*0x9E3779B97F4A7C15ULL;
  int nmin=atoi(argv[4]), nmax=atoi(argv[5]);
  long tested=0,aborted=0;
  for(long it=0;it<iters;it++){
    graph G,H; int n1=nmin+xr()%(nmax-nmin+1), n2=nmin+xr()%(nmax-nmin+1);
    rgraph(&G,n1,xr()%5); rgraph(&H,n2,xr()%5);
    int gG=gamma_r(&G,r,0), gH=gamma_r(&H,r,0); if(gG<2||gH<2||gG*gH<6) continue;
    if(packing_r(&G,r)==gG||packing_r(&H,r)==gH) continue;
    if(n1*n2>1024||gG*gH>12) continue; PLIMIT=2000000;
    tested++;
    int res=product_cover(&G,&H,r,gG*gH-1); if(PABORT){aborted++; continue;}
    if(res){ printf("COUNTEREXAMPLE r=%d gG=%d gH=%d\n",r,gG,gH); g_print(&G,stdout); g_print(&H,stdout);
      for(int i=0;i<gG*gH-1;i++) printf("(%d,%d) ",PCENT[i]/n2,PCENT[i]%n2); printf("\n"); fflush(stdout);}
  }
  printf("tested %ld aborted %ld\n",tested,aborted);
}
