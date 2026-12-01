/* Independent auditor program (written without reading ../src).
   For every prime t in [lo, hi): find least odd n>=3, n<t, with P=n(t-n)+1 prime.
   Prints: count of primes, histogram of least n, max n, list of (t,n) with n>=61 to listfile,
   sum of log(1-1/t) over primes t>=5 in range (long double), and NOWITNESS lines if any.
   Primality of P: trial division by small primes + deterministic Miller-Rabin
   (bases 2..37, first 12 primes; valid for all 64-bit inputs). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
typedef uint64_t u64;

static u64 mulmod(u64 a, u64 b, u64 m){ return (u64)((u128)a*b % m); }
static u64 powmod(u64 a, u64 e, u64 m){ u64 r=1; a%=m; while(e){ if(e&1) r=mulmod(r,a,m); a=mulmod(a,a,m); e>>=1;} return r; }
static const u64 SP[] = {2,3,5,7,11,13,17,19,23,29,31,37};
static int isprime64(u64 n){
  if(n<2) return 0;
  for(int i=0;i<12;i++){ if(n==SP[i]) return 1; if(n%SP[i]==0) return 0; }
  u64 d=n-1; int s=0; while(!(d&1)){d>>=1;s++;}
  int nbases = (n < 341550071728321ULL) ? 7 : 12; /* Jaeschke/Pomerance-Selfridge-Wagstaff bound for bases 2..17 */
  for(int i=0;i<nbases;i++){
    u64 x=powmod(SP[i],d,n);
    if(x==1||x==n-1) continue;
    int ok=0;
    for(int r=1;r<s;r++){ x=mulmod(x,x,n); if(x==n-1){ok=1;break;} }
    if(!ok) return 0;
  }
  return 1;
}

int main(int argc, char**argv){
  if(argc<4){fprintf(stderr,"usage: lo hi listfile\n");return 1;}
  u64 lo=strtoull(argv[1],0,10), hi=strtoull(argv[2],0,10);
  FILE*lf=fopen(argv[3],"w");
  u64 sq=(u64)sqrtl((long double)hi)+2;
  /* base primes */
  char*bs=calloc(sq+1,1); u64*bp=malloc(sizeof(u64)*(sq+1)); size_t nb=0;
  for(u64 i=2;i<=sq;i++){ if(!bs[i]){ bp[nb++]=i; for(u64 j=i*i;j<=sq;j+=i) bs[j]=1; } }
  const u64 SEG=1<<22; char*seg=malloc(SEG);
  u64 cnt=0, maxn=0, maxt=0, now=0; static u64 hist[100000];
  long double lsum=0.0L;
  for(u64 a=lo;a<hi;a+=SEG){
    u64 b=a+SEG; if(b>hi) b=hi;
    memset(seg,1,b-a);
    for(size_t k=0;k<nb;k++){ u64 p=bp[k]; if(p*p>=b) break;
      u64 st=((a+p-1)/p)*p; if(st<p*p) st=p*p;
      for(u64 j=st;j<b;j+=p) seg[j-a]=0; }
    for(u64 t=a;t<b;t++){
      if(!seg[t-a]||t<5) continue;
      /* t prime >= 5 */
      cnt++; lsum += log1pl(-1.0L/(long double)t);
      u64 n; int found=0;
      for(n=3;n<t;n+=2){ u64 P=n*(t-n)+1; if(isprime64(P)){found=1;break;} }
      if(!found){ printf("NOWITNESS %llu\n",(unsigned long long)t); now++; continue; }
      if(n<100000) hist[n]++;
      if(n>maxn){maxn=n;maxt=t;}
      if(n>=61) fprintf(lf,"%llu %llu\n",(unsigned long long)t,(unsigned long long)n);
    }
  }
  fclose(lf);
  printf("range [%llu,%llu) primes>=5: %llu  nowitness: %llu  maxn %llu at t=%llu\n",
    (unsigned long long)lo,(unsigned long long)hi,(unsigned long long)cnt,(unsigned long long)now,(unsigned long long)maxn,(unsigned long long)maxt);
  printf("logsum %.21Lf\n", lsum);
  for(u64 n=3;n<100000;n+=2) if(hist[n]) printf("hist %llu %llu\n",(unsigned long long)n,(unsigned long long)hist[n]);
  return 0;
}
