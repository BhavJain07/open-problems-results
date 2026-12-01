/* Simulated annealing over Z_m-invariant tournaments: k orbits of size m (m odd) plus F
 * fixed points (F in {0,1}).  Variables = orbits of vertex pairs under the shift.
 * Cost = number of undominated 4-sets containing a base vertex (i,0) or the fixed point
 * (zero iff property S_4, since every Z_m-orbit of 4-sets meets such a set).
 * usage: sa_struct k m F seed iters T0 T1 [restarts]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
#define MAXN 72
#define BIT(i) (((u128)1)<<(i))
int k,m,F,N; u128 In[MAXN];
int nvar; int *vu,*vv,*vlen; int (*pu)[MAXN],(*pv)[MAXN]; /* var -> list of (u,v) arcs u->v when var=1 */
char *val; int base[MAXN], nb;
static uint64_t rs; static inline uint64_t rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static int shift(int u,int t){ if(u>=k*m) return u; return (u/m)*m+((u%m)+t)%m; }
static void setarc(int u,int v){ /* u->v */ In[v]|=BIT(u); In[u]&=~BIT(v); }
static void applyvar(int i){ for(int j=0;j<vlen[i];j++){ if(val[i]) setarc(pu[i][j],pv[i][j]); else setarc(pv[i][j],pu[i][j]); } }
static long cost(void){
  long c=0;
  for(int bi=0;bi<nb;bi++){ int b=base[bi]; u128 Ib=In[b];
    for(int a=0;a<N;a++){ if(a==b) continue; u128 A=Ib&In[a];
      for(int e=a+1;e<N;e++){ if(e==b) continue; u128 E=A&In[e];
        if(!E){ c+= (N-1-e) - (b>e ? 1 : 0); continue; }
        for(int f=e+1;f<N;f++){ if(f==b) continue; if(!(E&In[f])) c++; } } } }
  return c;
}
int main(int argc,char**argv){
  k=atoi(argv[1]); m=atoi(argv[2]); F=atoi(argv[3]); rs=strtoull(argv[4],0,10)*0x9E3779B97F4A7C15ULL+1;
  long long iters=atoll(argv[5]); double T0=atof(argv[6]),T1=atof(argv[7]); int R=argc>8?atoi(argv[8]):1;
  N=k*m+F; if(N>MAXN||m%2==0) return 1;
  /* pair orbits */
  static int seen[MAXN][MAXN]; nvar=0; int cap=N*N;
  vlen=calloc(cap,sizeof(int)); pu=malloc(sizeof(*pu)*cap); pv=malloc(sizeof(*pv)*cap); val=calloc(cap,1);
  for(int u=0;u<N;u++)for(int v=u+1;v<N;v++) if(!seen[u][v]){
    int i=nvar++;
    for(int t=0;t<m;t++){ int a=shift(u,t),b=shift(v,t); int lo=a<b?a:b,hi=a<b?b:a;
      if(seen[lo][hi]) continue; seen[lo][hi]=1; pu[i][vlen[i]]=a; pv[i][vlen[i]]=b; vlen[i]++; } }
  nb=0; for(int i=0;i<k;i++) base[nb++]=i*m; if(F) base[nb++]=k*m;
  printf("k=%d m=%d F=%d N=%d vars=%d\n",k,m,F,N,nvar); fflush(stdout);
  long gbest=1L<<60;
  for(int r=0;r<R;r++){
    memset(In,0,sizeof In);
    for(int i=0;i<nvar;i++){ val[i]=rnd()&1; applyvar(i); }
    long c=cost(), best=c;
    for(long long it=0;it<iters && c>0;it++){
      double T=T0*pow(T1/T0,(double)it/iters);
      int i=rnd()%nvar; val[i]^=1; applyvar(i); long c2=cost(); long d=c2-c;
      if(d<=0 || (double)(rnd()>>11)/9007199254740992.0 < exp(-d/T)){ c=c2; if(c<best) best=c; }
      else { val[i]^=1; applyvar(i); }
    }
    if(best<gbest) gbest=best;
    printf("restart %d final=%ld best=%ld\n",r,c,best); fflush(stdout);
    if(c==0){ printf("SOLUTION N=%d\n",N); printf("{\"N\": %d, \"out\": [",N);
      for(int x=0;x<N;x++){ printf("%s[",x?", ":""); int first=1; for(int y=0;y<N;y++) if(In[y]>>x&1){ printf("%s%d",first?"":", ",y); first=0;} printf("]"); }
      printf("]}\n"); fflush(stdout); return 0; }
  }
  printf("GLOBAL best=%ld\n",gbest); return 0;
}
