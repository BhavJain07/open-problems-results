// rerun specific pairs (indices from ABORT lines on stdin) with the reduction solver
// usage: pairs2 r fileA fileB [limit] < list_of "i j"
#include "core.h"
#include "setcover.h"
typedef struct{int n,gm,rho; uint32_t adj[32];} rec;
static rec* load(const char*f,int*cnt){ FILE*fp=fopen(f,"r"); rec*a=NULL; int n=0,cap=0; rec x;
  while(fscanf(fp,"%d %d %d",&x.n,&x.gm,&x.rho)==3){ for(int v=0;v<x.n;v++) fscanf(fp,"%x",&x.adj[v]); if(n==cap){cap=cap?2*cap:256; a=realloc(a,cap*sizeof(rec));} a[n++]=x; }
  fclose(fp); *cnt=n; return a; }
static void mk(rec*x,graph*g){ memset(g,0,sizeof *g); g->n=x->n; for(int v=0;v<x->n;v++) g->adj[v]=x->adj[v]; g_dist(g); }
static sbs SETS[1024];
int main(int argc,char**argv){ int r=atoi(argv[1]); int na,nb; rec*A=load(argv[2],&na),*B=load(argv[3],&nb); XLIMIT=argc>4?atol(argv[4]):0;
  int i,j; long t=0,ab=0,viol=0;
  while(scanf("%d %d",&i,&j)==2){ graph G,H; mk(&A[i],&G); mk(&B[j],&H); int m=G.n,n=H.n,V=m*n,K=A[i].gm*B[j].gm-1+(getenv("KADD")?atoi(getenv("KADD")):0); t++;
    for(int c=0;c<V;c++){ memset(&SETS[c],0,sizeof(sbs)); for(int p=0;p<V;p++) if(G.d[c/n][p/n]+H.d[c%n][p%n]<=r) sb_s(&SETS[c],p); }
    int ok=x_solve(V,V,SETS,K);
    if(XABORT){ab++; printf("ABORT %d %d\n",i,j); continue;}
    if(ok){viol++; printf("COUNTEREXAMPLE %d %d K=%d:",i,j,K); for(int q=0;q<K;q++) printf(" (%d,%d)",XSOL[q]/n,XSOL[q]%n); printf("\n");}
    else printf("OK %d %d nodes=%ld\n",i,j,XNODES); fflush(stdout); }
  printf("pairs %ld aborted %ld counterexamples %ld\n",t,ab,viol); }
