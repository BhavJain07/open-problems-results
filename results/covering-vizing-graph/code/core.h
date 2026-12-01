// core routines: graphs (n<=32), distance-r domination, 2r-packing, product cover test
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { int n; uint32_t adj[32]; int d[32][32]; } graph;
static void g_dist(graph*g){
  for(int s=0;s<g->n;s++){ for(int v=0;v<g->n;v++) g->d[s][v]=-1; g->d[s][s]=0;
    int q[32],h=0,t=0; q[t++]=s;
    while(h<t){int u=q[h++]; uint32_t a=g->adj[u]; while(a){int v=__builtin_ctz(a); a&=a-1; if(g->d[s][v]<0){g->d[s][v]=g->d[s][u]+1; q[t++]=v;}}}}
}
static int g_connected(graph*g){ for(int v=0;v<g->n;v++) if(g->d[0][v]<0) return 0; return 1;}
// small set cover over <=32 elements
static uint32_t SB[32]; static int SN, SBEST; static uint32_t SSOL, SCUR;
static void sc_rec(uint32_t unc,int depth,uint32_t cur){
  if(!unc){ if(depth<SBEST){SBEST=depth;SSOL=cur;} return;}
  if(depth+1>=SBEST) return;
  int e=__builtin_ctz(unc); int bc=99;
  for(uint32_t x=unc;x;x&=x-1){int f=__builtin_ctz(x); int c=0; for(int s=0;s<SN;s++) if(SB[s]>>f&1) c++; if(c<bc){bc=c;e=f;}}
  for(int s=0;s<SN;s++) if(SB[s]>>e&1) sc_rec(unc&~SB[s],depth+1,cur|(1u<<s));
}
static int gamma_r(graph*g,int r,uint32_t*sol){
  SN=g->n; for(int c=0;c<g->n;c++){SB[c]=0; for(int v=0;v<g->n;v++) if(g->d[c][v]<=r) SB[c]|=1u<<v;}
  SBEST=g->n+1; uint32_t all=(g->n==32)?0xffffffffu:((1u<<g->n)-1); sc_rec(all,0,0); if(sol)*sol=SSOL; return SBEST;
}
// packing: max set with pairwise distance > 2r
static int PB; static uint32_t CONF[32];
static void pk_rec(uint32_t cand,int sz){ if(!cand){if(sz>PB)PB=sz;return;} if(sz+__builtin_popcount(cand)<=PB) return;
  int v=__builtin_ctz(cand); pk_rec(cand&~CONF[v]&~(1u<<v),sz+1); pk_rec(cand&~(1u<<v),sz);}
static int packing_r(graph*g,int r){ for(int a=0;a<g->n;a++){CONF[a]=0; for(int b=0;b<g->n;b++) if(g->d[a][b]<=2*r) CONF[a]|=1u<<b;}
  PB=0; pk_rec((g->n==32)?0xffffffffu:((1u<<g->n)-1),0); return PB;}
