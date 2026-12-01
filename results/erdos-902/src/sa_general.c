/* Simulated annealing for a general tournament on N vertices with property S_4.
 * Cost = number of 4-sets with no dominator.  c[X] = number of dominators of X.
 * Move: reverse one arc.  usage: sa_general N seed iters T0 T1 [init: rand|qr67]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#define MAXN 70
typedef unsigned __int128 u128;
int N; u128 Out[MAXN]; uint8_t *c; long long B[MAXN+1][5];
static uint64_t rs;
static inline uint64_t rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static inline long rank4(int a,int b,int c_,int d){ /* any order */
  int t[4]={a,b,c_,d};
  for(int i=1;i<4;i++){int x=t[i],j=i-1; while(j>=0&&t[j]>x){t[j+1]=t[j];j--;} t[j+1]=x;}
  return B[t[0]][1]+B[t[1]][2]+B[t[2]][3]+B[t[3]][4];
}
#define BIT(i) (((u128)1)<<(i))
static int lst[MAXN];
static int tolist(u128 m,int*l){int k=0; while(m){ uint64_t lo=(uint64_t)m; int i; if(lo) i=__builtin_ctzll(lo); else i=64+__builtin_ctzll((uint64_t)(m>>64)); l[k++]=i; m&=m-1;} return k;}
/* delta of cost if arc u->v is reversed; apply if doit */
static long delta(int u,int v,int doit){
  long d=0; int l[MAXN], k;
  /* sets {v}+Y, Y subset Out(u)\{v}, size 3: lose dominator u */
  k=tolist(Out[u]&~BIT(v),l);
  for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)for(int h=j+1;h<k;h++){
    long r=rank4(v,l[i],l[j],l[h]); if(c[r]==1) d++; if(doit) c[r]--; }
  /* sets {u}+Y, Y subset Out(v)\{u}: gain dominator v (after reversal v->u) */
  k=tolist(Out[v]&~BIT(u),l);
  for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)for(int h=j+1;h<k;h++){
    long r=rank4(u,l[i],l[j],l[h]); if(c[r]==0) d--; if(doit) c[r]++; }
  if(doit){ Out[u]&=~BIT(v); Out[v]|=BIT(u); }
  return d;
}
static long fullcost(void){
  long cost=0; memset(c,0,B[N][4]);
  for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int e=b+1;e<N;e++)for(int f=e+1;f<N;f++){
    u128 S=BIT(a)|BIT(b)|BIT(e)|BIT(f); int cnt=0;
    for(int y=0;y<N;y++) if(!(S>>y&1) && (Out[y]&S)==S) cnt++;
    c[B[a][1]+B[b][2]+B[e][3]+B[f][4]]=cnt>255?255:cnt; if(!cnt) cost++; }
  return cost;
}
int main(int argc,char**argv){
  N=atoi(argv[1]); rs=strtoull(argv[2],0,10)*2654435761ULL+12345; long long iters=atoll(argv[3]);
  double T0=atof(argv[4]),T1=atof(argv[5]); const char*init=argc>6?argv[6]:"rand";
  for(int i=0;i<=N;i++){B[i][0]=1; for(int k=1;k<5;k++) B[i][k]= i==0?0: B[i-1][k-1]+B[i-1][k];}
  c=malloc(B[N][4]);
  memset(Out,0,sizeof Out);
  if(!strcmp(init,"qr67")){ /* QR67 restricted to vertices 0..N-1 */
    int p=67; int qr[67]={0}; for(int x=1;x<p;x++) qr[x*x%p]=1;
    for(int x=0;x<N;x++)for(int y=0;y<N;y++) if(x!=y && qr[((y-x)%p+p)%p]) Out[x]|=BIT(y);
  } else if(!strncmp(init,"rot",3)){ /* rotational on N (N odd) with random D */
    for(int g=1;g<=(N-1)/2;g++){ int d= (rnd()&1)? g : N-g;
      for(int x=0;x<N;x++) Out[x]|=BIT((x+d)%N);}
  } else {
    for(int x=0;x<N;x++)for(int y=x+1;y<N;y++){ if(rnd()&1) Out[x]|=BIT(y); else Out[y]|=BIT(x);} }
  long cost=fullcost(), best=cost;
  printf("N=%d init=%s cost=%ld\n",N,init,cost); fflush(stdout);
  for(long long it=0; it<iters && cost>0; it++){
    double T=T0*pow(T1/T0,(double)it/iters);
    int u=rnd()%N, v=rnd()%N; if(u==v) continue;
    if(!(Out[u]>>v&1)){int t=u;u=v;v=t;}
    long d=delta(u,v,0);
    if(d<=0 || (double)(rnd()>>11)/9007199254740992.0 < exp(-d/T)){ delta(u,v,1); cost+=d;
      if(cost<best){best=cost;} }
    if(it%2000000==0){printf("it=%lld T=%.3f cost=%ld best=%ld\n",it,T,cost,best);fflush(stdout);}
  }
  long chk=fullcost();
  printf("END cost=%ld recomputed=%ld best=%ld\n",cost,chk,best);
  if(chk==0){ printf("SOLUTION N=%d\n",N); for(int x=0;x<N;x++){ for(int y=0;y<N;y++) if(Out[x]>>y&1) printf("%d ",y); printf("\n"); } }
  return 0;
}
