/* cover.c: for every prime t in [lo,hi), find the least odd n>=3 such that
   P = n(t-n)+1 is prime (then C_P x| C_n is a non-abelian Frobenius group of
   odd order |G| = nP with k(G) = n + (P-1)/n = t).
   Primes t: segmented Eratosthenes.  Primality of P: deterministic Miller-Rabin
   with the first 12 prime bases (valid for all P < 3.3e24, so all 64-bit P).
   Output: histogram of n, records, list of (t,n) with n >= LISTMIN, and a hash. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static u64 mulmod(u64 a,u64 b,u64 m){return (u128)a*b%m;}
static u64 powmod(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=mulmod(r,a,m);a=mulmod(a,a,m);e>>=1;}return r;}
static int mr(u64 n){
  static const u64 B[12]={2,3,5,7,11,13,17,19,23,29,31,37};
  if(n<2)return 0;
  for(int i=0;i<12;i++){if(n%B[i]==0)return n==B[i];}
  u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;}
  for(int i=0;i<12;i++){u64 x=powmod(B[i],d,n);if(x==1||x==n-1)continue;int ok=0;
    for(int r=1;r<s;r++){x=mulmod(x,x,n);if(x==n-1){ok=1;break;}} if(!ok)return 0;}
  return 1;}
#define LISTMIN 61
int main(int argc,char**argv){
  u64 lo=strtoull(argv[1],0,10), hi=strtoull(argv[2],0,10);
  const char*listfile=argv[3];
  FILE*lf=fopen(listfile,"w");
  u64 sq=(u64)sqrtl((long double)hi)+2;
  char*small=calloc(sq+1,1); u64*pr=malloc(sizeof(u64)*(sq/2+10)); u64 np=0;
  for(u64 i=2;i<=sq;i++){if(!small[i]){pr[np++]=i;for(u64 j=i*i;j<=sq;j+=i)small[j]=1;}}
  const u64 SEG=1<<22; char*seg=malloc(SEG);
  u64 hist[1000]; memset(hist,0,sizeof hist);
  u64 cnt=0,hash=0,maxn=0,maxt=0;
  for(u64 a=lo;a<hi;a+=SEG){
    u64 b=a+SEG; if(b>hi)b=hi; memset(seg,1,b-a);
    for(u64 i=0;i<np;i++){u64 p=pr[i]; if(p*p>=b)break; u64 s=(a+p-1)/p*p; if(s<p*p)s=p*p; for(u64 j=s;j<b;j+=p)seg[j-a]=0;}
    for(u64 t=a;t<b;t++){ if(!seg[t-a]||t<5)continue;
      u64 n;
      for(n=3;n+2<=t;n+=2){ if(mr(n*(t-n)+1))break; }
      if(n+2>t){printf("NOWITNESS %llu\n",(unsigned long long)t);fflush(stdout);continue;}
      cnt++; hist[n<999?n:999]++; hash=hash*1000003ULL+(t*131+n);
      if(n>maxn){maxn=n;maxt=t;}
      if(n>=LISTMIN)fprintf(lf,"%llu %llu\n",(unsigned long long)t,(unsigned long long)n);
    }
  }
  fclose(lf);
  printf("range [%llu,%llu) primes>=5: %llu  maxn=%llu at t=%llu hash=%016llx\n",(unsigned long long)lo,(unsigned long long)hi,(unsigned long long)cnt,(unsigned long long)maxn,(unsigned long long)maxt,(unsigned long long)hash);
  for(int i=0;i<1000;i++)if(hist[i])printf("n=%d %llu\n",i,(unsigned long long)hist[i]);
  return 0;}
