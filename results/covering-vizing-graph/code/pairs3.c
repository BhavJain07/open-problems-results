// test all pairs (G in fileA, H in fileB): is gamma_r(G x H) <= gamma(G)gamma(H)-1 ?
// usage: pairs r fileA fileB [nodelimit]
#include "core.h"
#include "setcover.h"
static sbs SETS[1024];
typedef struct{int n,gm,rho; uint32_t adj[32];} rec;
static rec* load(const char*f,int*cnt){ FILE*fp=fopen(f,"r"); rec*a=NULL; int n=0,cap=0; rec x;
  while(fscanf(fp,"%d %d %d",&x.n,&x.gm,&x.rho)==3){ for(int v=0;v<x.n;v++) fscanf(fp,"%x",&x.adj[v]); if(n==cap){cap=cap?2*cap:256; a=realloc(a,cap*sizeof(rec));} a[n++]=x; }
  fclose(fp); *cnt=n; return a; }
static void mk(rec*x,graph*g){ memset(g,0,sizeof *g); g->n=x->n; for(int v=0;v<x->n;v++) g->adj[v]=x->adj[v]; g_dist(g); }
static int SYM=0;
int main(int argc,char**argv){ SYM=getenv("SYM")!=NULL;
  int r=atoi(argv[1]); int na,nb; rec*A=load(argv[2],&na),*B=load(argv[3],&nb); XLIMIT=argc>4?atol(argv[4]):0;
  long tested=0,ab=0,viol=0;
  for(int i=0;i<na;i++){ graph G; mk(&A[i],&G);
    for(int j=(SYM?i:0);j<nb;j++){ graph H; mk(&B[j],&H);
      int K=A[i].gm*B[j].gm-1; tested++; if(tested%20000==0){fprintf(stderr,"progress i=%d/%d tested=%ld\n",i,na,tested);}
      int V=G.n*H.n, n=H.n; for(int c=0;c<V;c++){ memset(&SETS[c],0,sizeof(sbs)); for(int p=0;p<V;p++) if(G.d[c/n][p/n]+H.d[c%n][p%n]<=r) sb_s(&SETS[c],p); }
      int res=x_solve(V,V,SETS,K);
      if(XABORT){ab++; printf("ABORT %d %d\n",i,j); continue;}
      if(res){ viol++; printf("COUNTEREXAMPLE r=%d gG=%d gH=%d cover size %d\n",r,A[i].gm,B[j].gm,K); g_print(&G,stdout); g_print(&H,stdout);
        for(int t=0;t<K;t++) printf("(%d,%d) ",XSOL[t]/H.n,XSOL[t]%H.n); printf("\n"); fflush(stdout); }
    } }
  printf("pairs tested %ld aborted %ld counterexamples %ld\n",tested,ab,viol);
}