// product cover: can G x H be r-dominated with K centres?
#define PW 16
typedef struct{uint64_t w[PW];}pbs;
static pbs PBALL[1024], PCONF[1024]; static int PV, PK, PCENT[64], PMAXB; static long PNODES, PLIMIT=0; static int PABORT;
static int pcnt(const pbs*a){int c=0; for(int k=0;k<PW;k++) c+=__builtin_popcountll(a->w[k]); return c;}
static int prec(pbs*unc,int depth){
  int u=pcnt(unc); if(!u) return 1; if(depth>=PK) return 0;
  if(PLIMIT && ++PNODES>PLIMIT){PABORT=1; return 0;} if(PABORT) return 0;
  // bound: greedy set of uncovered elements pairwise at distance > 2r (no ball covers two)
  { pbs avail=*unc; int cnt=0;
    for(int k=0;k<PW;k++){ while(avail.w[k]){ int e=k*64+__builtin_ctzll(avail.w[k]); cnt++; if(depth+cnt>PK) return 0;
        for(int j=0;j<PW;j++) avail.w[j]&=~PCONF[e].w[j]; } } }
  int mx=0; for(int c=0;c<PV;c++){int s=0; for(int k=0;k<PW;k++) s+=__builtin_popcountll(unc->w[k]&PBALL[c].w[k]); if(s>mx) mx=s;}
  if(u>(PK-depth)*mx) return 0;
  // element covered by fewest balls
  int be=-1,bc=1<<30;
  for(int k=0;k<PW;k++){uint64_t x=unc->w[k]; while(x){int e=k*64+__builtin_ctzll(x); x&=x-1; int c=0; for(int s=0;s<PV;s++) if(PBALL[s].w[e>>6]>>(e&63)&1) c++; if(c<bc){bc=c;be=e;}}}
  for(int s=0;s<PV;s++) if(PBALL[s].w[be>>6]>>(be&63)&1){
    pbs nu; for(int k=0;k<PW;k++) nu.w[k]=unc->w[k]&~PBALL[s].w[k]; PCENT[depth]=s; if(prec(&nu,depth+1)) return 1; }
  return 0;
}
static int product_cover(graph*G,graph*H,int r,int K){
  int m=G->n,n=H->n; PV=m*n; if(PV>PW*64){fprintf(stderr,"too big\n"); exit(1);} PK=K;
  for(int c=0;c<PV;c++){ memset(&PBALL[c],0,sizeof(pbs)); int a=c/n,b=c%n;
    memset(&PCONF[c],0,sizeof(pbs));
    for(int p=0;p<PV;p++){ int dd=G->d[a][p/n]+H->d[b][p%n]; if(dd<=r) PBALL[c].w[p>>6]|=1ULL<<(p&63); if(dd<=2*r) PCONF[c].w[p>>6]|=1ULL<<(p&63);} }
  PNODES=0; PABORT=0;
  pbs unc; memset(&unc,0,sizeof unc); for(int p=0;p<PV;p++) unc.w[p>>6]|=1ULL<<(p&63);
  return prec(&unc,0);
}
static void g_print(graph*g,FILE*f){ fprintf(f,"n=%d edges:",g->n); for(int a=0;a<g->n;a++) for(int b=a+1;b<g->n;b++) if(g->adj[a]>>b&1) fprintf(f," %d-%d",a,b); fprintf(f,"\n");}
// multiset k-fold r-domination: min sum of integer weights w>=0 with w(B_r(v)) >= k for all v; search up to cap
static int MUB[32][32]; static int MUN; static uint32_t MUBALL[32];
static int mu_rec(int*cov,int k,int left){
  int bv=-1,bc=99; for(int v=0;v<MUN;v++) if(cov[v]<k){ int c=__builtin_popcount(MUBALL[v]); if(bv<0 || (k-cov[v])*100-c > (k-cov[bv])*100-bc){bv=v;bc=c;} }
  if(bv<0) return 1; if(left<=0) return 0;
  for(uint32_t x=MUBALL[bv];x;x&=x-1){ int u=__builtin_ctz(x);
    for(uint32_t y=MUBALL[u];y;y&=y-1) cov[__builtin_ctz(y)]++;
    int ok=mu_rec(cov,k,left-1);
    for(uint32_t y=MUBALL[u];y;y&=y-1) cov[__builtin_ctz(y)]--;
    if(ok) return 1; }
  return 0; }
static int mu_k(graph*g,int r,int k,int cap){ MUN=g->n; for(int v=0;v<g->n;v++){MUBALL[v]=0; for(int u=0;u<g->n;u++) if(g->d[v][u]<=r) MUBALL[v]|=1u<<u;}
  for(int t=k;t<=cap;t++){ int cov[32]={0}; if(mu_rec(cov,k,t)) return t; } return cap+1; }
