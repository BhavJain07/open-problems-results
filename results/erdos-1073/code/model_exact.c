// Independent evaluation of the corrected random model F(x) for x = 10^4..10^12.
// F(x) = sum over primes p<q, pq<=x of
//   R(p,q)/((p-1)(q-1))  [random part; R = #{1<=n<p : n!+1 >= pq}]
// + [p>=5, (p-1)!+1 >= pq] / (q-1)                     [Wilson, n=p-1]
// + 1/2 [p=3 mod 4, p>3, ((p-1)/2)!+1 >= pq] / (q-1)   [half factorial mod p]
// + 1/2 [q=3 mod 4, q<2p] / (p-1)                      [half factorial mod q, n=(q-1)/2<p]
// plus prime squares p^2 <= x (analogous terms with weights 1/(p(p-1)), 1/p).
// Sums over q are done with S(y) = sum_{q<=y} 1/(q-1), exact for y <= Y0 (segmented sieve),
// Mertens extrapolation S(y) = S(Y0) + loglog y - loglog Y0 beyond.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef uint64_t u64;
#define Y0 5000000000ULL
#define PMAX 2000001ULL
static u64 *qv; static double *qa; static size_t nq=0, capq=0;
static void addq(u64 y){ if(nq==capq){capq=capq*2+1024; qv=realloc(qv,capq*8);} qv[nq++]=y; }
static int cmpu(const void*a,const void*b){u64 x=*(u64*)a,y=*(u64*)b; return x<y?-1:x>y;}
static double S(u64 y){ // lookup
  if(y>Y0){ double s0=S(Y0); return s0+log(log((double)y))-log(log((double)Y0)); }
  size_t lo=0,hi=nq; while(lo<hi){size_t m=(lo+hi)/2; if(qv[m]<y)lo=m+1; else hi=m;} 
  if(lo>=nq||qv[lo]!=y){fprintf(stderr,"missing query %llu\n",(unsigned long long)y); exit(1);} return qa[lo]; }
static double fact[30]; // n! as double (n<=25), exact enough for comparisons with pq<=1e12
static u64 cap(double v){ return v>4e18?(u64)4e18:(u64)v; }
static char *sp; static int *c3;
int main(){
  sp=calloc(PMAX+1,1); for(u64 i=2;i*i<=PMAX;i++) if(!sp[i]) for(u64 j=i*i;j<=PMAX;j+=i) sp[j]=1; sp[0]=sp[1]=1;
  c3=calloc(PMAX+1,sizeof(int)); for(u64 i=1;i<=PMAX;i++) c3[i]=c3[i-1]+((i%4==3&&!sp[i])?1:0);
  fact[0]=1; for(int i=1;i<30;i++) fact[i]=fact[i-1]*i;
  for(int pass=0;pass<2;pass++){
    double F[13]={0};
    for(int k=4;k<=12;k++){ u64 x=1; for(int i=0;i<k;i++) x*=10; double tot=0;
      for(u64 p=2;p*p<=x;p++){ if(sp[p]) continue;
        u64 hiq=x/p; // q in (p, hiq]
        // prime square
        { double w=0; int R=0; for(u64 n=1;n<p;n++){ if(n>=25 || fact[n]+1>=(double)p*p){ R+= (int)(p-n); break;} } 
          w+= (double)R/((double)p*(p-1));
          if(p>=5 && (p-1>=25 || fact[p-1]+1>=(double)p*p)) w+=1.0/p;
          if(p%4==3 && p>3){ u64 h=(p-1)/2; if(h>=25 || fact[h]+1>=(double)p*p) w+=0.5/p; }
          tot+=w; }
        if(hiq<=p) continue;
        // random part: sum over n<p of [S(min(hiq,(n!+1)/p)) - S(p)]^+ /(p-1)
        double rnd=0; 
        for(u64 n=1;n<p;n++){
          if(n>=25 || fact[n]+1>=(double)x){ // all larger n: full range
            u64 cnt=p-n; if(pass) rnd+=cnt*(S(hiq)-S(p)); else {addq(hiq);addq(p);} break; }
          u64 ub=cap((fact[n]+1)/(double)p); if(ub>hiq) ub=hiq; if(ub<=p) continue;
          if(pass) rnd+=S(ub)-S(p); else {addq(ub);addq(p);} }
        if(pass) tot+=rnd/(p-1);
        if(p>=5){ u64 ub = (p-1>=25)?hiq:cap((fact[p-1]+1)/(double)p); if(ub>hiq)ub=hiq; if(ub>p){ if(pass) tot+=S(ub)-S(p); else {addq(ub);addq(p);} } }
        if(p%4==3 && p>3){ u64 h=(p-1)/2; u64 ub=(h>=25)?hiq:cap((fact[h]+1)/(double)p); if(ub>hiq)ub=hiq; if(ub>p){ if(pass) tot+=0.5*(S(ub)-S(p)); else {addq(ub);addq(p);} } }
        if(pass){ u64 lim=2*p; if(lim>hiq) lim=hiq; int c=(lim>p)?c3[lim]-c3[p]:0; tot+=0.5*c/(p-1.0); }
      }
      F[k]=tot; }
    if(!pass){ addq(Y0); qsort(qv,nq,8,cmpu); size_t m=0; for(size_t i=0;i<nq;i++) if(!m||qv[i]!=qv[m-1]) qv[m++]=qv[i]; nq=m; qa=malloc(nq*sizeof(double));
      fprintf(stderr,"%zu queries, max %llu\n",nq,(unsigned long long)qv[nq-1]);
      // segmented sieve sweep up to Y0
      u64 B=(u64)sqrt((double)Y0)+1; char*bs=calloc(B+1,1); u64*bp=malloc(sizeof(u64)*B); size_t nb=0;
      for(u64 i=2;i<=B;i++) if(!bs[i]){bp[nb++]=i; for(u64 j=i*i;j<=B;j+=i) bs[j]=1;}
      u64 SEG=1<<24; char*g=malloc(SEG); double acc=0; size_t qi=0; while(qi<nq && qv[qi]<2) qa[qi++]=0;
      for(u64 lo=0; lo<=Y0 && qi<nq; lo+=SEG){ u64 hi=lo+SEG; if(hi>Y0+1) hi=Y0+1; memset(g,1,hi-lo);
        for(size_t i=0;i<nb;i++){u64 p=bp[i]; if(p*p>=hi) break; u64 s=p*p; if(s<lo) s=((lo+p-1)/p)*p; for(u64 m2=s;m2<hi;m2+=p) g[m2-lo]=0;}
        for(u64 y=(lo<2?2:lo); y<hi; y++){ if(g[y-lo]) acc+=1.0/(y-1.0); while(qi<nq && qv[qi]==y) qa[qi++]=acc; } }
      while(qi<nq && qv[qi]<=Y0) qa[qi++]=acc;
    } else for(int k=4;k<=12;k++) printf("%d %.1f\n",k,F[k]);
  }
  return 0; }
