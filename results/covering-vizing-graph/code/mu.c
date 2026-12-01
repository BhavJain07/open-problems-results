// annotate graph list with mu_2, mu_3, mu_4 (capped at 12): line -> n gm rho mu2 mu3 mu4 adj...
#include "core.h"
int main(int argc,char**argv){ int r=atoi(argv[1]); int n,gm,rho; uint32_t adj[32];
  while(scanf("%d %d %d",&n,&gm,&rho)==3){ graph g; memset(&g,0,sizeof g); g.n=n; for(int v=0;v<n;v++){scanf("%x",&adj[v]); g.adj[v]=adj[v];} g_dist(&g);
    int m2=mu_k(&g,r,2,12), m3=mu_k(&g,r,3,12), m4=mu_k(&g,r,4,12);
    printf("%d %d %d %d %d %d",n,gm,rho,m2,m3,m4); for(int v=0;v<n;v++) printf(" %x",adj[v]); printf("\n"); } }
