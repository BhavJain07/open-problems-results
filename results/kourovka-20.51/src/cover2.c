/* cover2.c -- fast version of cover.c (same output format / same hash).
   For every prime t in [lo,hi) find the least odd n>=3 with P = n(t-n)+1 prime.
   t: segmented Eratosthenes sieve.  P: trial division by primes 3..113 (via residues of t),
   then deterministic Miller-Rabin in Montgomery arithmetic with the base sets
     P < 3,474,749,660,383      : 2,3,5,7,11,13
     P < 341,550,071,728,321    : 2,3,5,7,11,13,17
     otherwise (< 3.3e24)       : first 12 primes
   (Jaeschke 1993 / Sorenson-Webster 2015 bounds). Requires hi*1000 < 2^62. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef uint32_t u32;
typedef struct { u64 n, ni, one, r2; } Mont;
static inline u64 redc(u128 T, const Mont*m){ u64 q=(u64)T*m->ni; u128 s=T+(u128)q*m->n; u64 r=(u64)(s>>64); return r>=m->n? r-m->n : r; }
static inline u64 mmul(u64 a,u64 b,const Mont*m){ return redc((u128)a*b,m); }
static void minit(Mont*m,u64 n){ m->n=n; u64 x=n; for(int i=0;i<6;i++) x*=2-n*x; m->ni=(u64)0-x;
  m->one=(u64)(((u128)1<<64)%n); m->r2=(u64)(((u128)m->one*m->one)%n); }
static int sprp(u64 a,u64 d,int s,const Mont*m){ u64 n=m->n; a%=n; if(a==0) return 1;
  u64 x=mmul(a,m->r2,m), r=m->one, mone=n-m->one; /* mont(-1) = n - one */
  while(d){ if(d&1) r=mmul(r,x,m); x=mmul(x,x,m); d>>=1; }
  if(r==m->one||r==mone) return 1;
  for(int i=1;i<s;i++){ r=mmul(r,r,m); if(r==mone) return 1; if(r==m->one) return 0; }
  return 0; }
static int isprime_big(u64 n){ /* n odd, > 113^2, no factor <=113 */
  Mont m; minit(&m,n); u64 d=n-1; int s=0; while(!(d&1)){d>>=1;s++;}
  static const u64 B[12]={2,3,5,7,11,13,17,19,23,29,31,37};
  int k = n<3474749660383ULL?6 : n<341550071728321ULL?7 : 12;
  for(int i=0;i<k;i++) if(!sprp(B[i],d,s,&m)) return 0;
  return 1; }
#define NSP 29
static const u32 SP[NSP]={3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113};
static int isprimeP(u64 P,const u32*tm,u64 n){
  for(int i=0;i<NSP;i++){ u32 r=SP[i]; u32 nr=(u32)(n%r); u32 v=(u32)((nr*((tm[i]+r-nr)%r)+1)%r); if(v==0) return P==r; }
  if(P<113*113) return P>1;
  return isprime_big(P); }
static int nprime(u64 n){ for(u64 d=3;d*d<=n;d+=2) if(n%d==0) return 0; return 1; } /* n odd >= 3 */
#define LISTMIN 151
int main(int argc,char**argv){
  u64 lo=strtoull(argv[1],0,10), hi=strtoull(argv[2],0,10);
  FILE*lf=fopen(argv[3],"w");
  int p7 = argc>4 && !strcmp(argv[4],"p7"); /* "H1" mode: prime t, n restricted to odd primes (Buckley-MacHale Problem 7 for prime t) */
  u64 sq=(u64)sqrtl((long double)hi)+2;
  char*small=calloc(sq+1,1); u64*pr=malloc(sizeof(u64)*(sq/2+10)); u64 np=0;
  for(u64 i=2;i<=sq;i++){if(!small[i]){pr[np++]=i;for(u64 j=i*i;j<=sq;j+=i)small[j]=1;}}
  const u64 SEG=1<<22; char*seg=malloc(SEG);
  u64 hist[1000]; memset(hist,0,sizeof hist);
  u64 cnt=0,hash=0,maxn=0,maxt=0; u32 tm[NSP];
  for(u64 a=lo;a<hi;a+=SEG){
    u64 b=a+SEG; if(b>hi)b=hi; memset(seg,1,b-a);
    for(u64 i=0;i<np;i++){u64 p=pr[i]; if(p*p>=b)break; u64 s=(a+p-1)/p*p; if(s<p*p)s=p*p; for(u64 j=s;j<b;j+=p)seg[j-a]=0;}
    for(u64 t=a;t<b;t++){ if(!seg[t-a]||t<5)continue;
      for(int i=0;i<NSP;i++) tm[i]=(u32)(t%SP[i]);
      u64 n;
      for(n=3;n+2<=t;n+=2){ if(p7&&!nprime(n))continue; if(isprimeP(n*(t-n)+1,tm,n))break; }
      if(n+2>t){printf("NOWITNESS %llu\n",(unsigned long long)t);fflush(stdout);continue;}
      cnt++; hist[n<999?n:999]++; hash=hash*1000003ULL+(t*131+n);
      if(n>maxn){maxn=n;maxt=t;}
      if(n>=LISTMIN)fprintf(lf,"%llu %llu\n",(unsigned long long)t,(unsigned long long)n);
    }
  }
  fclose(lf);
  printf("range [%llu,%llu) %s: %llu  maxn=%llu at t=%llu hash=%016llx\n",(unsigned long long)lo,(unsigned long long)hi,p7?"primes>=5 (prime n only)":"primes>=5",(unsigned long long)cnt,(unsigned long long)maxn,(unsigned long long)maxt,(unsigned long long)hash);
  for(int i=0;i<1000;i++)if(hist[i])printf("n=%d %llu\n",i,(unsigned long long)hist[i]);
  return 0;}
